# Contributing to Solar PPA Financial Platform

Thank you for your interest in contributing to the Solar PPA Financial Platform! This document provides guidelines and instructions for contributing.

## Table of Contents

1. [Code of Conduct](#code-of-conduct)
2. [Getting Started](#getting-started)
3. [Development Workflow](#development-workflow)
4. [Coding Standards](#coding-standards)
5. [Testing Requirements](#testing-requirements)
6. [Pull Request Process](#pull-request-process)
7. [Documentation](#documentation)
8. [Community](#community)

## Code of Conduct

### Our Pledge

We are committed to providing a welcoming and inspiring community for all. We pledge to make participation in our project a harassment-free experience for everyone, regardless of age, body size, disability, ethnicity, gender identity and expression, level of experience, nationality, personal appearance, race, religion, or sexual identity and orientation.

### Our Standards

**Examples of behavior that contributes to a positive environment:**

- Using welcoming and inclusive language
- Being respectful of differing viewpoints and experiences
- Gracefully accepting constructive criticism
- Focusing on what is best for the community
- Showing empathy towards other community members

**Examples of unacceptable behavior:**

- The use of sexualized language or imagery
- Trolling, insulting/derogatory comments, and personal or political attacks
- Public or private harassment
- Publishing others' private information without explicit permission
- Other conduct which could reasonably be considered inappropriate in a professional setting

### Enforcement

Instances of abusive, harassing, or otherwise unacceptable behavior may be reported by contacting the project team. All complaints will be reviewed and investigated promptly and fairly.

## Getting Started

### Prerequisites

Before you begin, ensure you have:

- Python 3.10 or higher
- Git
- A GitHub account
- Familiarity with git workflows
- Basic understanding of solar PV systems (helpful but not required)

### Setting Up Development Environment

1. **Fork the repository**

   Click the "Fork" button at the top right of the repository page.

2. **Clone your fork**

   ```bash
   git clone https://github.com/YOUR_USERNAME/solar-ppa-financial-platform.git
   cd solar-ppa-financial-platform
   ```

3. **Add upstream remote**

   ```bash
   git remote add upstream https://github.com/ganeshgowri-ASA/solar-ppa-financial-platform.git
   ```

4. **Create virtual environment**

   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

5. **Install dependencies**

   ```bash
   pip install -e ".[dev,docs]"
   ```

6. **Install pre-commit hooks**

   ```bash
   pre-commit install
   ```

7. **Verify installation**

   ```bash
   pytest
   ```

## Development Workflow

### 1. Create a Branch

Always create a new branch for your work:

```bash
# Sync with upstream
git fetch upstream
git checkout main
git merge upstream/main

# Create feature branch
git checkout -b feature/your-feature-name
# or
git checkout -b fix/your-bug-fix
```

**Branch Naming Conventions:**

- `feature/` - New features
- `fix/` - Bug fixes
- `docs/` - Documentation changes
- `refactor/` - Code refactoring
- `test/` - Test additions or modifications
- `perf/` - Performance improvements

### 2. Make Changes

- Write clear, concise code
- Follow coding standards (see below)
- Add tests for new functionality
- Update documentation as needed
- Commit regularly with meaningful messages

### 3. Commit Messages

Follow the [Conventional Commits](https://www.conventionalcommits.org/) specification:

```
<type>(<scope>): <description>

[optional body]

[optional footer]
```

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation only
- `style`: Code style changes (formatting, etc.)
- `refactor`: Code refactoring
- `perf`: Performance improvement
- `test`: Adding tests
- `chore`: Maintenance tasks

**Examples:**

```bash
git commit -m "feat(solar): add bifacial module support"
git commit -m "fix(financial): correct NPV calculation for leap years"
git commit -m "docs(api): update production calculation examples"
```

### 4. Test Your Changes

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html

# Run specific test file
pytest tests/test_solar_calculations.py

# Run linting
black src tests
flake8 src tests
mypy src
```

### 5. Push and Create Pull Request

```bash
# Push to your fork
git push origin feature/your-feature-name
```

Then create a pull request on GitHub.

## Coding Standards

### Python Style Guide

We follow [PEP 8](https://pep8.org/) with some modifications:

- **Line length**: 100 characters (not 79)
- **Imports**: Use absolute imports
- **Quotes**: Double quotes for strings
- **Formatting**: Use Black for automatic formatting

### Code Formatting

**Black** (automatic formatter):
```bash
black src tests
```

**isort** (import sorting):
```bash
isort src tests
```

**flake8** (linting):
```bash
flake8 src tests
```

### Type Hints

Always use type hints for function signatures:

```python
from typing import List, Dict, Optional

def calculate_production(
    capacity_kw: float,
    irradiance: List[float],
    efficiency: float = 0.20
) -> Dict[str, float]:
    """
    Calculate solar production.

    Args:
        capacity_kw: System capacity in kWp
        irradiance: Hourly irradiance values
        efficiency: Module efficiency (default: 0.20)

    Returns:
        dict: Production results with metadata
    """
    pass
```

### Docstrings

Use Google-style docstrings:

```python
def complex_function(param1: int, param2: str, param3: Optional[float] = None) -> bool:
    """
    Short description of function.

    Longer description with more details about what the function does,
    edge cases, and usage examples.

    Args:
        param1: Description of param1
        param2: Description of param2
        param3: Description of param3 (optional)

    Returns:
        bool: Description of return value

    Raises:
        ValueError: When param1 is negative
        TypeError: When param2 is not a string

    Example:
        >>> result = complex_function(10, "test")
        >>> print(result)
        True
    """
    pass
```

### Code Organization

**Module structure:**
```python
"""Module docstring describing the module."""

# Standard library imports
import os
import sys
from datetime import datetime

# Third-party imports
import numpy as np
import pandas as pd
from pydantic import BaseModel

# Local imports
from src.utils import validators
from src.config import settings

# Constants
DEFAULT_EFFICIENCY = 0.20
MAX_TEMPERATURE = 85.0

# Type aliases
ProductionData = Dict[str, float]

# Classes and functions...
```

### Error Handling

Use specific exceptions and provide helpful error messages:

```python
from src.utils.exceptions import ValidationError, CalculationError

def calculate_irradiance(ghi: float, latitude: float) -> float:
    """Calculate POA irradiance."""

    # Validate inputs
    if not -90 <= latitude <= 90:
        raise ValidationError(
            f"Invalid latitude: {latitude}. Must be between -90 and 90."
        )

    if ghi < 0:
        raise ValidationError(
            f"Invalid GHI: {ghi}. Must be non-negative."
        )

    try:
        result = complex_calculation(ghi, latitude)
    except ZeroDivisionError:
        raise CalculationError(
            "Division by zero in irradiance calculation. "
            f"Check input values: GHI={ghi}, latitude={latitude}"
        )

    return result
```

### Logging

Use the `loguru` library for logging:

```python
from loguru import logger

def fetch_weather_data(latitude: float, longitude: float) -> Dict:
    """Fetch weather data from API."""

    logger.info(
        "Fetching weather data",
        extra={"latitude": latitude, "longitude": longitude}
    )

    try:
        data = api_call()
        logger.debug("Weather data fetched successfully", extra={"records": len(data)})
        return data
    except Exception as e:
        logger.error(
            "Failed to fetch weather data",
            extra={"error": str(e), "latitude": latitude, "longitude": longitude}
        )
        raise
```

## Testing Requirements

### Test Coverage

- Minimum coverage: 80%
- All new features must include tests
- Bug fixes should include regression tests

### Writing Tests

Use `pytest` for all tests:

```python
import pytest
from src.modules.solar import calculate_production

def test_calculate_production_basic():
    """Test basic production calculation."""
    result = calculate_production(capacity_kw=1000, irradiance=[800] * 8760)

    assert result['annual_kwh'] > 0
    assert result['capacity_factor'] > 0

def test_calculate_production_zero_irradiance():
    """Test production with zero irradiance."""
    result = calculate_production(capacity_kw=1000, irradiance=[0] * 8760)

    assert result['annual_kwh'] == 0

def test_calculate_production_invalid_capacity():
    """Test that negative capacity raises ValueError."""
    with pytest.raises(ValueError, match="Capacity must be positive"):
        calculate_production(capacity_kw=-100, irradiance=[800] * 8760)

@pytest.fixture
def sample_weather_data():
    """Fixture providing sample weather data."""
    return {
        'ghi': [0, 200, 600, 800, 600, 200, 0],
        'temperature': [15, 18, 25, 30, 28, 22, 17]
    }

def test_with_fixture(sample_weather_data):
    """Test using fixture."""
    result = process_weather(sample_weather_data)
    assert result is not None
```

### Test Organization

```
tests/
├── conftest.py              # Shared fixtures
├── test_geospatial/
│   ├── test_location.py
│   ├── test_boundary.py
│   └── test_terrain.py
├── test_solar/
│   ├── test_resource.py
│   ├── test_production.py
│   └── test_shadow.py
├── test_financial/
│   ├── test_costs.py
│   ├── test_ppa.py
│   └── test_metrics.py
└── integration/
    └── test_end_to_end.py
```

### Running Tests

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_solar/test_production.py

# Run specific test
pytest tests/test_solar/test_production.py::test_calculate_production_basic

# Run with coverage
pytest --cov=src --cov-report=html

# Run with verbose output
pytest -v

# Run only failed tests
pytest --lf

# Run in parallel (faster)
pytest -n auto
```

## Pull Request Process

### Before Submitting

1. **Ensure tests pass**
   ```bash
   pytest
   ```

2. **Check code quality**
   ```bash
   black src tests
   flake8 src tests
   mypy src
   ```

3. **Update documentation**
   - Update docstrings
   - Update README if needed
   - Update CHANGELOG.md

4. **Sync with upstream**
   ```bash
   git fetch upstream
   git rebase upstream/main
   ```

### Pull Request Template

When creating a PR, include:

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix (non-breaking change fixing an issue)
- [ ] New feature (non-breaking change adding functionality)
- [ ] Breaking change (fix or feature causing existing functionality to change)
- [ ] Documentation update

## Testing
- [ ] Tests pass locally
- [ ] New tests added for new features
- [ ] Test coverage maintained or improved

## Checklist
- [ ] Code follows project style guidelines
- [ ] Self-review completed
- [ ] Comments added for complex code
- [ ] Documentation updated
- [ ] No new warnings generated
- [ ] Dependent changes merged and published

## Screenshots (if applicable)
Add screenshots for UI changes

## Additional Context
Add any other context about the PR here
```

### Review Process

1. **Automated Checks**: CI/CD pipeline runs tests and linting
2. **Code Review**: At least one maintainer reviews code
3. **Feedback**: Address review comments
4. **Approval**: Once approved, maintainer will merge

### After Merging

1. **Delete branch** (if no longer needed)
   ```bash
   git branch -d feature/your-feature-name
   git push origin --delete feature/your-feature-name
   ```

2. **Update local main**
   ```bash
   git checkout main
   git pull upstream main
   ```

## Documentation

### Types of Documentation

1. **Code Documentation**
   - Docstrings for all public functions/classes
   - Inline comments for complex logic
   - Type hints

2. **User Documentation**
   - README.md
   - USER_GUIDE.md
   - INSTALLATION.md

3. **API Documentation**
   - API_DOCUMENTATION.md
   - Auto-generated docs (Sphinx)

4. **Architecture Documentation**
   - ARCHITECTURE.md
   - System design diagrams

### Building Documentation

```bash
# Sphinx documentation
cd docs
make html

# MkDocs documentation
mkdocs build
mkdocs serve  # Preview at localhost:8000
```

## Community

### Communication Channels

- **GitHub Issues**: Bug reports, feature requests
- **GitHub Discussions**: Questions, ideas, general discussion
- **Pull Requests**: Code contributions

### Getting Help

- Check existing documentation
- Search closed issues
- Ask in GitHub Discussions
- Tag maintainers in issues (for urgent matters only)

### Reporting Bugs

Use the bug report template and include:

1. **Description**: Clear description of the bug
2. **Steps to Reproduce**: Minimal steps to reproduce
3. **Expected Behavior**: What should happen
4. **Actual Behavior**: What actually happens
5. **Environment**: OS, Python version, dependencies
6. **Logs**: Relevant error messages or logs

### Suggesting Features

Use the feature request template and include:

1. **Problem Statement**: What problem does this solve?
2. **Proposed Solution**: How would you solve it?
3. **Alternatives**: Other approaches considered
4. **Additional Context**: Examples, mockups, etc.

## Recognition

Contributors will be:

- Listed in CONTRIBUTORS.md
- Mentioned in release notes
- Credited in the project README

## Questions?

Don't hesitate to ask questions! The maintainers are here to help.

- Open an issue with the "question" label
- Start a discussion on GitHub Discussions
- Check existing documentation and issues first

---

**Thank you for contributing to Solar PPA Financial Platform!**

Together, we're building better tools for a sustainable energy future. ☀️
