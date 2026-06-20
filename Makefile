.PHONY: help install dev test lint format clean docker-up docker-down docs

help:
	@echo "📊 Student Performance Dashboard - Development Commands"
	@echo ""
	@echo "Setup & Installation:"
	@echo "  make install          - Install dependencies"
	@echo "  make dev-install      - Install with development dependencies"
	@echo ""
	@echo "Development:"
	@echo "  make dev              - Run development server"
	@echo "  make run              - Run production server"
	@echo ""
	@echo "Testing & Quality:"
	@echo "  make test             - Run tests"
	@echo "  make test-cov         - Run tests with coverage"
	@echo "  make lint             - Run linting checks"
	@echo "  make format           - Format code (Black, isort)"
	@echo "  make type-check       - Run MyPy type checking"
	@echo ""
	@echo "Database:"
	@echo "  make db-init          - Initialize database"
	@echo "  make db-migrate       - Run database migrations"
	@echo ""
	@echo "Docker:"
	@echo "  make docker-up        - Start Docker services"
	@echo "  make docker-down      - Stop Docker services"
	@echo "  make docker-logs      - View Docker logs"
	@echo "  make docker-build     - Build Docker image"
	@echo ""
	@echo "Utilities:"
	@echo "  make clean            - Clean cache and build files"
	@echo "  make docs             - Generate documentation"
	@echo "  make env              - Create .env file from template"

install:
	pip install -r requirements.txt

dev-install:
	pip install -r requirements.txt
	pip install pytest pytest-cov black flake8 mypy isort

dev:
	uvicorn src.backend.main:app --reload --port 8000

run:
	uvicorn src.backend.main:app --host 0.0.0.0 --port 8000

test:
	pytest tests/ -v

test-cov:
	pytest tests/ -v --cov=src/ --cov-report=html --cov-report=term-missing

lint:
	flake8 src/ tests/ --max-line-length=127
	black --check src/ tests/
	isort --check-only src/ tests/
	mypy src/ --ignore-missing-imports

format:
	black src/ tests/
	isort src/ tests/
	autopep8 --in-place --aggressive --aggressive -r src/ tests/

type-check:
	mypy src/ --ignore-missing-imports

db-init:
	python -c "from src.database.connection import engine; from src.database.models import Base; Base.metadata.create_all(bind=engine)"

db-migrate:
	alembic upgrade head

clean:
	find . -type d -name __pycache__ -exec rm -r {} + 2>/dev/null || true
	find . -type f -name '*.pyc' -delete
	find . -type d -name .pytest_cache -exec rm -r {} + 2>/dev/null || true
	find . -type d -name .mypy_cache -exec rm -r {} + 2>/dev/null || true
	find . -type d -name .coverage -exec rm -r {} + 2>/dev/null || true
	find . -type d -name htmlcov -exec rm -r {} + 2>/dev/null || true

docker-build:
	docker build -t student-dashboard:latest .

docker-up:
	docker-compose up -d

docker-down:
	docker-compose down

docker-logs:
	docker-compose logs -f backend

docker-clean:
	docker-compose down -v
	docker system prune -f

docs:
	@echo "Documentation available at:"
	@echo "  - Swagger UI: http://localhost:8000/docs"
	@echo "  - ReDoc: http://localhost:8000/redoc"
	@echo "  - OpenAPI JSON: http://localhost:8000/openapi.json"

env:
	cp .env.example .env
	@echo "✓ Created .env file. Edit it with your configuration."

setup: install db-init
	@echo "✓ Setup complete!"
	@echo "Run 'make dev' to start development server"

all: clean install lint test
	@echo "✓ All checks passed!"
