# 📁 Project Structure Guide

## Overview

This document describes the organized folder structure of the Student Performance Dashboard project.

## Directory Layout

```
Project/
│
├── 📁 src/                          # Source code (main application)
│   ├── 📁 backend/
│   │   ├── main.py                  # FastAPI application entry point
│   │   ├── app.py                   # Legacy Flask app (reference)
│   │   └── config.py                # Configuration management
│   │
│   ├── 📁 routers/                  # API route handlers
│   │   ├── auth.py                  # Authentication endpoints
│   │   ├── students.py              # Student management
│   │   ├── analytics.py             # Analytics endpoints
│   │   ├── dashboard.py             # Dashboard endpoints
│   │   └── performance.py           # Performance analysis
│   │
│   ├── 📁 schemas/                  # Pydantic validation models
│   │   └── responses.py             # Request/response schemas
│   │
│   ├── 📁 database/
│   │   ├── connection.py            # SQLAlchemy connection setup
│   │   ├── models.py                # ORM models
│   │   ├── db_init.py               # Database initialization
│   │   └── sql_queries.py           # Direct SQL queries
│   │
│   ├── 📁 data_processing/
│   │   └── preprocessor.py          # Data ETL pipeline
│   │
│   ├── 📁 analytics/
│   │   └── advanced_analytics.py    # ML & statistical analysis
│   │
│   ├── 📁 utils/                    # Utility functions
│   │   ├── __init__.py
│   │   └── paths.py                 # Path management helpers
│   │
│   ├── 📁 cli/                      # CLI utilities
│   │   ├── __init__.py
│   │   └── common.py                # CLI helpers (formatting, etc.)
│   │
│   └── 📁 frontend/
│       ├── index.html               # Dashboard UI
│       └── dashboard.js             # Frontend logic
│
├── 📁 data/                         # Data files
│   ├── 📁 raw/                      # Original data
│   │   └── student_bigdata.csv      # Original dataset (10,500 records)
│   ├── 📁 processed/                # Processed data
│   │   └── student_bigdata_processed.csv
│   └── 📁 backups/                  # Data backups
│
├── 📁 database/                     # Database files
│   ├── student_performance.db       # SQLite database
│   └── 📁 migrations/               # Database migration scripts
│
├── 📁 docs/                         # Documentation
│   ├── 📁 guides/                   # User & developer guides
│   │   ├── INSTALLATION_GUIDE.md
│   │   ├── MIGRATION_GUIDE.py
│   │   └── PROJECT_STRUCTURE.md
│   ├── 📁 api/                      # API documentation
│   │   └── openapi.json             # Generated OpenAPI spec
│   └── 📁 pdfs/                     # Project requirement PDFs
│       ├── Chapter_2_Student_Performance_Dashboard.pdf
│       ├── Project_Planning_Management.pdf
│       ├── Requirements_Gathering.pdf
│       └── System_Analysis_Design.pdf
│
├── 📁 tests/                        # Test suite
│   ├── conftest.py                  # Pytest configuration
│   ├── test_api.py                  # API tests
│   ├── test_models.py               # Model tests
│   └── test_analytics.py            # Analytics tests
│
├── 📁 scripts/                      # Utility scripts
│   ├── db_init.py                   # Database management
│   ├── load_data.py                 # Data loading
│   └── migrate_data.py              # Data migration tools
│
├── 📁 config/                       # Configuration files
│   └── settings.yaml                # Main settings (optional)
│
├── 📁 deployment/                   # Deployment configurations
│   ├── Dockerfile                   # Docker image definition
│   ├── docker-compose.yml           # Multi-service setup
│   ├── nginx.conf                   # Nginx reverse proxy config
│   └── k8s/                         # Kubernetes manifests (optional)
│
├── 📁 logs/                         # Application logs
│   └── app_*.log                    # Timestamped log files
│
├── 📁 visualizations/               # Generated charts
│   └── 📁 charts/
│       ├── score_trends.png
│       ├── attendance_distribution.png
│       └── ... (other charts)
│
├── 📁 reports/                      # Generated reports
│   └── performance_report_*.pdf
│
├── 📁 .github/                      # GitHub specific
│   ├── 📁 workflows/
│   │   └── ci-cd.yml                # GitHub Actions pipeline
│   └── 📁 issue_templates/
│
├── Root configuration files
│   ├── .env.example                 # Environment variables template
│   ├── .gitignore                   # Git ignore rules
│   ├── Dockerfile                   # Docker config (symlink to deployment)
│   ├── docker-compose.yml           # Docker Compose (symlink)
│   ├── requirements.txt             # Python dependencies
│   ├── Makefile                     # Development tasks
│   ├── pytest.ini                   # Pytest configuration
│   ├── README.md                    # Main documentation
│   └── main.py                      # Legacy entry point (deprecated)
```

