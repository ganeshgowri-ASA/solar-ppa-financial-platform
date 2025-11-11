"""
GenSpark API Client

Handles API authentication, request management, rate limiting, and error handling
for interactions with the GenSpark AI service.
"""

import os
import time
import logging
from typing import Dict, List, Optional, Any, AsyncIterator
from dataclasses import dataclass, field
from datetime import datetime, timedelta
import asyncio
import json

import aiohttp
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type
)

logger = logging.getLogger(__name__)


@dataclass
class RateLimiter:
    """Token bucket rate limiter for API requests"""
    requests_per_minute: int = 60
    requests_per_hour: int = 1000
    tokens: float = field(default=60.0)
    last_update: float = field(default_factory=time.time)
    hourly_count: int = 0
    hourly_reset: datetime = field(default_factory=lambda: datetime.now() + timedelta(hours=1))

    def acquire(self) -> bool:
        """Attempt to acquire a token for making a request"""
        now = time.time()

        # Reset hourly counter if needed
        if datetime.now() >= self.hourly_reset:
            self.hourly_count = 0
            self.hourly_reset = datetime.now() + timedelta(hours=1)

        # Check hourly limit
        if self.hourly_count >= self.requests_per_hour:
            logger.warning("Hourly rate limit exceeded")
            return False

        # Refill tokens based on elapsed time
        elapsed = now - self.last_update
        self.tokens = min(
            self.requests_per_minute,
            self.tokens + (elapsed * self.requests_per_minute / 60.0)
        )
        self.last_update = now

        # Check if we have tokens available
        if self.tokens >= 1.0:
            self.tokens -= 1.0
            self.hourly_count += 1
            return True

        return False

    def wait_time(self) -> float:
        """Calculate time to wait before next request is available"""
        if self.hourly_count >= self.requests_per_hour:
            return (self.hourly_reset - datetime.now()).total_seconds()

        if self.tokens < 1.0:
            return (1.0 - self.tokens) * 60.0 / self.requests_per_minute

        return 0.0


