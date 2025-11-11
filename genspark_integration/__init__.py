"""
GenSpark AI Orchestration Layer

This module provides intelligent automation capabilities for the Solar PPA Financial Platform.
It includes natural language query interfaces, automated report generation, financial commentary,
risk assessment narratives, and multi-agent coordination.

Key Components:
- client: GenSpark API client with authentication and rate limiting
- orchestrator: Multi-agent coordination and task routing
- prompt_templates: Structured prompts for various AI tasks
- response_parser: Parsing and validation of AI responses
- context_manager: Context and conversation history management
- report_generator: Automated report generation
- chat_interface: Natural language interaction interface
"""

from genspark_integration.client import GenSparkClient
from genspark_integration.orchestrator import AIOrchestrator
from genspark_integration.context_manager import ContextManager
from genspark_integration.report_generator import ReportGenerator
from genspark_integration.chat_interface import ChatInterface

__version__ = "1.0.0"
__all__ = [
    "GenSparkClient",
    "AIOrchestrator",
    "ContextManager",
    "ReportGenerator",
    "ChatInterface",
]