## Logical Organization

### By Function

#### Application Core
- `src/backend/` - FastAPI server
- `src/routers/` - API endpoints
- `src/frontend/` - User interface

#### Data Pipeline
- `src/data_processing/` - ETL and preprocessing
- `data/` - Data storage (raw, processed, backups)
- `database/` - Database schema and queries

#### Analytics & Insights
- `src/analytics/` - Machine learning & analysis
- `src/database/` - Query execution

#### Infrastructure
- `deployment/` - Docker & deployment configs
- `tests/` - Automated testing
- `scripts/` - Utility scripts

#### Documentation & Configuration
- `docs/` - Guides, API docs, requirements
- `config/` - Configuration files
- `.github/` - GitHub workflows

## File Organization Best Practices

### Source Code (`src/`)
- Keep related functionality together
- Use modules for different concerns
- Each router handles specific domain
- Models in their own module

### Data (`data/`)
- **raw/**: Never modify original data
- **processed/**: Clean data ready for analysis
- **backups/**: Timestamped backups before migrations

### Database (`database/`)
- **Root**: SQLite file (development)
- **migrations/**: Version-controlled schema changes

### Documentation (`docs/`)
- **guides/**: How-to guides and tutorials
- **api/**: API documentation and specs
- **pdfs/**: Original requirements and design docs

### Tests (`tests/`)
- Mirror src structure
- One test file per module
- Fixtures in conftest.py

### Scripts (`scripts/`)
- Executable utilities
- Database management
- Data import/export
- Maintenance tasks

## Naming Conventions

### Directories
- Lowercase with underscores: `data_processing`, `sql_queries`
- Plural for collections: `routers`, `tests`, `scripts`
- Descriptive names: `visualizations/charts` not just `charts`

### Python Files
- Lowercase with underscores: `db_init.py`
- Module files singular: `database.py`
- Package files as `__init__.py`

### Variables & Functions
- snake_case for functions: `get_top_performers()`
- snake_case for variables: `student_list`
- UPPER_CASE for constants: `API_VERSION = "2.0"`

## Environment Setup

### Development
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Copy environment template
cp .env.example .env

# Initialize database
python scripts/db_init.py init

# Load data
python scripts/load_data.py

# Run development server
make dev
```

### Docker
```bash
# Build and run
docker-compose up -d

# View logs
docker-compose logs -f backend
```

## Adding New Features

### New API Endpoint
1. Create method in `src/routers/<domain>.py`
2. Define Pydantic schema in `src/schemas/responses.py`
3. Add tests in `tests/test_<domain>.py`
4. Document in API docs

### New Database Model
1. Add model to `src/database/models.py`
2. Create migration in `database/migrations/`
3. Add ORM queries to appropriate service
4. Write tests for database operations

### New Utility Function
1. Place in `src/utils/` module
2. Add to `__init__.py` for public API
3. Document with docstrings
4. Add unit tests

### New Script
1. Create in `scripts/` directory
2. Make executable: `chmod +x scripts/script_name.py`
3. Add shebang: `#!/usr/bin/env python`
4. Update documentation

## Cleanup & Maintenance

### Regular Tasks
```bash
# Clean cache and build files
make clean

# Run tests and coverage
make test-cov

# Format and lint code
make format && make lint
```

### Backup Data
```bash
# Database backup
python scripts/db_init.py backup

# Data export
python scripts/export_data.py
```

## Common Operations

### Find Files
```bash
# Find by name
find . -name "*.py" -path "*/routers/*"

# Find by content
grep -r "function_name" src/
```

### View Structure
```bash
# Show tree (Mac/Linux)
tree -L 3 src/

# Show tree (Windows PowerShell)
Get-ChildItem -Recurse | Format-Table
```

### Database Queries
```bash
# Access SQLite directly
sqlite3 database/student_performance.db

# PostgreSQL
psql -U postgres -d student_db
```

## Troubleshooting

### Import Errors
- Ensure `__init__.py` exists in package directories
- Add project root to PYTHONPATH: `export PYTHONPATH="${PYTHONPATH}:$(pwd)"`

### Path Issues
- Use `PathManager` class from `src/utils`
- Never hardcode absolute paths

### Missing Files
- Check `data/raw/` for source CSV
- Verify `database/` directory exists
- Ensure `.env` file is present

---

**Last Updated**: 2026-06-18  
**Version**: 2.0