class GenSparkClient:
    """
    Client for interacting with GenSpark AI API

    Features:
    - API authentication
    - Rate limiting
    - Retry logic with exponential backoff
    - Streaming responses
    - Error handling and logging
    - Response caching
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: str = "https://api.genspark.ai/v1",
        model: str = "genspark-pro",
        max_retries: int = 3,
        timeout: int = 60,
        cache_enabled: bool = True
    ):
        """
        Initialize GenSpark client

        Args:
            api_key: API key (defaults to GENSPARK_API_KEY env var)
            base_url: Base URL for API endpoints
            model: Default model to use
            max_retries: Maximum number of retry attempts
            timeout: Request timeout in seconds
            cache_enabled: Enable response caching
        """
        self.api_key = api_key or os.getenv("GENSPARK_API_KEY")
        if not self.api_key:
            logger.warning("No API key provided. Set GENSPARK_API_KEY environment variable.")

        self.base_url = base_url.rstrip("/")
        self.model = model
        self.max_retries = max_retries
        self.timeout = timeout
        self.cache_enabled = cache_enabled

        self.rate_limiter = RateLimiter()
        self._cache: Dict[str, Any] = {}
        self._session: Optional[aiohttp.ClientSession] = None

    async def _get_session(self) -> aiohttp.ClientSession:
        """Get or create aiohttp session"""
        if self._session is None or self._session.closed:
            self._session = aiohttp.ClientSession(
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json"
                },
                timeout=aiohttp.ClientTimeout(total=self.timeout)
            )
        return self._session

    async def close(self):
        """Close the client session"""
        if self._session and not self._session.closed:
            await self._session.close()

    def _get_cache_key(self, prompt: str, **kwargs) -> str:
        """Generate cache key for a request"""
        key_data = {"prompt": prompt, **kwargs}
        return json.dumps(key_data, sort_keys=True)

    def _check_cache(self, cache_key: str) -> Optional[str]:
        """Check if response is in cache"""
        if not self.cache_enabled:
            return None
        return self._cache.get(cache_key)

    def _update_cache(self, cache_key: str, response: str):
        """Update cache with response"""
        if self.cache_enabled:
            self._cache[cache_key] = response
            # Simple cache size management
            if len(self._cache) > 1000:
                # Remove oldest entries (FIFO)
                keys_to_remove = list(self._cache.keys())[:100]
                for key in keys_to_remove:
                    del self._cache[key]

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type((aiohttp.ClientError, asyncio.TimeoutError))
    )
    async def _make_request(
        self,
        endpoint: str,
        data: Dict[str, Any],
        stream: bool = False
    ) -> Any:
        """
        Make API request with retry logic

        Args:
            endpoint: API endpoint path
            data: Request payload
            stream: Enable streaming response

        Returns:
            API response
        """
        # Rate limiting
        while not self.rate_limiter.acquire():
            wait_time = self.rate_limiter.wait_time()
            logger.info(f"Rate limit reached. Waiting {wait_time:.2f} seconds...")
            await asyncio.sleep(min(wait_time, 1.0))

        session = await self._get_session()
        url = f"{self.base_url}/{endpoint.lstrip('/')}"

        try:
            async with session.post(url, json=data) as response:
                response.raise_for_status()

                if stream:
                    return response
                else:
                    return await response.json()

        except aiohttp.ClientResponseError as e:
            logger.error(f"API request failed: {e.status} - {e.message}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error during API request: {str(e)}")
            raise

    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2048,
        model: Optional[str] = None,
        use_cache: bool = True,
        **kwargs
    ) -> str:
        """
        Generate text completion

        Args:
            prompt: User prompt
            system_prompt: System prompt for context
            temperature: Sampling temperature (0-1)
            max_tokens: Maximum tokens to generate
            model: Model to use (defaults to client's model)
            use_cache: Check cache before making request
            **kwargs: Additional parameters

        Returns:
            Generated text
        """
        # Check cache
        if use_cache:
            cache_key = self._get_cache_key(
                prompt,
                system_prompt=system_prompt,
                temperature=temperature,
                max_tokens=max_tokens,
                model=model or self.model
            )
            cached_response = self._check_cache(cache_key)
            if cached_response:
                logger.info("Returning cached response")
                return cached_response

        # Prepare request
        data = {
            "model": model or self.model,
            "messages": [
                {"role": "system", "content": system_prompt or "You are a helpful AI assistant."},
                {"role": "user", "content": prompt}
            ],
            "temperature": temperature,
            "max_tokens": max_tokens,
            **kwargs
        }

        # Make request
        response = await self._make_request("chat/completions", data)

        # Extract text
        text = response["choices"][0]["message"]["content"]

        # Update cache
        if use_cache:
            self._update_cache(cache_key, text)

        return text

    async def generate_stream(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2048,
        model: Optional[str] = None,
        **kwargs
    ) -> AsyncIterator[str]:
        """
        Generate text completion with streaming

        Args:
            prompt: User prompt
            system_prompt: System prompt for context
            temperature: Sampling temperature (0-1)
            max_tokens: Maximum tokens to generate
            model: Model to use (defaults to client's model)
            **kwargs: Additional parameters

        Yields:
            Text chunks as they are generated
        """
        # Prepare request
        data = {
            "model": model or self.model,
            "messages": [
                {"role": "system", "content": system_prompt or "You are a helpful AI assistant."},
                {"role": "user", "content": prompt}
            ],
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": True,
            **kwargs
        }

        # Make streaming request
        response = await self._make_request("chat/completions", data, stream=True)

        # Stream response
        async for line in response.content:
            line = line.decode("utf-8").strip()
            if line.startswith("data: "):
                line = line[6:]
                if line == "[DONE]":
                    break
                try:
                    chunk = json.loads(line)
                    delta = chunk["choices"][0]["delta"]
                    if "content" in delta:
                        yield delta["content"]
                except json.JSONDecodeError:
                    continue

    async def generate_embeddings(
        self,
        texts: List[str],
        model: str = "genspark-embeddings"
    ) -> List[List[float]]:
        """
        Generate embeddings for texts

        Args:
            texts: List of texts to embed
            model: Embedding model to use

        Returns:
            List of embedding vectors
        """
        data = {
            "model": model,
            "input": texts
        }

        response = await self._make_request("embeddings", data)

        return [item["embedding"] for item in response["data"]]

    def clear_cache(self):
        """Clear response cache"""
        self._cache.clear()
        logger.info("Cache cleared")

    def get_cache_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        return {
            "size": len(self._cache),
            "enabled": self.cache_enabled
        }


# Synchronous wrapper for backward compatibility
class GenSparkClientSync:
    """Synchronous wrapper for GenSparkClient"""

    def __init__(self, **kwargs):
        self.client = GenSparkClient(**kwargs)
        self._loop = asyncio.get_event_loop()

    def generate(self, *args, **kwargs) -> str:
        """Synchronous generate method"""
        return self._loop.run_until_complete(
            self.client.generate(*args, **kwargs)
        )

    def generate_embeddings(self, *args, **kwargs) -> List[List[float]]:
        """Synchronous generate_embeddings method"""
        return self._loop.run_until_complete(
            self.client.generate_embeddings(*args, **kwargs)
        )

    def close(self):
        """Close the client"""
        self._loop.run_until_complete(self.client.close())

    def clear_cache(self):
        """Clear cache"""
        self.client.clear_cache()

    def get_cache_stats(self) -> Dict[str, Any]:
        """Get cache stats"""
        return self.client.get_cache_stats()
