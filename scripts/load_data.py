#!/usr/bin/env python
"""
Load sample data from CSV files into the database
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from src.data_processing.preprocessor import DataPreprocessor
from src.database.db_init import StudentDatabase
from src.utils import PathManager
from src.cli.common import print_header, print_step, print_success, print_error
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def load_data():
    """Load data from CSV into database"""
    print_header("DATA LOADING")
    
    try:
        # Define paths
        raw_data_path = Path("data/student_bigdata.csv")
        processed_data_path = PathManager.processed_data() / "student_bigdata_processed.csv"
        db_path = PathManager.database() / "student_performance.db"
        
        # Step 1: Preprocess
        print_step(1, "Preprocessing data...")
        if not raw_data_path.exists():
            print_error(f"Raw data file not found: {raw_data_path}")
            return False
        
        preprocessor = DataPreprocessor(str(raw_data_path))
        preprocessor.load_data()
        preprocessor.handle_missing_values()
        preprocessor.remove_duplicates()
        preprocessor.validate_data_types()
        preprocessor.normalize_scores()
        preprocessor.save_processed_data(str(processed_data_path))
        print_success("Data preprocessing complete")
        
        # Step 2: Initialize database
        print_step(2, "Initializing database...")
        db = StudentDatabase(str(db_path))
        db.connect()
        db.create_schema()
        print_success("Database schema created")
        
        # Step 3: Load into database
        print_step(3, "Loading data into database...")
        db.insert_data_from_csv(str(processed_data_path))
        stats = db.get_statistics()
        print_success("Data loaded successfully")
        
        print("\nData Statistics:")
        print(f"  Students: {stats.get('students', 0)}")
        print(f"  Scores: {stats.get('scores', 0)}")
        print(f"  Attendance Records: {stats.get('attendance', 0)}")
        
        db.close()
        return True
        
    except Exception as e:
        print_error(f"Data loading failed: {str(e)}")
        logger.error(f"Error: {str(e)}", exc_info=True)
        return False

def main():
    """Main CLI"""
    print_header("STUDENT PERFORMANCE DATA LOADER")
    success = load_data()
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
