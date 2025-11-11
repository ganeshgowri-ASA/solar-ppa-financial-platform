# GenSpark AI Orchestration Layer

Production-ready AI integration for intelligent automation of solar PPA financial platform.

## Overview

The GenSpark AI Orchestration Layer provides comprehensive AI capabilities for the Solar PPA Financial Platform, including:

- **Natural Language Query Interface**: Ask questions about your project in plain English
- **Automated Report Generation**: Generate executive summaries, technical reports, and financial analyses
- **Multi-Agent Coordination**: Specialized AI agents for different domains (financial, technical, risk)
- **Context Management**: Maintains project state and conversation history
- **Streaming Responses**: Real-time streaming for better user experience
- **Rate Limiting**: Built-in rate limiting and retry logic
- **Response Caching**: Intelligent caching for improved performance

## Architecture

```
genspark_integration/
├── __init__.py              # Package initialization
├── client.py                # GenSpark API client with rate limiting
├── orchestrator.py          # Multi-agent coordination and task routing
├── prompt_templates.py      # Structured prompts for various tasks
├── response_parser.py       # Parse and validate AI responses
├── context_manager.py       # Project context and conversation history
├── report_generator.py      # Automated report generation
└── chat_interface.py        # Natural language chat interface
```

## Components

### 1. GenSpark Client (`client.py`)

High-performance API client with advanced features:

```python
from genspark_integration.client import GenSparkClient

client = GenSparkClient(
    api_key="your-api-key",
    model="genspark-pro",
    cache_enabled=True
)

# Generate response
response = await client.generate(
    prompt="What is the NPV of this project?",
    temperature=0.7
)

# Streaming response
async for chunk in client.generate_stream(prompt="..."):
    print(chunk, end="")
```

**Features:**
- Automatic rate limiting (60 req/min, 1000 req/hour)
- Exponential backoff retry logic
- Response caching
- Streaming support
- Async/await support

### 2. Orchestrator (`orchestrator.py`)

Multi-agent coordination for complex workflows:

```python
from genspark_integration.orchestrator import AIOrchestrator

orchestrator = AIOrchestrator()

# Answer question
answer = await orchestrator.answer_question(
    "What are the main risks for this project?"
)

# Generate report
report = await orchestrator.generate_report(
    report_type=PromptType.RISK_ASSESSMENT,
    data=project_data
)

# Get recommendations
recommendations = await orchestrator.get_recommendations(
    current_config=config,
    constraints=constraints
)
```

**Specialized Agents:**
- **Financial Analyst**: Financial analysis and metrics
- **Systems Engineer**: Technical feasibility and design
- **Risk Specialist**: Risk assessment and mitigation
- **Optimization Consultant**: Performance optimization
- **General Assistant**: Q&A and general queries

### 3. Prompt Templates (`prompt_templates.py`)

Pre-built templates for common tasks:

```python
from genspark_integration.prompt_templates import PromptType, get_template

# Get template
template = get_template(PromptType.EXECUTIVE_SUMMARY)

# Format with data
prompt = template.format(
    project_details=details,
    financial_metrics=metrics,
    risk_assessment=risks
)
```

**Available Templates:**
- Executive Summary
- Technical Feasibility
- Financial Analysis
- Risk Assessment
- Component Selection Rationale
- Optimization Recommendations
- Sensitivity Analysis Interpretation
- Investment Pitch
- Question Answering
- Data Interpretation

### 4. Response Parser (`response_parser.py`)

Parse and extract structured data from AI responses:

```python
from genspark_integration.response_parser import ResponseParser

parser = ResponseParser()

# Parse response
result = parser.parse(ai_response)

print(result.sections)      # Dictionary of sections
print(result.metadata)      # Extracted metadata
print(result.is_valid)      # Validation status

# Extract specific data
metrics = parser.extract_metrics(ai_response)
recommendations = parser.extract_recommendations(ai_response)
lists = parser.extract_lists(ai_response)
```

**Supported Formats:**
- Markdown
- JSON
- Plain text
- Structured text

### 5. Context Manager (`context_manager.py`)

Maintain project context and conversation history:

