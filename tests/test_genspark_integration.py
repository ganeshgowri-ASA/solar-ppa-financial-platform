"""
Comprehensive Tests for GenSpark AI Integration

Tests all components of the GenSpark integration including client,
orchestrator, templates, parser, context manager, report generator,
and chat interface.
"""

import pytest
import asyncio
from unittest.mock import Mock, patch, AsyncMock
from datetime import datetime
import json

# Import modules to test
from genspark_integration.client import GenSparkClient, RateLimiter
from genspark_integration.orchestrator import (
    AIOrchestrator,
    Task,
    TaskType,
    TaskPriority,
    Agent
)
from genspark_integration.prompt_templates import (
    PromptTemplateManager,
    PromptType,
    get_template
)
from genspark_integration.response_parser import (
    ResponseParser,
    ResponseFormat,
    ParsedResponse
)
from genspark_integration.context_manager import (
    ContextManager,
    ProjectContext,
    Conversation,
    Message
)
from genspark_integration.report_generator import ReportGenerator, ReportFormat
from genspark_integration.chat_interface import ChatInterface, ChatResponse


# ============================================================================
# Rate Limiter Tests
# ============================================================================

class TestRateLimiter:
    """Test rate limiting functionality"""

    def test_rate_limiter_initialization(self):
        """Test rate limiter initialization"""
        limiter = RateLimiter(requests_per_minute=60)
        assert limiter.requests_per_minute == 60
        assert limiter.tokens == 60.0

    def test_rate_limiter_acquire(self):
        """Test token acquisition"""
        limiter = RateLimiter(requests_per_minute=60)

        # Should be able to acquire
        assert limiter.acquire() == True
        assert limiter.tokens < 60.0

    def test_rate_limiter_exhaustion(self):
        """Test rate limit exhaustion"""
        limiter = RateLimiter(requests_per_minute=5)

        # Exhaust tokens
        for _ in range(5):
            assert limiter.acquire() == True

        # Should fail to acquire
        assert limiter.acquire() == False

    def test_rate_limiter_wait_time(self):
        """Test wait time calculation"""
        limiter = RateLimiter(requests_per_minute=60)
        limiter.tokens = 0.0

        wait_time = limiter.wait_time()
        assert wait_time > 0


# ============================================================================
# Client Tests
# ============================================================================

class TestGenSparkClient:
    """Test GenSpark API client"""

    def test_client_initialization(self):
        """Test client initialization"""
        client = GenSparkClient(api_key="test_key")
        assert client.api_key == "test_key"
        assert client.model == "genspark-pro"
        assert isinstance(client.rate_limiter, RateLimiter)

    def test_cache_key_generation(self):
        """Test cache key generation"""
        client = GenSparkClient(api_key="test_key")
        key1 = client._get_cache_key("test prompt", temperature=0.7)
        key2 = client._get_cache_key("test prompt", temperature=0.7)
        key3 = client._get_cache_key("different prompt", temperature=0.7)

        assert key1 == key2
        assert key1 != key3

    def test_cache_operations(self):
        """Test cache operations"""
        client = GenSparkClient(api_key="test_key", cache_enabled=True)
        key = "test_key"
        value = "test_value"

        # Update cache
        client._update_cache(key, value)
        assert client._check_cache(key) == value

        # Clear cache
        client.clear_cache()
        assert client._check_cache(key) is None

    @pytest.mark.asyncio
    async def test_generate_with_mock(self):
        """Test generate method with mock"""
        client = GenSparkClient(api_key="test_key")

        # Mock the _make_request method
        mock_response = {
            "choices": [
                {
                    "message": {
                        "content": "Test response"
                    }
                }
            ]
        }

        with patch.object(client, '_make_request', new=AsyncMock(return_value=mock_response)):
            result = await client.generate("Test prompt")
            assert result == "Test response"

    def test_cache_stats(self):
        """Test cache statistics"""
        client = GenSparkClient(api_key="test_key", cache_enabled=True)
        stats = client.get_cache_stats()

        assert "size" in stats
        assert "enabled" in stats
        assert stats["enabled"] == True


