"""
Data Preprocessing Module
Handles data cleaning, validation, and transformation for Student Performance Data
"""

import pandas as pd
import numpy as np
from datetime import datetime
import logging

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
        
    def _handle_missing_values_chunk(self, chunk):
        """Handle missing values for an individual data chunk"""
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
            if not chunk['age'].mode().empty:
                chunk['age'] = chunk['age'].fillna(chunk['age'].mode()[0])
        if 'grade_level' in chunk.columns:
            if not chunk['grade_level'].mode().empty:
                chunk['grade_level'] = chunk['grade_level'].fillna(chunk['grade_level'].mode()[0])
        if 'socioeconomic_status' in chunk.columns:
            if not chunk['socioeconomic_status'].mode().empty:
                chunk['socioeconomic_status'] = chunk['socioeconomic_status'].fillna(chunk['socioeconomic_status'].mode()[0])
        if 'date' in chunk.columns:
            chunk['date'] = chunk['date'].fillna(str(datetime.now().date()))
        return chunk

    def _categorize_performance_chunk(self, chunk):
        """Categorize performance for an individual data chunk"""
        if 'average_score' in chunk.columns:
            def categorize(score):
                if score >= 70:
                    return 'High'
                elif score >= 50:
                    return 'Medium'
                else:
                    return 'Low'
            chunk['performance_category'] = chunk['average_score'].apply(categorize)
        if 'GPA' in chunk.columns:
            def categorize_gpa(gpa):
                if gpa >= 3.0:
                    return 'Excellent'
                elif gpa >= 2.5:
                    return 'Good'
                elif gpa >= 2.0:
                    return 'Average'
                else:
                    return 'Below Average'
            chunk['gpa_category'] = chunk['GPA'].apply(categorize_gpa)
        return chunk

    def _clean_chunk(self, chunk):
        """Clean one CSV chunk before concatenating it into the full DataFrame"""
        chunk = chunk.copy()
        chunk = self._handle_missing_values_chunk(chunk)
        chunk = self._categorize_performance_chunk(chunk)
        chunk = chunk.drop_duplicates()
        return chunk

    def load_data(self, chunksize=5000):
        """Load CSV data in chunks and clean each chunk independently"""
        logger.info(f"Loading data from {self.csv_path} with chunksize={chunksize}")
        chunks = []
        for chunk_index, chunk in enumerate(pd.read_csv(self.csv_path, chunksize=chunksize), start=1):
            cleaned_chunk = self._clean_chunk(chunk)
            chunks.append(cleaned_chunk)
            logger.info(f"Processed chunk {chunk_index}: {len(cleaned_chunk)} rows")
        self.df = pd.concat(chunks, ignore_index=True) if chunks else pd.DataFrame()
        self.remove_duplicates()
        self.original_shape = self.df.shape
        logger.info(f"Data loaded: {self.original_shape[0]} rows, {self.original_shape[1]} columns")
        return self.df
    
    def handle_missing_values(self):
        """Handle missing values using appropriate strategies"""
        logger.info("Handling missing values...")
        self.df = self._handle_missing_values_chunk(self.df)
        logger.info(f"Missing values handled. Remaining: {self.df.isnull().sum().sum()}")
        return self.df
    
    def remove_duplicates(self):
        """Remove duplicate records"""
        logger.info("Removing duplicates...")
        initial_rows = len(self.df)
        self.df = self.df.drop_duplicates()
        logger.info(f"Removed {initial_rows - len(self.df)} duplicate rows")
        return self.df
    
    def validate_data_types(self):
        """Convert and validate data types"""
        logger.info("Validating data types...")
        
        # Ensure numeric columns are float
        numeric_cols = ['age', 'grade_level', 'Math_score', 'Physics_score', 
                       'Chemistry_score', 'Biology_score', 'English_score', 
                       'CS_score', 'attendance', 'study_hours_per_week', 
                       'class_participation', 'assignment_completion_rate',
                       'library_visits_per_month', 'extracurricular_activities',
                       'average_score', 'GPA']
        
        for col in numeric_cols:
            if col in self.df.columns:
                self.df[col] = pd.to_numeric(self.df[col], errors='coerce')
                self.df[col] = self.df[col].fillna(0)
        
        # Convert date to datetime
        if 'date' in self.df.columns:
            self.df['date'] = pd.to_datetime(self.df['date'], errors='coerce')
            self.df['date'] = self.df['date'].fillna(pd.Timestamp(datetime.now().date()))
        
        logger.info("Data types validated")
        return self.df
    
    def categorize_performance(self):
        """Categorize student performance as High, Medium, Low"""
        logger.info("Categorizing performance levels...")
        self.df = self._categorize_performance_chunk(self.df)
        logger.info("Performance categories added")
        return self.df
    
    def normalize_scores(self):
        """Normalize scores to 0-100 scale"""
        logger.info("Normalizing scores...")
        
        score_columns = ['Math_score', 'Physics_score', 'Chemistry_score', 
                        'Biology_score', 'English_score', 'CS_score']
        
        for col in score_columns:
            if col in self.df.columns:
                min_val = self.df[col].min()
                max_val = self.df[col].max()
                if max_val > min_val:
                    self.df[col] = ((self.df[col] - min_val) / (max_val - min_val)) * 100
        
        logger.info("Scores normalized")
        return self.df
    
    def ensure_data_quality(self):
        """Ensure all values are within acceptable ranges"""
        logger.info("Ensuring data quality...")
        
        # Attendance should be 0-100
        if 'attendance' in self.df.columns:
            self.df['attendance'] = self.df['attendance'].clip(0, 100)
        
        # Age should be between 14-18
        if 'age' in self.df.columns:
            self.df['age'] = self.df['age'].clip(14, 18)
        
        # Grade level should be between 9-12
        if 'grade_level' in self.df.columns:
            self.df['grade_level'] = self.df['grade_level'].clip(9, 12)
        
        # GPA should be 0-4
        if 'GPA' in self.df.columns:
            self.df['GPA'] = self.df['GPA'].clip(0, 4.0)
        
        logger.info("Data quality ensured")
        return self.df
    
    def preprocess(self):
        """Run complete preprocessing pipeline"""
        logger.info("="*50)
        logger.info("Starting data preprocessing pipeline")
        logger.info("="*50)
        
        self.load_data()
        self.validate_data_types()
        self.normalize_scores()
        self.ensure_data_quality()
        
        logger.info("="*50)
        logger.info(f"Preprocessing complete!")
        logger.info(f"Original shape: {self.original_shape}")
        logger.info(f"Final shape: {self.df.shape}")
        logger.info(f"Data quality report - Null values: {self.df.isnull().sum().sum()}")
        logger.info("="*50)
        
        return self.df
    
    def save_processed_data(self, output_path):
        """Save processed data to CSV"""
        logger.info(f"Saving processed data to {output_path}")
        self.df.to_csv(output_path, index=False)
        logger.info(f"Data saved successfully")
        return output_path
    
    def get_data_summary(self):
        """Get summary statistics of processed data"""
        summary = {
            'total_records': len(self.df),
            'total_columns': len(self.df.columns),
            'missing_values': self.df.isnull().sum().to_dict(),
            'data_types': self.df.dtypes.to_dict(),
            'numeric_summary': self.df.describe().to_dict()
        }
        return summary


def main():
    """Main execution function"""
    from utils.paths import PathManager
    # Initialize preprocessor
    preprocessor = DataPreprocessor(str(PathManager.raw_data() / 'student_bigdata.csv'))
    
    # Run preprocessing pipeline
    processed_data = preprocessor.preprocess()
    
    # Save processed data
    output_path = str(PathManager.processed_data() / 'student_bigdata_processed.csv')
    preprocessor.save_processed_data(output_path)
    
    # Print summary
    summary = preprocessor.get_data_summary()
    print("\nData Summary:")
    print(f"Total Records: {summary['total_records']}")
    print(f"Total Columns: {summary['total_columns']}")
    print(f"\nProcessed data saved to: {output_path}")


if __name__ == "__main__":
    main()