```python
from genspark_integration.context_manager import get_context_manager

context = get_context_manager()

# Create project
project = context.create_project(
    project_id="solar_001",
    project_name="California Solar Farm",
    financial_metrics={"npv": "$1.25M", "irr": "12.5%"}
)

# Create conversation
conv_id = context.create_conversation(
    conversation_id="conv_001",
    title="Project Discussion"
)

# Add messages
context.add_message(conv_id, "user", "What is the NPV?")
context.add_message(conv_id, "assistant", "The NPV is $1.25M")

# Get context for AI prompt
prompt_context = context.get_context_for_prompt()
```

**Features:**
- Project state management
- Conversation history
- Context injection for AI prompts
- Persistent storage
- Export/import capabilities

### 6. Report Generator (`report_generator.py`)

Automated generation of comprehensive reports:

```python
from genspark_integration.report_generator import ReportGenerator, ReportFormat

generator = ReportGenerator()

# Generate executive summary
summary = await generator.generate_executive_summary(project_data)

# Generate comprehensive report
reports = await generator.generate_comprehensive_report(
    project_data,
    include_sections=["executive_summary", "financial_analysis", "risk_assessment"]
)

# Export report
await generator.export_report(
    summary,
    "output/executive_summary.md",
    format=ReportFormat.MARKDOWN,
    title="Executive Summary"
)
```

**Report Types:**
- Executive Summary
- Technical Feasibility
- Financial Analysis
- Risk Assessment
- Component Selection Rationale
- Optimization Recommendations
- Sensitivity Analysis
- Investment Pitch
- Comprehensive (all sections)

**Export Formats:**
- Markdown
- HTML
- JSON
- PDF (requires additional libraries)
- DOCX (requires additional libraries)

### 7. Chat Interface (`chat_interface.py`)

Natural language interaction interface:

```python
from genspark_integration.chat_interface import ChatInterface

interface = ChatInterface()

# Start conversation
conv_id = interface.start_conversation(title="Project Analysis")

# Chat
response = await interface.chat("What is the expected ROI?")
print(response.content)
print(response.sources)
print(response.suggestions)

# Domain-specific queries
financial_response = await interface.ask_about_financials(
    "How does NPV compare to industry benchmarks?"
)

technical_response = await interface.ask_about_technical(
    "What are the system specifications?"
)

# Get recommendations
recommendations = await interface.get_recommendation(
    area="component selection",
    constraints={"budget": 1000000}
)

# Streaming chat
async for chunk in interface.chat_stream("Explain the risks"):
    print(chunk, end="")
```

**Features:**
- Context-aware responses
- Query classification
- Follow-up suggestions
- Source attribution
- Conversation management
- Domain-specific queries

## Installation

1. Install dependencies:

```bash
pip install -r requirements.txt
```

2. Set up API key:

```bash
export GENSPARK_API_KEY="your-api-key"
```

Or create a `.env` file:

```
GENSPARK_API_KEY=your-api-key
```

## Usage Examples

### Quick Start

```python
import asyncio
from genspark_integration import ChatInterface, ReportGenerator

async def main():
    # Initialize
    chat = ChatInterface()

    # Ask question
    response = await chat.chat("What are the key financial metrics?")
    print(response.content)

    # Generate report
    generator = ReportGenerator()
    report = await generator.generate_executive_summary(project_data)
    print(report.raw_text)

asyncio.run(main())
```

### Streamlit Integration

The AI Assistant is available in the Streamlit app at:

```bash
streamlit run streamlit_app/pages/9_🤖_AI_Assistant.py
```

Features in Streamlit app:
- Interactive chat interface
- Report generation with preview
- Project context management
- Conversation history
- Export capabilities

### Advanced Usage

#### Custom Workflows

```python
from genspark_integration.orchestrator import AIOrchestrator, TaskType

orchestrator = AIOrchestrator()

# Define workflow
workflow = [
    {
        "task_id": "analyze",
        "task_type": TaskType.ANALYSIS,
        "description": "Analyze financials",
        "prompt_type": PromptType.FINANCIAL_ANALYSIS,
        "data": financial_data
    },
    {
        "task_id": "recommend",
        "task_type": TaskType.RECOMMENDATION,
        "description": "Generate recommendations",
        "prompt_type": PromptType.OPTIMIZATION_RECOMMENDATIONS,
        "data": optimization_data,
        "dependencies": ["analyze"]  # Wait for analysis
    }
]

# Execute workflow
results = await orchestrator.execute_workflow(workflow)
```

#### Custom Templates