# ============================================================================
# Prompt Template Tests
# ============================================================================

class TestPromptTemplates:
    """Test prompt templates"""

    def test_template_manager_initialization(self):
        """Test template manager initialization"""
        manager = PromptTemplateManager()
        templates = manager.get_all_templates()

        assert len(templates) > 0
        assert PromptType.EXECUTIVE_SUMMARY in templates
        assert PromptType.FINANCIAL_ANALYSIS in templates

    def test_get_template(self):
        """Test getting specific template"""
        template = get_template(PromptType.EXECUTIVE_SUMMARY)

        assert template.name == "Executive Summary"
        assert len(template.system_prompt) > 0
        assert len(template.user_prompt_template) > 0

    def test_template_formatting(self):
        """Test template formatting"""
        template = get_template(PromptType.EXECUTIVE_SUMMARY)

        formatted = template.format(
            project_details="Test project",
            financial_metrics="Test metrics",
            risk_assessment="Test risks"
        )

        assert "Test project" in formatted
        assert "Test metrics" in formatted
        assert "Test risks" in formatted

    def test_list_templates(self):
        """Test listing all templates"""
        manager = PromptTemplateManager()
        templates_list = manager.list_templates()

        assert isinstance(templates_list, dict)
        assert len(templates_list) > 0
        assert "executive_summary" in templates_list

    def test_custom_template(self):
        """Test creating custom template"""
        manager = PromptTemplateManager()

        custom = manager.create_custom_template(
            name="Custom Template",
            system_prompt="Custom system",
            user_prompt_template="Custom {variable}",
            description="Test custom template"
        )

        assert custom.name == "Custom Template"
        assert custom.format(variable="test") == "Custom test"


# ============================================================================
# Response Parser Tests
# ============================================================================

class TestResponseParser:
    """Test response parser"""

    def test_parser_initialization(self):
        """Test parser initialization"""
        parser = ResponseParser()
        assert parser is not None

    def test_detect_format_json(self):
        """Test JSON format detection"""
        parser = ResponseParser()
        json_text = '{"key": "value"}'

        format = parser._detect_format(json_text)
        assert format == ResponseFormat.JSON

    def test_detect_format_markdown(self):
        """Test Markdown format detection"""
        parser = ResponseParser()
        markdown_text = "# Heading\n\nContent"

        format = parser._detect_format(markdown_text)
        assert format == ResponseFormat.MARKDOWN

    def test_parse_json(self):
        """Test JSON parsing"""
        parser = ResponseParser()
        json_text = '{"name": "Test", "value": 123}'

        result = parser.parse(json_text, ResponseFormat.JSON)

        assert result.is_valid
        assert result.format == ResponseFormat.JSON
        assert "name" in result.sections

    def test_parse_markdown(self):
        """Test Markdown parsing"""
        parser = ResponseParser()
        markdown_text = """# Executive Summary

This is the summary content.

## Financial Metrics

NPV: $1,250,000
IRR: 12.5%

## Risks

- Risk 1
- Risk 2
"""

        result = parser.parse(markdown_text)

        assert result.is_valid
        assert result.format == ResponseFormat.MARKDOWN
        assert len(result.sections) > 0
        assert "executive_summary" in result.sections

    def test_extract_metrics(self):
        """Test metrics extraction"""
        parser = ResponseParser()
        text = """
        Project Metrics:
        NPV: $1,250,000
        IRR: 12.5%
        Payback: 7.2 years
        LCOE: $0.08/kWh
        """

        metrics = parser.extract_metrics(text)

        assert "npv" in metrics
        assert "irr" in metrics
        assert metrics["irr"] == 12.5

    def test_extract_lists(self):
        """Test list extraction"""
        parser = ResponseParser()
        text = """
        Bullet points:
        - Item 1
        - Item 2
        - Item 3

        Numbered:
        1. First
        2. Second
        3. Third
        """

        lists = parser.extract_lists(text)

        assert len(lists["bullet_points"]) == 3
        assert len(lists["numbered_items"]) == 3

    def test_validate_response(self):
        """Test response validation"""
        parser = ResponseParser()

        # Valid response
        valid_text = "This is a valid response with sufficient length for testing purposes."
        is_valid, errors = parser.validate_response(valid_text, min_length=10)
        assert is_valid

        # Too short
        short_text = "Short"
        is_valid, errors = parser.validate_response(short_text, min_length=100)
        assert not is_valid
        assert len(errors) > 0


