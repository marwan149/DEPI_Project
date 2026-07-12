#!/usr/bin/env python
"""
Database initialization and management script
"""

import sys
from pathlib import Path

# Add project root and src to path
project_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / "src"))

from database.connection import engine
from database.models import Base
from cli.common import print_header, print_step, print_success, print_error
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def init_database():
    """Initialize database schema"""
    print_header("DATABASE INITIALIZATION")
    
    try:
        print_step(1, "Creating database tables...")
        Base.metadata.create_all(bind=engine)
        print_success("Database schema created successfully")
        
        print_step(2, "Verifying tables...")
        from sqlalchemy import inspect
        inspector = inspect(engine)
        tables = inspector.get_table_names()
        
        print(f"\nCreated tables ({len(tables)}):")
        for table in tables:
            print(f"  ✓ {table}")
        
        print_success("Database initialization complete!")
        return True
        
    except Exception as e:
        print_error(f"Database initialization failed: {str(e)}")
        logger.error(f"Error: {str(e)}", exc_info=True)
        return False

def drop_database():
    """Drop all tables (CAUTION!)"""
    print_header("DATABASE RESET")
    print("⚠️  WARNING: This will DELETE ALL data!")
    
    from src.cli.common import confirm
    if not confirm("Are you sure?", default=False):
        print("❌ Operation cancelled")
        return False
    
    try:
        print_step(1, "Dropping all tables...")
        Base.metadata.drop_all(bind=engine)
        print_success("All tables dropped")
        return True
    except Exception as e:
        print_error(f"Failed to drop tables: {str(e)}")
        return False

def main():
    """Main CLI"""
    if len(sys.argv) < 2:
        print_header("DATABASE MANAGEMENT")
        print("Usage: python scripts/db_init.py <command>")
        print("\nAvailable commands:")
        print("  init    - Initialize database schema")
        print("  drop    - Drop all tables (caution!)")
        print("  reset   - Drop and recreate (caution!)")
        return
    
    command = sys.argv[1].lower()
    
    if command == "init":
        init_database()
    elif command == "drop":
        drop_database()
    elif command == "reset":
        if drop_database():
            init_database()
    else:
        print_error(f"Unknown command: {command}")

if __name__ == "__main__":
    main()
