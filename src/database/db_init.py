"""
Database Module
Handles SQLite database initialization, schema creation, and data insertion
"""

import sqlite3
import pandas as pd
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class StudentDatabase:
    """Manages SQLite database for student performance data"""
    
    def __init__(self, db_path):
        """Initialize database connection"""
        self.db_path = db_path
        self.conn = None
        self.cursor = None
    
    def connect(self):
        """Establish database connection"""
        try:
            self.conn = sqlite3.connect(self.db_path)
            self.cursor = self.conn.cursor()
            logger.info(f"Connected to database: {self.db_path}")
        except Exception as e:
            logger.error(f"Connection failed: {e}")
            raise
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
            logger.info("Database connection closed")
    
    def create_schema(self):
        """Create normalized database schema"""
        logger.info("Creating database schema...")
        
        # Drop existing tables if they exist
        tables_to_drop = ['attendance', 'scores', 'performance_summary', 'students', 'subjects']
        for table in tables_to_drop:
            self.cursor.execute(f'DROP TABLE IF EXISTS {table}')
        
        # Create Students table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS students (
                student_id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                age INTEGER,
                grade_level INTEGER,
                socioeconomic_status TEXT,
                study_hours_per_week REAL,
                extracurricular_activities INTEGER,
                performance_category TEXT,
                gpa_category TEXT,
                created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create Subjects table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS subjects (
                subject_id INTEGER PRIMARY KEY AUTOINCREMENT,
                subject_name TEXT UNIQUE NOT NULL,
                description TEXT
            )
        ''')
        
        # Create Scores table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS scores (
                score_id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                subject_id INTEGER NOT NULL,
                score REAL NOT NULL,
                date DATE NOT NULL,
                month TEXT,
                year INTEGER,
                created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (student_id) REFERENCES students(student_id),
                FOREIGN KEY (subject_id) REFERENCES subjects(subject_id)
            )
        ''')
        
        # Create Attendance table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS attendance (
                attendance_id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                attendance_rate REAL NOT NULL,
                class_participation REAL,
                assignment_completion_rate REAL,
                library_visits_per_month INTEGER,
                date DATE NOT NULL,
                month TEXT,
                year INTEGER,
                created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (student_id) REFERENCES students(student_id)
            )
        ''')
        
        # Create Performance Summary table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS performance_summary (
                summary_id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                average_score REAL,
                gpa REAL,
                highest_score REAL,
                lowest_score REAL,
                attendance_rate REAL,
                performance_level TEXT,
                month TEXT,
                year INTEGER,
                updated_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (student_id) REFERENCES students(student_id)
            )
        ''')
        
        self.conn.commit()
        logger.info("Database schema created successfully")
    
    def insert_subjects(self):
        """Insert subject records"""
        logger.info("Inserting subjects...")
        
        subjects = [
            ('Math', 'Mathematics'),
            ('Physics', 'Physics'),
            ('Chemistry', 'Chemistry'),
            ('Biology', 'Biology'),
            ('English', 'English Language'),
            ('CS', 'Computer Science')
        ]
        
        for subject in subjects:
            try:
                self.cursor.execute(
                    'INSERT INTO subjects (subject_name, description) VALUES (?, ?)',
                    subject
                )
            except sqlite3.IntegrityError:
                pass  # Subject already exists
        
        self.conn.commit()
        logger.info("Subjects inserted")
    
    def insert_data(self, csv_path):
        """Insert student data from CSV into database"""
        logger.info(f"Inserting data from {csv_path}...")
        
        df = pd.read_csv(csv_path)
        
        # Insert student records
        logger.info("Inserting student records...")
        for idx, row in df.iterrows():
            try:
                self.cursor.execute('''
                    INSERT INTO students 
                    (student_id, name, age, grade_level, socioeconomic_status, 
                     study_hours_per_week, extracurricular_activities, 
                     performance_category, gpa_category)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    int(row['Student_id']),
                    row['name'],
                    int(row['age']) if pd.notna(row['age']) else 15,
                    int(row['grade_level']) if pd.notna(row['grade_level']) else 10,
                    row['socioeconomic_status'],
                    row['study_hours_per_week'],
                    int(row['extracurricular_activities']),
                    row['performance_category'],
                    row['gpa_category']
                ))
            except Exception as e:
                logger.warning(f"Error inserting student {row['Student_id']}: {e}")
        
        self.conn.commit()
        logger.info(f"Inserted {len(df)} student records")
        
        # Insert score records
        logger.info("Inserting score records...")
        score_columns = {
            'Math_score': 1,
            'Physics_score': 2,
            'Chemistry_score': 3,
            'Biology_score': 4,
            'English_score': 5,
            'CS_score': 6
        }
        
        records_inserted = 0
        for idx, row in df.iterrows():
            student_id = int(row['Student_id'])
            date = pd.to_datetime(row['date'], errors='coerce')
            if pd.isna(date):
                date = pd.Timestamp(datetime.now().date())
            month = date.strftime('%Y-%m')
            year = date.year
            
            for subject_col, subject_id in score_columns.items():
                try:
                    score = row[subject_col]
                    if pd.notna(score):
                        self.cursor.execute('''
                            INSERT INTO scores 
                            (student_id, subject_id, score, date, month, year)
                            VALUES (?, ?, ?, ?, ?, ?)
                        ''', (student_id, subject_id, float(score), str(date.date()), month, year))
                        records_inserted += 1
                except Exception as e:
                    logger.warning(f"Error inserting score: {e}")
        
        self.conn.commit()
        logger.info(f"Inserted {records_inserted} score records")
        
        # Insert attendance records
        logger.info("Inserting attendance records...")
        attendance_inserted = 0
        for idx, row in df.iterrows():
            student_id = int(row['Student_id'])
            date = pd.to_datetime(row['date'], errors='coerce')
            if pd.isna(date):
                date = pd.Timestamp(datetime.now().date())
            month = date.strftime('%Y-%m')
            year = date.year
            
            try:
                self.cursor.execute('''
                    INSERT INTO attendance
                    (student_id, attendance_rate, class_participation, 
                     assignment_completion_rate, library_visits_per_month, date, month, year)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    student_id,
                    row['attendance'],
                    row['class_participation'],
                    row['assignment_completion_rate'],
                    int(row['library_visits_per_month']),
                    str(date.date()),
                    month,
                    year
                ))
                attendance_inserted += 1
            except Exception as e:
                logger.warning(f"Error inserting attendance: {e}")
        
        self.conn.commit()
        logger.info(f"Inserted {attendance_inserted} attendance records")
        
        # Insert performance summary
        logger.info("Inserting performance summary...")
        summary_inserted = 0
        for idx, row in df.iterrows():
            student_id = int(row['Student_id'])
            date = pd.to_datetime(row['date'], errors='coerce')
            if pd.isna(date):
                date = pd.Timestamp(datetime.now().date())
            month = date.strftime('%Y-%m')
            year = date.year
            
            try:
                self.cursor.execute('''
                    INSERT INTO performance_summary
                    (student_id, average_score, gpa, performance_level, month, year)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (
                    student_id,
                    row['average_score'],
                    row['GPA'],
                    row['performance_category'],
                    month,
                    year
                ))
                summary_inserted += 1
            except Exception as e:
                logger.warning(f"Error inserting summary: {e}")
        
        self.conn.commit()
        logger.info(f"Inserted {summary_inserted} performance summary records")
    
    def create_indexes(self):
        """Create indexes for better query performance"""
        logger.info("Creating indexes...")
        
        indexes = [
            'CREATE INDEX IF NOT EXISTS idx_student_id ON students(student_id)',
            'CREATE INDEX IF NOT EXISTS idx_scores_student ON scores(student_id)',
            'CREATE INDEX IF NOT EXISTS idx_scores_subject ON scores(subject_id)',
            'CREATE INDEX IF NOT EXISTS idx_scores_student_subject ON scores(student_id, subject_id)',
            'CREATE INDEX IF NOT EXISTS idx_attendance_student ON attendance(student_id)',
            'CREATE INDEX IF NOT EXISTS idx_attendance_student_month ON attendance(student_id, month)',
            'CREATE INDEX IF NOT EXISTS idx_performance_student ON performance_summary(student_id)',
            'CREATE INDEX IF NOT EXISTS idx_performance_student_month ON performance_summary(student_id, month)',
        ]
        
        for index_sql in indexes:
            self.cursor.execute(index_sql)
        
        self.conn.commit()
        logger.info("Indexes created")
    
    def initialize(self, csv_path):
        """Initialize database with schema and data"""
        logger.info("="*50)
        logger.info("Initializing database")
        logger.info("="*50)
        
        self.connect()
        self.create_schema()
        self.insert_subjects()
        self.insert_data(csv_path)
        self.create_indexes()
        
        logger.info("="*50)
        logger.info("Database initialization complete!")
        logger.info("="*50)
    
    def get_statistics(self):
        """Get database statistics"""
        self.cursor.execute('SELECT COUNT(*) FROM students')
        student_count = self.cursor.fetchone()[0]
        
        self.cursor.execute('SELECT COUNT(*) FROM scores')
        score_count = self.cursor.fetchone()[0]
        
        self.cursor.execute('SELECT COUNT(*) FROM attendance')
        attendance_count = self.cursor.fetchone()[0]
        
        return {
            'students': student_count,
            'scores': score_count,
            'attendance': attendance_count
        }


def main():
    """Main execution function"""
    from utils.paths import PathManager
    db_path = str(PathManager.database() / 'student_performance.db')
    csv_path = str(PathManager.processed_data() / 'student_bigdata_processed.csv')
    
    # Initialize database
    db = StudentDatabase(db_path)
    db.initialize(csv_path)
    
    # Print statistics
    stats = db.get_statistics()
    print("\nDatabase Statistics:")
    print(f"Students: {stats['students']}")
    print(f"Score Records: {stats['scores']}")
    print(f"Attendance Records: {stats['attendance']}")
    
    db.close()


if __name__ == "__main__":
    main()