# ============================================================================
# Context Manager Tests
# ============================================================================

class TestContextManager:
    """Test context manager"""

    def test_context_manager_initialization(self):
        """Test context manager initialization"""
        manager = ContextManager(storage_path="/tmp/test_contexts")
        assert manager.storage_path.exists()

    def test_create_project(self):
        """Test project creation"""
        manager = ContextManager(storage_path="/tmp/test_contexts")

        project = manager.create_project(
            project_id="test_001",
            project_name="Test Project"
        )

        assert project.project_id == "test_001"
        assert project.project_name == "Test Project"
        assert manager.active_project_id == "test_001"

    def test_get_project(self):
        """Test getting project"""
        manager = ContextManager(storage_path="/tmp/test_contexts")

        manager.create_project(
            project_id="test_002",
            project_name="Test Project 2"
        )

        project = manager.get_project("test_002")
        assert project is not None
        assert project.project_name == "Test Project 2"

    def test_update_project(self):
        """Test updating project"""
        manager = ContextManager(storage_path="/tmp/test_contexts")

        manager.create_project(
            project_id="test_003",
            project_name="Test Project 3"
        )

        manager.update_project(
            "test_003",
            financial_metrics={"npv": "$1M"}
        )

        project = manager.get_project("test_003")
        assert project.financial_metrics["npv"] == "$1M"

    def test_create_conversation(self):
        """Test conversation creation"""
        manager = ContextManager(storage_path="/tmp/test_contexts")

        conversation = manager.create_conversation(
            conversation_id="conv_001",
            title="Test Conversation"
        )

        assert conversation.id == "conv_001"
        assert conversation.title == "Test Conversation"

    def test_add_message(self):
        """Test adding message to conversation"""
        manager = ContextManager(storage_path="/tmp/test_contexts")

        manager.create_conversation(
            conversation_id="conv_002",
            title="Test Conversation 2"
        )

        manager.add_message(
            "conv_002",
            role="user",
            content="Test message"
        )

        messages = manager.get_conversation_history("conv_002")
        assert len(messages) == 1
        assert messages[0].content == "Test message"

    def test_context_for_prompt(self):
        """Test getting context for prompt"""
        manager = ContextManager(storage_path="/tmp/test_contexts")

        # Create project
        manager.create_project(
            project_id="test_004",
            project_name="Test Project 4",
            financial_metrics={"npv": "$1M"}
        )

        # Get context
        context = manager.get_context_for_prompt(
            include_project=True,
            include_conversation=False
        )

        assert len(context) > 0
        assert "Test Project 4" in context


# ============================================================================
# Orchestrator Tests
# ============================================================================

