"""
Pytest configuration and fixtures
"""

import pytest
import sys
from pathlib import Path
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from database.connection import Base, get_db
from backend.main import app
from warehouse.models import Base as WarehouseBase

# Use in-memory SQLite for tests
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    """Override get_db dependency for testing"""
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

# Create tables
Base.metadata.create_all(bind=engine)
WarehouseBase.metadata.create_all(bind=engine)

# Override dependency
app.dependency_overrides[get_db] = override_get_db

@pytest.fixture
def client():
    """Create test client"""
    return TestClient(app)

@pytest.fixture
def db():
    """Create test database session"""
    # Create tables
    Base.metadata.create_all(bind=engine)
    
    db = TestingSessionLocal()
    yield db
    db.close()
    
    # Drop tables after test
    Base.metadata.drop_all(bind=engine)
