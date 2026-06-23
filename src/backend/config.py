"""
Configuration settings for the FastAPI application
"""

from pydantic_settings import BaseSettings
from typing import Optional
import os
from pathlib import Path

# Project root directory (resolves to project root from any location)
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent

class Settings(BaseSettings):
    """Application configuration"""
    
    # Database
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL", 
        "sqlite:///./database/student_performance.db"
    )
    DATABASE_ECHO: bool = os.getenv("DATABASE_ECHO", "False") == "True"
    
    # PostgreSQL Alternative
    POSTGRES_HOST: str = os.getenv("POSTGRES_HOST", "localhost")
    POSTGRES_PORT: int = int(os.getenv("POSTGRES_PORT", "5432"))
    POSTGRES_USER: str = os.getenv("POSTGRES_USER", "postgres")
    POSTGRES_PASSWORD: str = os.getenv("POSTGRES_PASSWORD", "password")
    POSTGRES_DB: str = os.getenv("POSTGRES_DB", "student_db")
    
    # Security
    SECRET_KEY: str = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # API
    API_TITLE: str = "Student Performance Dashboard API"
    API_VERSION: str = "2.0.0"
    API_DESCRIPTION: str = "Modern FastAPI backend for comprehensive student performance analytics"
    
    # Redis
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    ENABLE_REDIS: bool = os.getenv("ENABLE_REDIS", "False") == "True"
    
    # CORS
    ALLOWED_ORIGINS: list = [
        "http://localhost:3000",
        "http://localhost:8080",
        "http://localhost:8000",
        "http://127.0.0.1:3000",
    ]
    
    # Logging
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    
    # File Paths - Portable paths based on project root
    DATA_DIR: Path = PROJECT_ROOT / "data"
    DATABASE_DIR: Path = PROJECT_ROOT / "database"
    REPORTS_DIR: Path = PROJECT_ROOT / "reports"
    VISUALIZATIONS_DIR: Path = PROJECT_ROOT / "src" / "visualizations" / "charts"
    
    # Database file path
    DATABASE_FILE: Path = DATABASE_DIR / "student_performance.db"
    RAW_DATA_FILE: Path = DATA_DIR / "raw" / "student_bigdata.csv"
    PROCESSED_DATA_FILE: Path = DATA_DIR / "processed" / "student_bigdata_processed.csv"
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()
