"""
FastAPI Main Application
Modern backend for Student Performance Dashboard
"""

import sys
from pathlib import Path
import logging
from typing import List

from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager

# Ensure project root and src paths are available for package imports
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT / 'src'))

from config import settings
from database.models import Base
from database.connection import engine
from routers import students, analytics, auth, dashboard, performance
from schemas.responses import HealthResponse
from warehouse.models import Base as WarehouseBase
from warehouse.router import router as warehouse_router

# Configure logging
logging.basicConfig(level=settings.LOG_LEVEL)
logger = logging.getLogger(__name__)

# Lifespan context manager for startup/shutdown events
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Handle startup and shutdown events"""
    # Startup
    logger.info("🚀 Starting Student Performance Dashboard API v2.0")
    
    # Create necessary directories
    for dir_path in [settings.DATA_DIR, settings.DATABASE_DIR, settings.REPORTS_DIR, settings.VISUALIZATIONS_DIR]:
        dir_path.mkdir(parents=True, exist_ok=True)
        logger.info(f"✓ Directory ensured: {dir_path}")
    
    # Create database tables
    Base.metadata.create_all(bind=engine)
    WarehouseBase.metadata.create_all(bind=engine)
    logger.info("✓ Database tables initialized")
    
    yield
    
    # Shutdown
    logger.info("🛑 Shutting down application")

# Create FastAPI app instance
app = FastAPI(
    title=settings.API_TITLE,
    version=settings.API_VERSION,
    description=settings.API_DESCRIPTION,
    lifespan=lifespan
)

# Serve frontend static files
FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"
app.mount("/frontend", StaticFiles(directory=FRONTEND_DIR), name="frontend")

# Add middleware for security
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1", "*"])

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/api/v1/auth", tags=["Authentication"])
app.include_router(students.router, prefix="/api/v1/students", tags=["Students"])
app.include_router(dashboard.router, prefix="/api/v1/dashboard", tags=["Dashboard"])
app.include_router(analytics.router, prefix="/api/v1/analytics", tags=["Analytics"])
app.include_router(performance.router, prefix="/api/v1/performance", tags=["Performance"])
app.include_router(warehouse_router, prefix="/api/v1/warehouse", tags=["Warehouse"])

# Health check endpoint
@app.get("/api/v1/health", response_model=HealthResponse, tags=["Health"])
async def health_check() -> HealthResponse:
    """
    Health check endpoint to verify API is running
    """
    return HealthResponse(
        status="healthy",
        message="Student Performance Dashboard API is running",
        version=settings.API_VERSION
    )

# Root endpoint
@app.get("/", tags=["Root"])
async def root():
    """Root endpoint - redirect to frontend dashboard"""
    return RedirectResponse(url="/frontend/index.html")

# Custom exception handlers
@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    logger.error(f"Unhandled exception: {str(exc)}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Internal server error"}
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