class TestAIOrchestrator:
    """Test AI orchestrator"""

    def test_orchestrator_initialization(self):
        """Test orchestrator initialization"""
        orchestrator = AIOrchestrator()
        assert orchestrator is not None
        assert len(orchestrator.agents) > 0

    def test_agent_initialization(self):
        """Test agent initialization"""
        orchestrator = AIOrchestrator()

        assert "analyst" in orchestrator.agents
        assert "engineer" in orchestrator.agents
        assert "risk_specialist" in orchestrator.agents

    def test_create_task(self):
        """Test task creation"""
        orchestrator = AIOrchestrator()

        task = orchestrator.create_task(
            task_id="task_001",
            task_type=TaskType.QUESTION_ANSWER,
            description="Test task",
            prompt_type=PromptType.QUESTION_ANSWER,
            data={"question": "Test?"}
        )

        assert task.id == "task_001"
        assert task.type == TaskType.QUESTION_ANSWER
        assert task.status == "pending"

    def test_select_agent(self):
        """Test agent selection"""
        orchestrator = AIOrchestrator()

        task = Task(
            id="test",
            type=TaskType.RISK_ASSESSMENT,
            description="Test",
            prompt_type=PromptType.RISK_ASSESSMENT
        )

        agent = orchestrator._select_agent(task)
        assert agent.name == "Risk Specialist"

    def test_check_dependencies(self):
        """Test dependency checking"""
        orchestrator = AIOrchestrator()

        # Create tasks with dependencies
        task1 = orchestrator.create_task(
            task_id="task1",
            task_type=TaskType.ANALYSIS,
            description="Task 1",
            prompt_type=PromptType.FINANCIAL_ANALYSIS
        )

        task2 = orchestrator.create_task(
            task_id="task2",
            task_type=TaskType.ANALYSIS,
            description="Task 2",
            prompt_type=PromptType.FINANCIAL_ANALYSIS,
            dependencies=["task1"]
        )

        # Task 2 should not be ready (task 1 not completed)
        assert not orchestrator._check_dependencies(task2)

        # Complete task 1
        task1.mark_completed("result")
        orchestrator.completed_tasks["task1"] = task1

        # Task 2 should now be ready
        assert orchestrator._check_dependencies(task2)

    def test_get_task_status(self):
        """Test getting task status"""
        orchestrator = AIOrchestrator()

        task = orchestrator.create_task(
            task_id="status_test",
            task_type=TaskType.QUESTION_ANSWER,
            description="Status test",
            prompt_type=PromptType.QUESTION_ANSWER
        )

        status = orchestrator.get_task_status("status_test")
        assert status is not None
        assert status["status"] == "pending"


# ============================================================================
# Report Generator Tests
# ============================================================================

class TestReportGenerator:
    """Test report generator"""

    def test_report_generator_initialization(self):
        """Test report generator initialization"""
        generator = ReportGenerator()
        assert generator is not None

    def test_format_report_markdown(self):
        """Test markdown formatting"""
        generator = ReportGenerator()

        mock_report = ParsedResponse(
            raw_text="# Test Report\n\nContent here.",
            format=ResponseFormat.MARKDOWN,
            sections={"test": "content"},
            metadata={},
            is_valid=True,
            errors=[]
        )

        formatted = generator.format_report_markdown(
            mock_report,
            title="Test Report",
            metadata={"author": "Test"}
        )

        assert "# Test Report" in formatted
        assert "author" in formatted.lower()
        assert "Generated on" in formatted

    @pytest.mark.asyncio
    async def test_export_report_json(self):
        """Test JSON export"""
        generator = ReportGenerator()

        mock_report = ParsedResponse(
            raw_text="Test content",
            format=ResponseFormat.MARKDOWN,
            sections={"test": "content"},
            metadata={},
            is_valid=True,
            errors=[]
        )

        output_path = "/tmp/test_report.json"

        await generator.export_report(
            mock_report,
            output_path,
            ReportFormat.JSON,
            title="Test Report"
        )

        # Verify file exists
        from pathlib import Path
        assert Path(output_path).exists()

        # Verify content
        with open(output_path) as f:
            data = json.load(f)
            assert data["title"] == "Test Report"


# ============================================================================
# Chat Interface Tests
# ============================================================================

