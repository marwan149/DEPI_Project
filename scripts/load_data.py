#!/usr/bin/env python
"""
Load sample data from CSV files into the database
"""

import sys
from pathlib import Path

# Add project root and src path so imports resolve consistently
project_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / "src"))

import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from data_processing.preprocessor import DataPreprocessor
from database.db_init import StudentDatabase
from database.models import Student, Score, Attendance, PerformanceSummary
from utils import PathManager
from cli.common import print_header, print_step, print_success, print_error
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def _create_sqlalchemy_session(db_path):
    """Create a SQLAlchemy session for the SQLite database."""
    db_uri = f"sqlite:///{Path(db_path).absolute().as_posix()}"
    engine = create_engine(db_uri, echo=False, connect_args={"check_same_thread": False})
    Session = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    return Session()


def _normalize_date(value):
    date = pd.to_datetime(value, errors='coerce')
    if pd.isna(date):
        date = pd.Timestamp(pd.Timestamp.now().date())
    return date


def _load_processed_csv_into_db(processed_csv_path, db_path, chunksize=5000):
    """Load the processed CSV into the database using bulk_insert_mappings per chunk."""
    session = _create_sqlalchemy_session(db_path)
    try:
        inserted_student_ids = set()
        summary_by_student = {}

        for chunk_index, chunk in enumerate(pd.read_csv(processed_csv_path, chunksize=chunksize), start=1):
            student_rows = []
            score_rows = []
            attendance_rows = []

            for _, row in chunk.iterrows():
                student_id = int(row['Student_id'])
                if student_id not in inserted_student_ids:
                    student_rows.append({
                        'student_id': student_id,
                        'name': row.get('name'),
                        'age': int(row['age']) if pd.notna(row.get('age')) else None,
                        'grade_level': int(row['grade_level']) if pd.notna(row.get('grade_level')) else None,
                        'socioeconomic_status': row.get('socioeconomic_status'),
                        'study_hours_per_week': float(row['study_hours_per_week']) if pd.notna(row.get('study_hours_per_week')) else None,
                        'extracurricular_activities': int(row['extracurricular_activities']) if pd.notna(row.get('extracurricular_activities')) else None,
                        'performance_category': row.get('performance_category'),
                        'gpa_category': row.get('gpa_category')
                    })
                    inserted_student_ids.add(student_id)

                date = _normalize_date(row.get('date'))
                month = date.strftime('%Y-%m')
                year = date.year
                date_value = date.date()

                score_columns = {
                    'Math_score': 1,
                    'Physics_score': 2,
                    'Chemistry_score': 3,
                    'Biology_score': 4,
                    'English_score': 5,
                    'CS_score': 6
                }
                for subject_col, subject_id in score_columns.items():
                    if pd.notna(row.get(subject_col)):
                        score_rows.append({
                            'student_id': student_id,
                            'subject_id': subject_id,
                            'score': float(row[subject_col]),
                            'date': date_value,
                            'month': month,
                            'year': year
                        })

                attendance_rows.append({
                    'student_id': student_id,
                    'attendance_rate': float(row['attendance']) if pd.notna(row.get('attendance')) else None,
                    'class_participation': float(row['class_participation']) if pd.notna(row.get('class_participation')) else None,
                    'assignment_completion_rate': float(row['assignment_completion_rate']) if pd.notna(row.get('assignment_completion_rate')) else None,
                    'library_visits_per_month': int(row['library_visits_per_month']) if pd.notna(row.get('library_visits_per_month')) else None,
                    'date': date_value,
                    'month': month,
                    'year': year
                })

                summary_by_student[student_id] = {
                    'student_id': student_id,
                    'average_score': float(row['average_score']) if pd.notna(row.get('average_score')) else None,
                    'gpa': float(row['GPA']) if pd.notna(row.get('GPA')) else None,
                    'performance_level': row.get('performance_category'),
                    'month': month,
                    'year': year
                }

            if student_rows:
                session.bulk_insert_mappings(Student, student_rows)
            if score_rows:
                session.bulk_insert_mappings(Score, score_rows)
            if attendance_rows:
                session.bulk_insert_mappings(Attendance, attendance_rows)
            session.commit()
            logger.info(f"Inserted chunk {chunk_index} into database: {len(student_rows)} students, {len(score_rows)} scores, {len(attendance_rows)} attendance")

        if summary_by_student:
            session.bulk_insert_mappings(PerformanceSummary, list(summary_by_student.values()))
            session.commit()
            logger.info(f"Inserted performance summary records: {len(summary_by_student)}")
    finally:
        session.close()


def load_data():
    """Load data from CSV into database"""
    print_header("DATA LOADING")
    
    try:
        # Define paths
        raw_data_path = PathManager.raw_data() / "student_bigdata.csv"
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
        db.insert_subjects()
        db.close()
        print_success("Database schema created")
        
        # Step 3: Load into database
        print_step(3, "Loading data into database...")
        _load_processed_csv_into_db(str(processed_data_path), str(db_path))
        db.connect()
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
