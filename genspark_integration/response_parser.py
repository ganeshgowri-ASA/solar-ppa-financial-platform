"""
Response Parser for GenSpark AI

Parses, validates, and structures AI responses for various use cases.
Handles markdown, JSON, and structured text formats.
"""

import re
import json
import logging
from typing import Dict, List, Any, Optional, Union
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)


class ResponseFormat(Enum):
    """Expected response formats"""
    MARKDOWN = "markdown"
    JSON = "json"
    PLAIN_TEXT = "plain_text"
    STRUCTURED_TEXT = "structured_text"


@dataclass
class ParsedResponse:
    """Structured parsed response"""
    raw_text: str
    format: ResponseFormat
    sections: Dict[str, str]
    metadata: Dict[str, Any]
    is_valid: bool
    errors: List[str]


class ResponseParser:
    """
    Parser for AI-generated responses

    Handles:
    - Markdown parsing with section extraction
    - JSON parsing and validation
    - Structured text parsing
    - Data extraction and validation
    - Error handling and recovery
    """

    def __init__(self):
        self.section_patterns = {
            "heading": re.compile(r'^#{1,6}\s+(.+)$', re.MULTILINE),
            "list": re.compile(r'^\s*[-*+]\s+(.+)$', re.MULTILINE),
            "numbered_list": re.compile(r'^\s*\d+\.\s+(.+)$', re.MULTILINE),
            "code_block": re.compile(r'```(\w+)?\n(.*?)```', re.DOTALL),
            "bold": re.compile(r'\*\*(.+?)\*\*'),
            "italic": re.compile(r'\*(.+?)\*'),
        }

    def parse(
        self,
        response: str,
        expected_format: ResponseFormat = ResponseFormat.MARKDOWN
    ) -> ParsedResponse:
        """
        Parse AI response into structured format

        Args:
            response: Raw AI response text
            expected_format: Expected format of response

        Returns:
            ParsedResponse object with structured data
        """
        errors = []

        # Detect actual format
        detected_format = self._detect_format(response)

        if detected_format != expected_format:
            logger.warning(
                f"Format mismatch: expected {expected_format.value}, "
                f"detected {detected_format.value}"
            )

        # Parse based on format
        if detected_format == ResponseFormat.JSON:
            sections, metadata, parse_errors = self._parse_json(response)
        elif detected_format == ResponseFormat.MARKDOWN:
            sections, metadata, parse_errors = self._parse_markdown(response)
        else:
            sections, metadata, parse_errors = self._parse_plain_text(response)

        errors.extend(parse_errors)

        return ParsedResponse(
            raw_text=response,
            format=detected_format,
            sections=sections,
            metadata=metadata,
            is_valid=len(errors) == 0,
            errors=errors
        )

    def _detect_format(self, text: str) -> ResponseFormat:
        """Detect response format"""
        text_stripped = text.strip()

        # Check for JSON
        if text_stripped.startswith('{') or text_stripped.startswith('['):
            try:
                json.loads(text_stripped)
                return ResponseFormat.JSON
            except json.JSONDecodeError:
                pass

        # Check for markdown
        if re.search(r'^#{1,6}\s+', text, re.MULTILINE):
            return ResponseFormat.MARKDOWN

        # Check for structured text (numbered sections, bullet points)
        if re.search(r'^\d+\.\s+|^[-*+]\s+', text, re.MULTILINE):
            return ResponseFormat.STRUCTURED_TEXT

        return ResponseFormat.PLAIN_TEXT

    def _parse_json(self, text: str) -> tuple:
        """Parse JSON response"""
        errors = []
        sections = {}
        metadata = {}

        try:
            data = json.loads(text.strip())

            if isinstance(data, dict):
                sections = {k: str(v) for k, v in data.items()}
                metadata["json_type"] = "object"
            elif isinstance(data, list):
                sections = {f"item_{i}": str(item) for i, item in enumerate(data)}
                metadata["json_type"] = "array"
                metadata["item_count"] = len(data)
            else:
                sections["content"] = str(data)
                metadata["json_type"] = "primitive"

        except json.JSONDecodeError as e:
            errors.append(f"JSON parsing error: {str(e)}")
            sections["raw"] = text

        return sections, metadata, errors

    def _parse_markdown(self, text: str) -> tuple:
        """Parse markdown response"""
        errors = []
        sections = {}
        metadata = {
            "heading_count": 0,
            "code_blocks": [],
            "lists": []
        }

        # Extract sections by headings
        heading_pattern = re.compile(r'^(#{1,6})\s+(.+)$', re.MULTILINE)
        matches = list(heading_pattern.finditer(text))

        if matches:
            # Extract content between headings
            for i, match in enumerate(matches):
                heading_level = len(match.group(1))
                heading_text = match.group(2).strip()
                start_pos = match.end()
                end_pos = matches[i + 1].start() if i + 1 < len(matches) else len(text)

                content = text[start_pos:end_pos].strip()

                # Create section key
                section_key = self._normalize_section_key(heading_text)
                sections[section_key] = content

                metadata["heading_count"] += 1

        else:
            # No headings found, treat as single section
            sections["content"] = text.strip()

        # Extract code blocks
        code_blocks = self.section_patterns["code_block"].findall(text)
        metadata["code_blocks"] = [
            {"language": lang or "text", "code": code.strip()}
            for lang, code in code_blocks
        ]

        # Extract lists
        lists = self.section_patterns["list"].findall(text)
        metadata["lists"] = lists

        return sections, metadata, errors

    def _parse_plain_text(self, text: str) -> tuple:
        """Parse plain text response"""
        sections = {"content": text.strip()}
        metadata = {
            "word_count": len(text.split()),
            "line_count": len(text.splitlines())
        }
        errors = []

        return sections, metadata, errors

    def _normalize_section_key(self, heading: str) -> str:
        """Normalize heading text to section key"""
        # Remove special characters and convert to lowercase
        key = re.sub(r'[^\w\s-]', '', heading.lower())
        # Replace spaces with underscores
        key = re.sub(r'[-\s]+', '_', key)
        return key

    def extract_sections(self, response: str, section_names: List[str]) -> Dict[str, str]:
        """
        Extract specific sections from response

        Args:
            response: Raw response text
            section_names: List of section names to extract

        Returns:
            Dictionary of section names to content
        """
        parsed = self.parse(response)
        extracted = {}

        for name in section_names:
            normalized_name = self._normalize_section_key(name)
            if normalized_name in parsed.sections:
                extracted[name] = parsed.sections[normalized_name]
            else:
                logger.warning(f"Section '{name}' not found in response")
                extracted[name] = ""

        return extracted

    def extract_metrics(self, response: str) -> Dict[str, float]:
        """
        Extract numerical metrics from response

        Args:
            response: Raw response text

        Returns:
            Dictionary of metric names to values
        """
        metrics = {}

        # Pattern for number with label
        # Matches: "NPV: $1,234,567", "IRR: 12.5%", "Payback: 7.2 years"
        pattern = re.compile(
            r'([A-Za-z][A-Za-z\s]*?):\s*[$]?\s*([-+]?\d{1,3}(?:,\d{3})*(?:\.\d+)?)\s*([%$]?)',
            re.MULTILINE
        )

        for match in pattern.finditer(response):
            metric_name = match.group(1).strip()
            value_str = match.group(2).replace(',', '')
            unit = match.group(3)

            try:
                value = float(value_str)
                key = self._normalize_section_key(metric_name)
                metrics[key] = value

                # Store unit if present
                if unit:
                    metrics[f"{key}_unit"] = unit

            except ValueError:
                logger.warning(f"Could not parse metric value: {value_str}")

        return metrics

    def extract_lists(self, response: str) -> Dict[str, List[str]]:
        """
        Extract lists from response

        Args:
            response: Raw response text

        Returns:
            Dictionary of list types to items
        """
        lists = {
            "bullet_points": [],
            "numbered_items": [],
            "all_items": []
        }

        # Extract bullet points
        bullet_pattern = re.compile(r'^\s*[-*+]\s+(.+)$', re.MULTILINE)
        lists["bullet_points"] = bullet_pattern.findall(response)

        # Extract numbered items
        numbered_pattern = re.compile(r'^\s*\d+\.\s+(.+)$', re.MULTILINE)
        lists["numbered_items"] = numbered_pattern.findall(response)

        # All items
        lists["all_items"] = lists["bullet_points"] + lists["numbered_items"]

        return lists

    def extract_recommendations(self, response: str) -> List[Dict[str, str]]:
        """
        Extract recommendations from response

        Args:
            response: Raw response text

        Returns:
            List of recommendations with details
        """
        recommendations = []

        # Look for recommendation sections
        parsed = self.parse(response)

        for section_key, content in parsed.sections.items():
            if "recommend" in section_key.lower():
                # Extract bullet points or numbered items
                items = self.extract_lists(content)

                for item in items["all_items"]:
                    recommendations.append({
                        "recommendation": item,
                        "section": section_key
                    })

        return recommendations

    def validate_response(
        self,
        response: str,
        required_sections: Optional[List[str]] = None,
        min_length: int = 100
    ) -> tuple[bool, List[str]]:
        """
        Validate response meets requirements

        Args:
            response: Raw response text
            required_sections: List of required section names
            min_length: Minimum response length

        Returns:
            Tuple of (is_valid, list of errors)
        """
        errors = []

        # Check minimum length
        if len(response.strip()) < min_length:
            errors.append(f"Response too short: {len(response)} < {min_length}")

        # Check required sections
        if required_sections:
            parsed = self.parse(response)
            for section in required_sections:
                normalized = self._normalize_section_key(section)
                if normalized not in parsed.sections:
                    errors.append(f"Required section missing: {section}")

        return len(errors) == 0, errors

    def format_for_display(self, response: str, format: str = "html") -> str:
        """
        Format response for display

        Args:
            response: Raw response text
            format: Output format (html, plain, markdown)

        Returns:
            Formatted response
        """
        if format == "html":
            return self._markdown_to_html(response)
        elif format == "plain":
            return self._strip_markdown(response)
        else:
            return response

    def _markdown_to_html(self, text: str) -> str:
        """Convert markdown to basic HTML"""
        html = text

        # Headings
        html = re.sub(r'^######\s+(.+)$', r'<h6>\1</h6>', html, flags=re.MULTILINE)
        html = re.sub(r'^#####\s+(.+)$', r'<h5>\1</h5>', html, flags=re.MULTILINE)
        html = re.sub(r'^####\s+(.+)$', r'<h4>\1</h4>', html, flags=re.MULTILINE)
        html = re.sub(r'^###\s+(.+)$', r'<h3>\1</h3>', html, flags=re.MULTILINE)
        html = re.sub(r'^##\s+(.+)$', r'<h2>\1</h2>', html, flags=re.MULTILINE)
        html = re.sub(r'^#\s+(.+)$', r'<h1>\1</h1>', html, flags=re.MULTILINE)

        # Bold
        html = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', html)

        # Italic
        html = re.sub(r'\*(.+?)\*', r'<em>\1</em>', html)

        # Paragraphs
        html = re.sub(r'\n\n', '</p><p>', html)
        html = f'<p>{html}</p>'

        return html

    def _strip_markdown(self, text: str) -> str:
        """Strip markdown formatting"""
        plain = text

        # Remove headings
        plain = re.sub(r'^#{1,6}\s+', '', plain, flags=re.MULTILINE)

        # Remove bold/italic
        plain = re.sub(r'\*\*(.+?)\*\*', r'\1', plain)
        plain = re.sub(r'\*(.+?)\*', r'\1', plain)

        # Remove code blocks
        plain = re.sub(r'```.*?```', '', plain, flags=re.DOTALL)

        return plain.strip()


# Convenience functions
def parse_response(response: str) -> ParsedResponse:
    """Parse AI response"""
    parser = ResponseParser()
    return parser.parse(response)


def extract_metrics(response: str) -> Dict[str, float]:
    """Extract metrics from response"""
    parser = ResponseParser()
    return parser.extract_metrics(response)


def extract_recommendations(response: str) -> List[Dict[str, str]]:
    """Extract recommendations from response"""
    parser = ResponseParser()
    return parser.extract_recommendations(response)
