"""
Chat Interface for GenSpark AI

Natural language interaction interface for asking questions,
getting recommendations, and interacting with project data.
"""

import logging
import asyncio
from typing import Dict, List, Any, Optional, AsyncIterator
from dataclasses import dataclass
from datetime import datetime
import uuid

from genspark_integration.client import GenSparkClient
from genspark_integration.orchestrator import AIOrchestrator, TaskType
from genspark_integration.prompt_templates import PromptType
from genspark_integration.response_parser import ResponseParser
from genspark_integration.context_manager import (
    ContextManager,
    get_context_manager,
    Message,
    Conversation
)

logger = logging.getLogger(__name__)


@dataclass
class ChatResponse:
    """Chat response with metadata"""
    content: str
    sources: List[str] = None
    suggestions: List[str] = None
    metadata: Dict[str, Any] = None
    timestamp: datetime = None

    def __post_init__(self):
        if self.sources is None:
            self.sources = []
        if self.suggestions is None:
            self.suggestions = []
        if self.metadata is None:
            self.metadata = {}
        if self.timestamp is None:
            self.timestamp = datetime.now()


class ChatInterface:
    """
    Natural language chat interface for AI interactions

    Features:
    - Conversational AI interactions
    - Context-aware responses
    - Question answering
    - Recommendations
    - Data interpretation
    - Streaming responses
    - Conversation history
    - Follow-up suggestions
    """

    def __init__(
        self,
        client: Optional[GenSparkClient] = None,
        orchestrator: Optional[AIOrchestrator] = None,
        context_manager: Optional[ContextManager] = None
    ):
        """
        Initialize chat interface

        Args:
            client: GenSpark client instance
            orchestrator: AI orchestrator instance
            context_manager: Context manager instance
        """
        self.client = client or GenSparkClient()
        self.orchestrator = orchestrator or AIOrchestrator(client=self.client)
        self.context_manager = context_manager or get_context_manager()
        self.parser = ResponseParser()

        self.current_conversation_id: Optional[str] = None

    def start_conversation(
        self,
        title: Optional[str] = None,
        project_id: Optional[str] = None
    ) -> str:
        """
        Start new conversation

        Args:
            title: Conversation title
            project_id: Associated project ID

        Returns:
            Conversation ID
        """
        conversation_id = str(uuid.uuid4())
        title = title or f"Conversation {datetime.now().strftime('%Y-%m-%d %H:%M')}"

        metadata = {}
        if project_id:
            metadata["project_id"] = project_id

        self.context_manager.create_conversation(
            conversation_id=conversation_id,
            title=title,
            metadata=metadata
        )

        self.current_conversation_id = conversation_id
        logger.info(f"Started conversation: {conversation_id}")

        return conversation_id

    def set_conversation(self, conversation_id: str):
        """Set current conversation"""
        self.current_conversation_id = conversation_id
        self.context_manager.set_active_conversation(conversation_id)
        logger.info(f"Set conversation: {conversation_id}")

    def _classify_query(self, query: str) -> str:
        """
        Classify user query to determine intent

        Args:
            query: User query

        Returns:
            Query type
        """
        query_lower = query.lower()

        # Question patterns
        question_words = ['what', 'why', 'how', 'when', 'where', 'who', 'which']
        if any(query_lower.startswith(word) for word in question_words):
            return "question"

        # Recommendation patterns
        if any(word in query_lower for word in ['recommend', 'suggest', 'optimize', 'improve', 'better']):
            return "recommendation"

        # Analysis patterns
        if any(word in query_lower for word in ['analyze', 'compare', 'evaluate', 'assess']):
            return "analysis"

        # Explanation patterns
        if any(word in query_lower for word in ['explain', 'clarify', 'describe', 'tell me about']):
            return "explanation"

        # Report generation
        if any(word in query_lower for word in ['report', 'summary', 'document']):
            return "report"

        # Default to question
        return "question"

    def _generate_suggestions(self, query: str, response: str) -> List[str]:
        """
        Generate follow-up suggestions based on query and response

        Args:
            query: User query
            response: AI response

        Returns:
            List of suggested follow-up questions
        """
        suggestions = []

        query_lower = query.lower()

        # Financial query suggestions
        if any(word in query_lower for word in ['npv', 'irr', 'financial', 'cost', 'revenue']):
            suggestions.extend([
                "What are the key risks to the financial projections?",
                "How sensitive is the NPV to changes in electricity prices?",
                "What financing options would optimize returns?"
            ])

        # Technical query suggestions
        elif any(word in query_lower for word in ['panel', 'inverter', 'system', 'technical', 'capacity']):
            suggestions.extend([
                "What are alternative component options?",
                "How does system degradation affect long-term performance?",
                "What maintenance requirements should be considered?"
            ])

        # Risk query suggestions
        elif any(word in query_lower for word in ['risk', 'uncertainty', 'probability']):
            suggestions.extend([
                "What mitigation strategies are available for top risks?",
                "How do risks impact project valuation?",
                "What insurance options should be considered?"
            ])

        # General suggestions
        else:
            suggestions.extend([
                "Can you provide more detail on the financial metrics?",
                "What are the main technical considerations?",
                "What risks should I be aware of?"
            ])

        # Return top 3 suggestions
        return suggestions[:3]

    async def chat(
        self,
        query: str,
        conversation_id: Optional[str] = None,
        include_sources: bool = True,
        include_suggestions: bool = True
    ) -> ChatResponse:
        """
        Process chat query and generate response

        Args:
            query: User query
            conversation_id: Conversation ID (uses current if not specified)
            include_sources: Include source references
            include_suggestions: Include follow-up suggestions

        Returns:
            Chat response with metadata
        """
        # Set conversation
        if conversation_id:
            self.set_conversation(conversation_id)
        elif not self.current_conversation_id:
            self.start_conversation()

        # Add user message to history
        self.context_manager.add_message(
            self.current_conversation_id,
            role="user",
            content=query
        )

        # Classify query
        query_type = self._classify_query(query)
        logger.info(f"Query classified as: {query_type}")

        # Get relevant context
        context = self.context_manager.get_relevant_context(query)

        # Get conversation history
        history = self.context_manager.get_conversation_history(
            self.current_conversation_id,
            limit=5
        )

        # Build context for prompt
        context_parts = []

        if context:
            context_parts.append("Relevant Project Data:")
            context_parts.append(context)
            context_parts.append("")

        if history:
            context_parts.append("Recent Conversation:")
            for msg in history[:-1]:  # Exclude current query
                context_parts.append(f"{msg.role}: {msg.content}")
            context_parts.append("")

        full_context = "\n".join(context_parts)

        # Generate response using orchestrator
        response_text = await self.orchestrator.answer_question(
            query,
            use_context=True
        )

        # Add assistant message to history
        self.context_manager.add_message(
            self.current_conversation_id,
            role="assistant",
            content=response_text
        )

        # Extract sources (if data was referenced)
        sources = []
        if include_sources and context:
            # Simple extraction - could be enhanced
            if "site_info" in context:
                sources.append("Site Information")
            if "financial_metrics" in context:
                sources.append("Financial Metrics")
            if "system_design" in context:
                sources.append("System Design")
            if "risk_assessment" in context:
                sources.append("Risk Assessment")

        # Generate suggestions
        suggestions = []
        if include_suggestions:
            suggestions = self._generate_suggestions(query, response_text)

        # Create response
        response = ChatResponse(
            content=response_text,
            sources=sources,
            suggestions=suggestions,
            metadata={
                "query_type": query_type,
                "conversation_id": self.current_conversation_id,
                "has_context": bool(context)
            }
        )

        return response

    async def chat_stream(
        self,
        query: str,
        conversation_id: Optional[str] = None
    ) -> AsyncIterator[str]:
        """
        Process chat query with streaming response

        Args:
            query: User query
            conversation_id: Conversation ID

        Yields:
            Response text chunks
        """
        # Set conversation
        if conversation_id:
            self.set_conversation(conversation_id)
        elif not self.current_conversation_id:
            self.start_conversation()

        # Add user message
        self.context_manager.add_message(
            self.current_conversation_id,
            role="user",
            content=query
        )

        # Get context
        context = self.context_manager.get_relevant_context(query)

        # Build prompt
        system_prompt = """You are an AI assistant specialized in solar PPA projects.
Answer questions accurately, provide insights, and help with decision-making.
Use the provided context to give specific, relevant answers."""

        user_prompt = f"""Context:
{context}

Question: {query}

Please provide a helpful, accurate response."""

        # Stream response
        full_response = []
        async for chunk in self.client.generate_stream(
            prompt=user_prompt,
            system_prompt=system_prompt
        ):
            full_response.append(chunk)
            yield chunk

        # Add complete response to history
        complete_response = "".join(full_response)
        self.context_manager.add_message(
            self.current_conversation_id,
            role="assistant",
            content=complete_response
        )

    async def ask_about_financials(self, question: str) -> ChatResponse:
        """
        Ask question specifically about financial aspects

        Args:
            question: Financial question

        Returns:
            Chat response
        """
        enhanced_question = f"Regarding the financial aspects: {question}"
        return await self.chat(enhanced_question)

    async def ask_about_technical(self, question: str) -> ChatResponse:
        """
        Ask question specifically about technical aspects

        Args:
            question: Technical question

        Returns:
            Chat response
        """
        enhanced_question = f"Regarding the technical aspects: {question}"
        return await self.chat(enhanced_question)

    async def ask_about_risks(self, question: str) -> ChatResponse:
        """
        Ask question specifically about risks

        Args:
            question: Risk question

        Returns:
            Chat response
        """
        enhanced_question = f"Regarding project risks: {question}"
        return await self.chat(enhanced_question)

    async def get_recommendation(
        self,
        area: str,
        constraints: Optional[Dict[str, Any]] = None
    ) -> ChatResponse:
        """
        Get recommendations for specific area

        Args:
            area: Area for recommendations (e.g., "component selection", "financing")
            constraints: Optional constraints

        Returns:
            Chat response with recommendations
        """
        query = f"What are your recommendations for {area}?"

        if constraints:
            query += f"\n\nConstraints: {constraints}"

        return await self.chat(query)

    async def explain_metric(self, metric_name: str) -> ChatResponse:
        """
        Explain a specific metric

        Args:
            metric_name: Name of metric to explain

        Returns:
            Chat response with explanation
        """
        query = f"Please explain the {metric_name} metric for this project and what it means for decision-making."
        return await self.chat(query)

    async def compare_options(
        self,
        option_a: Dict[str, Any],
        option_b: Dict[str, Any],
        criteria: Optional[List[str]] = None
    ) -> ChatResponse:
        """
        Compare two options

        Args:
            option_a: First option
            option_b: Second option
            criteria: Comparison criteria

        Returns:
            Chat response with comparison
        """
        query = f"""Please compare these two options:

Option A: {option_a}

Option B: {option_b}
"""

        if criteria:
            query += f"\n\nCompare based on: {', '.join(criteria)}"

        return await self.chat(query)

    def get_conversation_history(
        self,
        conversation_id: Optional[str] = None,
        limit: Optional[int] = None
    ) -> List[Message]:
        """
        Get conversation history

        Args:
            conversation_id: Conversation ID
            limit: Max messages to return

        Returns:
            List of messages
        """
        conv_id = conversation_id or self.current_conversation_id
        if not conv_id:
            return []

        return self.context_manager.get_conversation_history(conv_id, limit)

    def list_conversations(self) -> List[Dict[str, str]]:
        """List all conversations"""
        return self.context_manager.list_conversations()

    def clear_conversation(self, conversation_id: Optional[str] = None):
        """
        Clear conversation (for testing/reset)

        Args:
            conversation_id: Conversation to clear
        """
        conv_id = conversation_id or self.current_conversation_id
        if conv_id and conv_id in self.context_manager.conversations:
            del self.context_manager.conversations[conv_id]
            logger.info(f"Cleared conversation: {conv_id}")


# Synchronous wrapper
class ChatInterfaceSync:
    """Synchronous wrapper for ChatInterface"""

    def __init__(self, **kwargs):
        self.interface = ChatInterface(**kwargs)
        self._loop = asyncio.get_event_loop()

    def chat(self, *args, **kwargs) -> ChatResponse:
        """Synchronous chat method"""
        return self._loop.run_until_complete(
            self.interface.chat(*args, **kwargs)
        )

    def ask_about_financials(self, *args, **kwargs) -> ChatResponse:
        """Synchronous method"""
        return self._loop.run_until_complete(
            self.interface.ask_about_financials(*args, **kwargs)
        )

    def get_recommendation(self, *args, **kwargs) -> ChatResponse:
        """Synchronous method"""
        return self._loop.run_until_complete(
            self.interface.get_recommendation(*args, **kwargs)
        )

    def start_conversation(self, *args, **kwargs) -> str:
        """Start conversation"""
        return self.interface.start_conversation(*args, **kwargs)

    def get_conversation_history(self, *args, **kwargs) -> List[Message]:
        """Get conversation history"""
        return self.interface.get_conversation_history(*args, **kwargs)