class TestChatInterface:
    """Test chat interface"""

    def test_chat_interface_initialization(self):
        """Test chat interface initialization"""
        interface = ChatInterface()
        assert interface is not None

    def test_start_conversation(self):
        """Test starting conversation"""
        interface = ChatInterface()

        conv_id = interface.start_conversation(title="Test Chat")
        assert conv_id is not None
        assert interface.current_conversation_id == conv_id

    def test_classify_query(self):
        """Test query classification"""
        interface = ChatInterface()

        # Question
        query_type = interface._classify_query("What is the NPV?")
        assert query_type == "question"

        # Recommendation
        query_type = interface._classify_query("Can you recommend improvements?")
        assert query_type == "recommendation"

        # Analysis
        query_type = interface._classify_query("Analyze the financial metrics")
        assert query_type == "analysis"

    def test_generate_suggestions(self):
        """Test suggestion generation"""
        interface = ChatInterface()

        suggestions = interface._generate_suggestions(
            "What is the NPV?",
            "The NPV is $1.25M"
        )

        assert len(suggestions) > 0
        assert isinstance(suggestions, list)

    def test_conversation_history(self):
        """Test getting conversation history"""
        interface = ChatInterface()

        conv_id = interface.start_conversation()
        interface.context_manager.add_message(
            conv_id,
            role="user",
            content="Test message"
        )

        history = interface.get_conversation_history(conv_id)
        assert len(history) == 1
        assert history[0].content == "Test message"


# ============================================================================
# Integration Tests
# ============================================================================

class TestIntegration:
    """Integration tests across modules"""

    def test_end_to_end_context_flow(self):
        """Test end-to-end context flow"""
        # Create context manager
        context_manager = ContextManager(storage_path="/tmp/test_integration")

        # Create project
        project = context_manager.create_project(
            project_id="integration_test",
            project_name="Integration Test Project",
            financial_metrics={"npv": "$1M", "irr": "12%"}
        )

        # Create conversation
        conversation = context_manager.create_conversation(
            conversation_id="integration_conv",
            title="Integration Test"
        )

        # Add messages
        context_manager.add_message(
            "integration_conv",
            role="user",
            content="Test question"
        )

        # Get context
        context = context_manager.get_context_for_prompt()

        assert len(context) > 0
        assert "Integration Test Project" in context

    @pytest.mark.asyncio
    async def test_chat_with_context(self):
        """Test chat interface with context"""
        # Setup
        context_manager = ContextManager(storage_path="/tmp/test_chat_context")
        interface = ChatInterface(context_manager=context_manager)

        # Create project
        context_manager.create_project(
            project_id="chat_test",
            project_name="Chat Test Project",
            financial_metrics={"npv": "$1M"}
        )

        # Start conversation
        conv_id = interface.start_conversation()

        # Mock the orchestrator's answer_question method
        async def mock_answer(question, use_context=True):
            return "This is a mock response"

        with patch.object(interface.orchestrator, 'answer_question', side_effect=mock_answer):
            response = await interface.chat("What is the NPV?")

            assert response.content == "This is a mock response"
            assert response.metadata["conversation_id"] == conv_id


# ============================================================================
# Pytest Configuration
# ============================================================================

@pytest.fixture
def mock_client():
    """Mock GenSpark client for testing"""
    client = Mock(spec=GenSparkClient)
    client.generate = AsyncMock(return_value="Mock response")
    return client


@pytest.fixture
def sample_project_data():
    """Sample project data for testing"""
    return {
        "project_details": {
            "name": "Test Solar Project",
            "location": "California",
            "capacity": "500 kW"
        },
        "financial_metrics": {
            "npv": "$1,250,000",
            "irr": "12.5%",
            "payback": "7.2 years",
            "lcoe": "$0.08/kWh"
        },
        "risk_assessment": {
            "technical_risk": "Low",
            "financial_risk": "Medium",
            "regulatory_risk": "Low"
        }
    }


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
