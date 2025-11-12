.PHONY: help install dev-install test test-unit test-integration test-e2e coverage clean format lint type-check run-api run-frontend run-all docker-build docker-up docker-down docs

help:
	@echo "Solar PPA Financial Platform - Development Commands"
	@echo ""
	@echo "Setup:"
	@echo "  make install          Install production dependencies"
	@echo "  make dev-install      Install development dependencies"
	@echo ""
	@echo "Testing:"
	@echo "  make test             Run all tests"
	@echo "  make test-unit        Run unit tests only"
	@echo "  make test-integration Run integration tests only"
	@echo "  make test-e2e         Run end-to-end tests"
	@echo "  make coverage         Generate coverage report"
	@echo ""
	@echo "Code Quality:"
	@echo "  make format           Format code with black and isort"
	@echo "  make lint             Run flake8 linter"
	@echo "  make type-check       Run mypy type checker"
	@echo ""
	@echo "Running:"
	@echo "  make run-api          Run API server"
	@echo "  make run-frontend     Run Streamlit frontend"
	@echo "  make run-all          Run both API and frontend"
	@echo ""
	@echo "Docker:"
	@echo "  make docker-build     Build Docker images"
	@echo "  make docker-up        Start all services"
	@echo "  make docker-down      Stop all services"
	@echo ""
	@echo "Utilities:"
	@echo "  make clean            Clean generated files"
	@echo "  make docs             Generate documentation"

install:
	pip install -r requirements.txt
	pip install -e .

dev-install:
	pip install -r requirements.txt
	pip install -e ".[dev]"

test:
	pytest tests/

test-unit:
	pytest tests/unit/ -m unit

test-integration:
	pytest tests/integration/ -m integration

test-e2e:
	pytest tests/e2e/ -m e2e

coverage:
	pytest --cov-report=html --cov-report=term
	@echo "Coverage report generated in htmlcov/index.html"

format:
	black backend/ frontend/ tests/
	isort backend/ frontend/ tests/

lint:
	flake8 backend/ frontend/ tests/ --max-line-length=120 --extend-ignore=E203,W503

type-check:
	mypy backend/ --ignore-missing-imports

run-api:
	uvicorn backend.api.main:app --reload --host 0.0.0.0 --port 8000

run-frontend:
	streamlit run frontend/streamlit/app.py --server.port 8501

run-all:
	@echo "Starting API and Frontend..."
	@make -j2 run-api run-frontend

docker-build:
	docker-compose build

docker-up:
	docker-compose up -d

docker-down:
	docker-compose down

docker-logs:
	docker-compose logs -f

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type f -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	rm -rf .pytest_cache .coverage htmlcov/ .mypy_cache dist/ build/

docs:
	@echo "Generating documentation..."
	@echo "Documentation will be in docs/ directory"