```python
from genspark_integration.prompt_templates import PromptTemplateManager

manager = PromptTemplateManager()

# Create custom template
custom_template = manager.create_custom_template(
    name="Custom Analysis",
    system_prompt="You are a specialized analyst...",
    user_prompt_template="Analyze {data} considering {constraints}",
    temperature=0.6
)

# Use template
prompt = custom_template.format(data=data, constraints=constraints)
```

## Configuration

### Environment Variables

- `GENSPARK_API_KEY`: API key for GenSpark (required)
- `GENSPARK_BASE_URL`: Custom API base URL (optional)
- `GENSPARK_MODEL`: Default model to use (default: "genspark-pro")

### Rate Limiting

Default rate limits:
- 60 requests per minute
- 1000 requests per hour

Customize:

```python
from genspark_integration.client import GenSparkClient, RateLimiter

client = GenSparkClient(
    rate_limiter=RateLimiter(
        requests_per_minute=100,
        requests_per_hour=2000
    )
)
```

### Caching

Enable/disable caching:

```python
client = GenSparkClient(cache_enabled=True)

# Clear cache
client.clear_cache()

# Get cache stats
stats = client.get_cache_stats()
```

## Testing

Run tests:

```bash
# Run all tests
pytest tests/test_genspark_integration.py -v

# Run specific test
pytest tests/test_genspark_integration.py::TestGenSparkClient -v

# Run with coverage
pytest tests/test_genspark_integration.py --cov=genspark_integration --cov-report=html
```

## Best Practices

1. **API Key Security**: Never commit API keys. Use environment variables or secure vaults.

2. **Rate Limiting**: Respect rate limits. The client handles this automatically.

3. **Error Handling**: Wrap AI calls in try-except blocks:

```python
try:
    response = await client.generate(prompt)
except Exception as e:
    logger.error(f"AI generation failed: {str(e)}")
    # Fallback logic
```

4. **Context Management**: Always provide relevant context for better responses:

```python
context = context_manager.get_relevant_context(query)
response = await orchestrator.answer_question(query, use_context=True)
```

5. **Caching**: Enable caching for repeated queries to save costs and improve performance.

6. **Streaming**: Use streaming for long responses to improve user experience:

```python
async for chunk in client.generate_stream(prompt):
    yield chunk
```

## Performance

### Benchmarks

- Average response time: 2-5 seconds
- Streaming first token: < 500ms
- Cache hit latency: < 10ms
- Rate limit handling: Automatic with exponential backoff

### Optimization Tips

1. Use caching for repeated queries
2. Batch requests when possible
3. Use appropriate temperature settings (lower = faster, more deterministic)
4. Enable streaming for better perceived performance
5. Use specific agents for specialized tasks

## Troubleshooting

### Common Issues

**"No API key provided"**
- Set `GENSPARK_API_KEY` environment variable
- Or pass `api_key` parameter to client

**"Rate limit exceeded"**
- Client automatically waits and retries
- Reduce request frequency
- Increase rate limits if possible

**"Context too large"**
- Reduce conversation history limit
- Use `get_relevant_context()` instead of full context
- Split large reports into sections

**"Invalid response format"**
- Check response parser settings
- Validate expected format matches actual
- Use `response.is_valid` and `response.errors`

### Debug Mode

Enable detailed logging:

```python
import logging

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger("genspark_integration")
```

## Contributing

Contributions welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Write tests for new features
4. Follow PEP 8 style guidelines
5. Submit a pull request

## License

MIT License - see LICENSE file

## Support

For issues and questions:
- GitHub Issues: [Project Issues](https://github.com/ganeshgowri-ASA/solar-ppa-financial-platform/issues)
- Documentation: See this README and inline code documentation

## Roadmap

- [ ] Support for additional AI models
- [ ] Enhanced semantic search for context retrieval
- [ ] Multi-language support
- [ ] Advanced report templates
- [ ] Real-time collaboration features
- [ ] Integration with external data sources
- [ ] Voice interface support
- [ ] Mobile app integration

## Version History

### v1.0.0 (Current)
- Initial release
- Core AI orchestration capabilities
- Multi-agent coordination
- Report generation
- Chat interface
- Context management
- Comprehensive test suite

## Acknowledgments

- GenSpark AI for the underlying AI capabilities
- Solar PPA Financial Platform team
- Open source community

---

**Built with ❤️ for intelligent solar project analysis**
