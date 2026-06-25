#!/usr/bin/env python
"""
Load sample data from CSV files into the database using progressive chunked processing.
Ensures a strict Read -> Clean -> Save -> Insert -> Flush cycle.
"""

import sys
import os
import logging
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

# Fix for backend config imports if needed
sys.path.insert(0, str(Path(__file__).parent.parent / "src" / "backend"))

from data_processing.preprocessor import DataPreprocessor
from database.db_init import StudentDatabase
from utils.paths import PathManager
from cli.common import print_header, print_step, print_success, print_error

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def load_data():
    """Load data from CSV into database using progressive chunked processing"""
    print_header("PROGRESSIVE ETL PIPELINE")
    
    try:
        # Define paths
        raw_data_path = Path("data/student_bigdata.csv")
        processed_data_path = PathManager.processed_data() / "student_bigdata_processed.csv"
        
        # Step 1: Initialize components
        print_step(1, "Initializing preprocessor and database...")
        if not raw_data_path.exists():
            print_error(f"Raw data file not found: {raw_data_path}")
            return False
        
        preprocessor = DataPreprocessor(str(raw_data_path))
        db = StudentDatabase()
        db.connect()
        db.create_schema()
        db.insert_subjects()
        
        # Step 2: Progressive ETL
        # ---------------------------------------------------------------------
        # This loop implements Task 2 requirements:
        # 1. READ: pd.read_csv(chunksize=5000) reads data in segments.
        # 2. CLEAN: preprocessor.preprocess_chunked() handles cleaning & global duplicates.
        # 3. SAVE: Each chunk is appended to the processed CSV immediately.
        # 4. INSERT: db.insert_data_batch() uses SQLAlchemy bulk_insert_mappings.
        # 5. FLUSH: db.insert_data_batch() commits the session for every chunk.
        # ---------------------------------------------------------------------
        print_step(2, "Streaming chunks through pipeline...")
        first_chunk = True
        total_rows = 0
        
        for chunk in preprocessor.preprocess_chunked(chunksize=5000):
            # Save chunk to disk immediately
            chunk.to_csv(str(processed_data_path), mode='a' if not first_chunk else 'w', 
                        index=False, header=first_chunk)
            
            # Load chunk to database immediately (includes bulk insert + commit)
            db.insert_data_batch(chunk)
            
            total_rows += len(chunk)
            if total_rows % 10000 == 0:
                logger.info(f"Progress: {total_rows} rows processed and committed.")
            first_chunk = False
            
        print_success(f"Successfully processed and loaded {total_rows} rows")
        
        # Step 3: Statistics
        print_step(3, "Finalizing...")
        stats = db.get_statistics()
        print_success("Data loaded successfully")
        
        print("\nDatabase Statistics:")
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
    success = load_data()
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
