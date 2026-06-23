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
        
    def load_data(self):
        """Load CSV data"""
        logger.info(f"Loading data from {self.csv_path}")
        self.df = pd.read_csv(self.csv_path)
        self.original_shape = self.df.shape
        logger.info(f"Data loaded: {self.original_shape[0]} rows, {self.original_shape[1]} columns")
        return self.df
    
    def handle_missing_values(self):
        """Handle missing values using appropriate strategies"""
        logger.info("Handling missing values...")
        
        # For numeric scores, fill with column median
        score_columns = ['Math_score', 'Physics_score', 'Chemistry_score', 
                        'Biology_score', 'English_score', 'CS_score']
        for col in score_columns:
            if col in self.df.columns:
                self.df[col].fillna(self.df[col].median(), inplace=True)
        
        # For attendance, fill with mean
        if 'attendance' in self.df.columns:
            self.df['attendance'].fillna(self.df['attendance'].mean(), inplace=True)
        
        # For study hours, fill with median
        if 'study_hours_per_week' in self.df.columns:
            self.df['study_hours_per_week'].fillna(self.df['study_hours_per_week'].median(), inplace=True)
        
        # For class participation, fill with mean
        if 'class_participation' in self.df.columns:
            self.df['class_participation'].fillna(self.df['class_participation'].mean(), inplace=True)
        
        # For assignment completion rate, fill with mean
        if 'assignment_completion_rate' in self.df.columns:
            self.df['assignment_completion_rate'].fillna(self.df['assignment_completion_rate'].mean(), inplace=True)
        
        # For library visits, fill with median
        if 'library_visits_per_month' in self.df.columns:
            self.df['library_visits_per_month'].fillna(self.df['library_visits_per_month'].median(), inplace=True)
        
        # For extracurricular activities, fill with median
        if 'extracurricular_activities' in self.df.columns:
            self.df['extracurricular_activities'].fillna(self.df['extracurricular_activities'].median(), inplace=True)
        
        # For age and grade level, fill with mode
        if 'age' in self.df.columns:
            self.df['age'].fillna(self.df['age'].mode()[0], inplace=True)
        if 'grade_level' in self.df.columns:
            self.df['grade_level'].fillna(self.df['grade_level'].mode()[0], inplace=True)
        
        # For socioeconomic status, fill with mode
        if 'socioeconomic_status' in self.df.columns:
            self.df['socioeconomic_status'].fillna(self.df['socioeconomic_status'].mode()[0], inplace=True)
        
        # For date, fill with today's date
        if 'date' in self.df.columns:
            self.df['date'].fillna(str(datetime.now().date()), inplace=True)
        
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
                self.df[col].fillna(0, inplace=True)
        
        # Convert date to datetime
        if 'date' in self.df.columns:
            self.df['date'] = pd.to_datetime(self.df['date'], errors='coerce')
            self.df['date'].fillna(pd.Timestamp(datetime.now().date()), inplace=True)
        
        logger.info("Data types validated")
        return self.df
    
    def categorize_performance(self):
        """Categorize student performance as High, Medium, Low"""
        logger.info("Categorizing performance levels...")
        
        if 'average_score' in self.df.columns:
            def categorize(score):
                if score >= 70:
                    return 'High'
                elif score >= 50:
                    return 'Medium'
                else:
                    return 'Low'
            
            self.df['performance_category'] = self.df['average_score'].apply(categorize)
        
        if 'GPA' in self.df.columns:
            def categorize_gpa(gpa):
                if gpa >= 3.0:
                    return 'Excellent'
                elif gpa >= 2.5:
                    return 'Good'
                elif gpa >= 2.0:
                    return 'Average'
                else:
                    return 'Below Average'
            
            self.df['gpa_category'] = self.df['GPA'].apply(categorize_gpa)
        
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
        self.handle_missing_values()
        self.remove_duplicates()
        self.validate_data_types()
        self.normalize_scores()
        self.categorize_performance()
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
