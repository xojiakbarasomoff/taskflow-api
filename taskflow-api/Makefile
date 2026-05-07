.PHONY: help install dev test lint format type-check migrate run docker-up docker-down clean

help: ## Show this help message
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-15s\033[0m %s\n", $$1, $$2}'

install: ## Install runtime dependencies
	pip install -r requirements.txt

dev: ## Install dev dependencies and pre-commit hooks
	pip install -r requirements-dev.txt
	pre-commit install

test: ## Run the test suite with coverage
	pytest --cov=app --cov-report=term-missing

lint: ## Run ruff
	ruff check app tests

format: ## Auto-format code
	ruff format app tests
	ruff check --fix app tests

type-check: ## Run mypy
	mypy app

migrate: ## Apply database migrations
	alembic upgrade head

run: ## Start the development server
	uvicorn app.main:app --reload

docker-up: ## Start the full stack with docker-compose
	docker-compose up --build

docker-down: ## Stop the docker-compose stack
	docker-compose down

clean: ## Remove caches and build artifacts
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	rm -rf .pytest_cache .mypy_cache .ruff_cache .coverage htmlcov coverage.xml
