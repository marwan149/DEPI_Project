"""
Utility functions and helpers for the Student Performance Dashboard
"""

import os
import logging
from pathlib import Path
from datetime import datetime

logger = logging.getLogger(__name__)

def setup_logging(log_dir: str = "logs", level: str = "INFO") -> logging.Logger:
    """
    Setup logging configuration
    
    Args:
        log_dir: Directory to store logs
        level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
    
    Returns:
        Configured logger instance
    """
    Path(log_dir).mkdir(parents=True, exist_ok=True)
    
    log_file = Path(log_dir) / f"app_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    
    logging.basicConfig(
        level=getattr(logging, level),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler()
        ]
    )
    
    return logging.getLogger(__name__)

def get_project_root() -> Path:
    """Get project root directory"""
    return Path(__file__).resolve().parent.parent.parent

def get_data_dir(subdir: str = None) -> Path:
    """Get data directory path"""
    data_dir = get_project_root() / "data"
    if subdir:
        data_dir = data_dir / subdir
    return data_dir

def get_database_dir() -> Path:
    """Get database directory path"""
    return get_project_root() / "database"

def get_config_dir() -> Path:
    """Get config directory path"""
    return get_project_root() / "config"

def ensure_dir(path: Path) -> Path:
    """Ensure directory exists"""
    path.mkdir(parents=True, exist_ok=True)
    return path

class PathManager:
    """Centralized path management"""
    
    @staticmethod
    def raw_data() -> Path:
        """Raw data directory"""
        return ensure_dir(get_data_dir("raw"))
    
    @staticmethod
    def processed_data() -> Path:
        """Processed data directory"""
        return ensure_dir(get_data_dir("processed"))
    
    @staticmethod
    def backups() -> Path:
        """Backups directory"""
        return ensure_dir(get_data_dir("backups"))
    
    @staticmethod
    def logs() -> Path:
        """Logs directory"""
        return ensure_dir(get_project_root() / "logs")
    
    @staticmethod
    def visualizations() -> Path:
        """Visualizations directory"""
        return ensure_dir(get_project_root() / "visualizations" / "charts")
    
    @staticmethod
    def reports() -> Path:
        """Reports directory"""
        return ensure_dir(get_project_root() / "reports")
    
    @staticmethod
    def database() -> Path:
        """Database directory"""
        return ensure_dir(get_database_dir())
    
    @staticmethod
    def migrations() -> Path:
        """Database migrations directory"""
        return ensure_dir(get_database_dir() / "migrations")
    
    @staticmethod
    def docs() -> Path:
        """Documentation directory"""
        return ensure_dir(get_project_root() / "docs")

# Ensure all directories exist on module load
for dir_path in [
    PathManager.raw_data(),
    PathManager.processed_data(),
    PathManager.backups(),
    PathManager.logs(),
    PathManager.visualizations(),
    PathManager.reports(),
    PathManager.database(),
    PathManager.migrations(),
]:
    pass
