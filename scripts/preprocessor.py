"""
Data Preprocessing Module
Handles data cleaning, validation, and transformation for Student Performance Data.
Implements memory-efficient chunked processing for large datasets.
"""

import pandas as pd
import numpy as np
from datetime import datetime
import logging
import hashlib

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class DataPreprocessor:
    """Preprocesses and cleans student performance data"""
    
    def __init__(self, csv_path):
        """Initialize preprocessor with CSV file path"""
        self.csv_path = csv_path
        self.df = None
        self.original_shape = None
        
    def load_data(self, chunksize=None):
        """
        Load CSV data, optionally in chunks.
        
        Chunked processing (using chunksize) is essential for memory efficiency:
        - It avoids loading the entire 50MB+ file into RAM at once.
        - Instead, it reads a small fixed-size window (e.g., 5000 rows),
          keeping the memory footprint constant regardless of total file size.
        """
        logger.info(f"Loading data from {self.csv_path} (chunksize={chunksize})")
        if chunksize:
            # Returns an iterator for chunked reading
            return pd.read_csv(self.csv_path, chunksize=chunksize)
        else:
            # Whole-file mode for backward compatibility
            self.df = pd.read_csv(self.csv_path)
            self.original_shape = self.df.shape
            logger.info(f"Data loaded: {self.original_shape[0]} rows, {self.original_shape[1]} columns")
            return self.df
    
    def _clean_chunk(self, chunk):
        """
        Private helper to clean a single chunk of data.
        Performs all preprocessing logic independently on each chunk.
        """
        # Create a copy to avoid SettingWithCopyWarning
        chunk = chunk.copy()
        
        # 1. Handle missing values
        score_columns = ['Math_score', 'Physics_score', 'Chemistry_score', 
                        'Biology_score', 'English_score', 'CS_score']
        for col in score_columns:
            if col in chunk.columns:
                chunk[col] = chunk[col].fillna(chunk[col].median())
        
        if 'attendance' in chunk.columns:
            chunk['attendance'] = chunk['attendance'].fillna(chunk['attendance'].mean())
        
        if 'study_hours_per_week' in chunk.columns:
            chunk['study_hours_per_week'] = chunk['study_hours_per_week'].fillna(chunk['study_hours_per_week'].median())
        
        if 'class_participation' in chunk.columns:
            chunk['class_participation'] = chunk['class_participation'].fillna(chunk['class_participation'].mean())
        
        if 'assignment_completion_rate' in chunk.columns:
            chunk['assignment_completion_rate'] = chunk['assignment_completion_rate'].fillna(chunk['assignment_completion_rate'].mean())
        
        if 'library_visits_per_month' in chunk.columns:
            chunk['library_visits_per_month'] = chunk['library_visits_per_month'].fillna(chunk['library_visits_per_month'].median())
        
        if 'extracurricular_activities' in chunk.columns:
            chunk['extracurricular_activities'] = chunk['extracurricular_activities'].fillna(chunk['extracurricular_activities'].median())
        
        if 'age' in chunk.columns:
            mode_val = chunk['age'].mode()
            chunk['age'] = chunk['age'].fillna(mode_val[0] if not mode_val.empty else 15)
        if 'grade_level' in chunk.columns:
            mode_val = chunk['grade_level'].mode()
            chunk['grade_level'] = chunk['grade_level'].fillna(mode_val[0] if not mode_val.empty else 10)
        
        if 'socioeconomic_status' in chunk.columns:
            mode_val = chunk['socioeconomic_status'].mode()
            chunk['socioeconomic_status'] = chunk['socioeconomic_status'].fillna(mode_val[0] if not mode_val.empty else 'Middle')
        
        if 'date' in chunk.columns:
            chunk['date'] = chunk['date'].fillna(str(datetime.now().date()))
            
        # 2. Remove exact duplicates within the chunk
        chunk = chunk.drop_duplicates()
        
        # 3. Validate data types
        numeric_cols = ['age', 'grade_level', 'Math_score', 'Physics_score', 
                       'Chemistry_score', 'Biology_score', 'English_score', 
                       'CS_score', 'attendance', 'study_hours_per_week', 
                       'class_participation', 'assignment_completion_rate',
                       'library_visits_per_month', 'extracurricular_activities',
                       'average_score', 'GPA']
        
        for col in numeric_cols:
            if col in chunk.columns:
                chunk[col] = pd.to_numeric(chunk[col], errors='coerce')
                chunk[col] = chunk[col].fillna(0)
        
        if 'date' in chunk.columns:
            chunk['date'] = pd.to_datetime(chunk['date'], errors='coerce')
            chunk['date'] = chunk['date'].fillna(pd.Timestamp(datetime.now().date()))
            
        # 4. Normalize scores to 0-100 scale
        for col in score_columns:
            if col in chunk.columns:
                # Using fixed range for global consistency across chunks
                min_val, max_val = 0, 100
                chunk[col] = ((chunk[col] - min_val) / (max_val - min_val)) * 100
                chunk[col] = chunk[col].clip(0, 100)
                    
        # 5. Categorize performance
        if 'average_score' in chunk.columns:
            def categorize(score):
                if score >= 70: return 'High'
                elif score >= 50: return 'Medium'
                else: return 'Low'
            chunk['performance_category'] = chunk['average_score'].apply(categorize)
        
        if 'GPA' in chunk.columns:
            def categorize_gpa(gpa):
                if gpa >= 3.0: return 'Excellent'
                elif gpa >= 2.5: return 'Good'
                elif gpa >= 2.0: return 'Average'
                else: return 'Below Average'
            chunk['gpa_category'] = chunk['GPA'].apply(categorize_gpa)
            
        # 6. Quality checks
        if 'attendance' in chunk.columns:
            chunk['attendance'] = chunk['attendance'].clip(0, 100)
        if 'age' in chunk.columns:
            chunk['age'] = chunk['age'].clip(14, 18)
        if 'grade_level' in chunk.columns:
            chunk['grade_level'] = chunk['grade_level'].clip(9, 12)
        if 'GPA' in chunk.columns:
            chunk['GPA'] = chunk['GPA'].clip(0, 4.0)
            
        return chunk

    def preprocess(self):
        """Run complete preprocessing pipeline (Legacy whole-file mode)"""
        logger.info("="*50)
        logger.info("Starting data preprocessing pipeline (Whole-file mode)")
        logger.info("="*50)
        
        self.load_data()
        self.df = self._clean_chunk(self.df)
        
        logger.info("="*50)
        logger.info(f"Preprocessing complete!")
        logger.info(f"Final shape: {self.df.shape}")
        logger.info("="*50)
        
        return self.df

    def preprocess_chunked(self, chunksize=5000):
        """
        Generator that yields preprocessed chunks.
        
        Global Duplicate Handling:
        - We maintain a memory-efficient set of row hashes to track unique records across all chunks.
        - If a record (entire row) has been seen in a previous chunk, it is discarded.
        - This preserves global data integrity without loading the entire dataset into memory.
        """
        logger.info("="*50)
        logger.info(f"Starting chunked preprocessing (chunksize={chunksize})")
        logger.info("="*50)
        
        # Memory-efficient set for global duplicate tracking
        seen_hashes = set()
        
        for chunk in self.load_data(chunksize=chunksize):
            # 1. Independent per-chunk cleaning
            processed_chunk = self._clean_chunk(chunk)
            
            # 2. Global duplicate removal using row hashes
            # We convert rows to tuples to hash them
            row_tuples = [tuple(x) for x in processed_chunk.values]
            
            unique_indices = []
            for i, row_tuple in enumerate(row_tuples):
                row_hash = hash(row_tuple)
                if row_hash not in seen_hashes:
                    seen_hashes.add(row_hash)
                    unique_indices.append(i)
            
            # Yield only globally unique records from this chunk
            if unique_indices:
                yield processed_chunk.iloc[unique_indices]
            
        logger.info("="*50)
        logger.info("Chunked preprocessing complete!")
        logger.info("="*50)

    def save_processed_data(self, output_path):
        """Save processed data to CSV (Legacy whole-file mode)"""
        logger.info(f"Saving processed data to {output_path}")
        self.df.to_csv(output_path, index=False)
        logger.info(f"Data saved successfully")
        return output_path
    
    def get_data_summary(self):
        """Get summary statistics of processed data"""
        if self.df is None:
            return {"error": "No data loaded in memory. Summary only available in whole-file mode."}
        summary = {
            'total_records': len(self.df),
            'total_columns': len(self.df.columns),
            'missing_values': self.df.isnull().sum().to_dict(),
            'data_types': self.df.dtypes.to_dict(),
            'numeric_summary': self.df.describe().to_dict()
        }
        return summary
