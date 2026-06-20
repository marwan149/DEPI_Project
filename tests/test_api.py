"""
Unit tests for the FastAPI application
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Note: Import paths assume tests are run from project root
# Adjust paths based on your project structure

# Mock client setup
client = TestClient(None)  # Will be initialized in conftest

def test_health_check():
    """Test health check endpoint"""
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "version" in data

def test_login():
    """Test user login"""
    response = client.post("/api/v1/auth/login", json={
        "username": "testuser",
        "password": "testpass"
    })
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"

def test_get_statistics_requires_auth():
    """Test that statistics endpoint requires authentication"""
    response = client.get("/api/v1/dashboard/statistics")
    assert response.status_code == 401

def test_get_statistics_with_auth():
    """Test statistics endpoint with authentication"""
    # First, login
    login_response = client.post("/api/v1/auth/login", json={
        "username": "testuser",
        "password": "testpass"
    })
    token = login_response.json()["access_token"]
    
    # Then, request statistics
    headers = {"Authorization": f"Bearer {token}"}
    response = client.get("/api/v1/dashboard/statistics", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert "total_students" in data
    assert "average_score" in data

def test_list_students():
    """Test list students endpoint"""
    login_response = client.post("/api/v1/auth/login", json={
        "username": "testuser",
        "password": "testpass"
    })
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    
    response = client.get("/api/v1/students/?skip=0&limit=10", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert "total" in data
    assert "items" in data
    assert "skip" in data
    assert "limit" in data

def test_get_top_performers():
    """Test top performers endpoint"""
    login_response = client.post("/api/v1/auth/login", json={
        "username": "testuser",
        "password": "testpass"
    })
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    
    response = client.get("/api/v1/analytics/top-performers", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)

def test_get_performance_distribution():
    """Test performance distribution endpoint"""
    login_response = client.post("/api/v1/auth/login", json={
        "username": "testuser",
        "password": "testpass"
    })
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    
    response = client.get("/api/v1/analytics/performance-distribution", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert "excellent_80_100" in data
    assert "good_60_79" in data
    assert "average_40_59" in data
    assert "poor_below_40" in data

@pytest.fixture(scope="session")
def test_db():
    """Create test database"""
    engine = create_engine("sqlite:///:memory:")
    # Create all tables
    from database.models import Base
    Base.metadata.create_all(bind=engine)
    
    SessionLocal = sessionmaker(bind=engine)
    return SessionLocal()

@pytest.fixture(autouse=True)
def reset_db(test_db):
    """Reset database before each test"""
    from database.models import Base
    # Clear all tables
    for table in reversed(Base.metadata.sorted_tables):
        test_db.execute(table.delete())
    test_db.commit()
