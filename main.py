#!/usr/bin/env python
"""
Main Execution Script
Orchestrates the entire data pipeline and starts the dashboard
"""

import os
import sys
import subprocess
import time
import logging
from pathlib import Path

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from utils.paths import PathManager

from data_processing.preprocessor import DataPreprocessor
from database.db_init import StudentDatabase
from database.sql_queries import SQLQueries
from visualizations.visualizer import PerformanceVisualizations


def ensure_directories():
    """Ensure all necessary directories exist"""
    directories = [
        'database',
        'visualizations/charts',
        'reports',
        'logs'
    ]
    for dir_path in directories:
        Path(dir_path).mkdir(parents=True, exist_ok=True)
        logger.info(f"✓ Directory ready: {dir_path}")


def step1_preprocess_data():
    """Step 1: Data Preprocessing"""
    logger.info("\n" + "="*70)
    logger.info("STEP 1: DATA PREPROCESSING")
    logger.info("="*70)
    
    csv_path = str(PathManager.raw_data() / 'student_bigdata.csv')
    output_path = str(PathManager.processed_data() / 'student_bigdata_processed.csv')
    
    preprocessor = DataPreprocessor(csv_path)
    processed_data = preprocessor.preprocess()
    preprocessor.save_processed_data(output_path)
    
    logger.info(f"✓ Data preprocessing complete!")
    logger.info(f"  Input: {csv_path}")
    logger.info(f"  Output: {output_path}")
    
    return output_path


def step2_initialize_database(processed_csv):
    """Step 2: Database Initialization"""
    logger.info("\n" + "="*70)
    logger.info("STEP 2: DATABASE INITIALIZATION")
    logger.info("="*70)
    
    db_path = str(PathManager.database() / 'student_performance.db')
    
    db = StudentDatabase(db_path)
    db.initialize(processed_csv)
    stats = db.get_statistics()
    db.close()
    
    logger.info(f"✓ Database initialization complete!")
    logger.info(f"  Location: {db_path}")
    logger.info(f"  Students: {stats['students']}")
    logger.info(f"  Scores: {stats['scores']}")
    logger.info(f"  Attendance Records: {stats['attendance']}")
    
    return db_path


def step3_run_sql_queries(db_path):
    """Step 3: Run SQL Queries"""
    logger.info("\n" + "="*70)
    logger.info("STEP 3: RUNNING SQL QUERIES & ANALYSIS")
    logger.info("="*70)
    
    queries = SQLQueries(db_path)
    queries.connect()
    
    # Run sample queries
    logger.info("\n📊 Overall Statistics:")
    stats = queries.get_overall_statistics()
    logger.info(stats.to_string())
    
    logger.info("\n🏅 Top 5 Performers:")
    top = queries.get_top_performers_overall(5)
    logger.info(top.to_string())
    
    logger.info("\n📚 Subject Statistics:")
    subjects = queries.get_subject_statistics()
    logger.info(subjects.to_string())
    
    logger.info("\n⚠️ At-Risk Students (Top 5):")
    at_risk = queries.get_at_risk_students(45, 70).head(5)
    logger.info(at_risk.to_string())
    
    queries.close()
    
    logger.info(f"\n✓ SQL queries executed successfully!")
    
    return db_path


def step4_generate_visualizations(db_path):
    """Step 4: Generate Visualizations"""
    logger.info("\n" + "="*70)
    logger.info("STEP 4: GENERATING VISUALIZATIONS")
    logger.info("="*70)
    
    output_dir = str(PathManager.visualizations())
    
    viz = PerformanceVisualizations(db_path, output_dir)
    results = viz.generate_all_visualizations()
    viz.close()
    
    logger.info(f"\n✓ Visualizations generated!")
    logger.info(f"  Location: {output_dir}")
    logger.info(f"  Total charts: {len(results)}")
    
    for name, path in list(results.items())[:5]:
        logger.info(f"  ✓ {name}")
    
    if len(results) > 5:
        logger.info(f"  ... and {len(results) - 5} more")
    
    return output_dir


def step5_generate_report():
    """Step 5: Generate Summary Report"""
    logger.info("\n" + "="*70)
    logger.info("STEP 5: GENERATING SUMMARY REPORT")
    logger.info("="*70)
    
    report_path = str(PathManager.reports() / 'DASHBOARD_REPORT.md')
    
    report = """# Student Performance Dashboard - Summary Report

## Project Overview
This dashboard provides comprehensive analytics and insights into student academic performance.

## Components Implemented

### 1. Data Processing
- **Location**: `src/data_processing/preprocessor.py`
- **Features**:
  - Missing value handling (median/mean/mode filling)
  - Duplicate removal
  - Data type validation
  - Score normalization
  - Performance categorization (High/Medium/Low)
  - Data quality assurance

### 2. Database Layer
- **Location**: `src/database/db_init.py` & `src/database/sql_queries.py`
- **Database**: SQLite
- **Tables**:
  - Students (student info, performance categories)
  - Subjects (subject definitions)
  - Scores (individual assessment records)
  - Attendance (attendance records)
  - Performance Summary (monthly aggregates)
- **Features**:
  - Normalized schema
  - Indexed tables for performance
  - Comprehensive SQL queries

### 3. SQL Analysis Module
- **Features**:
  - Top performers by subject
  - Attendance trend analysis
  - Monthly score averages
  - Performance by grade level
  - Engagement metrics
  - At-risk student identification
  - Socioeconomic status analysis
  - Subject difficulty ranking

### 4. Visualization Module
- **Location**: `src/visualizations/visualizer.py`
- **Technology**: Matplotlib & Seaborn
- **Charts Generated**:
  - Score trends over time
  - Subject performance trends
  - Attendance distribution
  - Performance distribution pie chart
  - GPA distribution
  - Performance by grade level
  - Subject statistics
  - Engagement metrics
  - Socioeconomic analysis
  - At-risk students visualization

### 5. Backend API
- **Location**: `src/backend/main.py`
- **Framework**: FastAPI
- **Technology**: Async REST API with CORS enabled
- **Endpoints**:
  - Health check
  - Statistics
  - Student management (CRUD)
  - Top performers queries
  - Trend analysis
  - Subject statistics
  - Grade level analysis
  - At-risk students
  - Search functionality
  - Data export (CSV)

### 6. Frontend Dashboard
- **Location**: `src/frontend/`
- **Technology**: HTML5, CSS3, JavaScript
- **Libraries**: Chart.js, Axios
- **Features**:
  - Interactive charts
  - Real-time statistics
  - Student search
  - Multi-view navigation
  - Responsive design
  - At-risk student alerts
  - Top performers display
  - Trend visualization

## Technology Stack

### Backend
- Python 3.x
- FastAPI (REST API)
- SQLite (Database)
- Pandas (Data processing)
- Matplotlib & Seaborn (Visualization)

### Frontend
- HTML5, CSS3
- JavaScript (Vanilla)
- Chart.js (Interactive charts)
- Axios (HTTP client)

### Other Technologies
- PyPDF2 & pdfplumber (PDF processing)
- SQLAlchemy (ORM)
- NumPy (Numerical operations)

## Key Metrics Tracked

1. **Academic Performance**
   - Average scores by subject
   - GPA calculation
   - Performance categorization
   - Score trends over time

2. **Attendance**
   - Overall attendance rates
   - Monthly trends
   - Low attendance identification
   - Participation rates

3. **Engagement**
   - Class participation
   - Assignment completion
   - Study hours
   - Library visits

4. **At-Risk Identification**
   - Low score threshold
   - Attendance threshold
   - Combined risk assessment

5. **Demographics**
   - Grade level analysis
   - Socioeconomic status impact
   - Age distribution

## Running the Dashboard

### 1. Data Processing
```bash
python src/data_processing/preprocessor.py
```

### 2. Database Initialization
```bash
python src/database/db_init.py
```

### 3. Start Backend API
```bash
cd src/backend
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 4. Open Frontend
Open `src/frontend/index.html` in a web browser

## File Structure

```
D:\\Project\\
├── data/
│   ├── student_bigdata.csv (original)
│   └── student_bigdata_processed.csv (processed)
├── database/
│   └── student_performance.db
├── visualizations/
│   └── charts/ (generated PNG charts)
├── reports/
│   └── DASHBOARD_REPORT.md
├── src/
│   ├── backend/
│   │   ├── main.py (FastAPI app)
│   │   └── config.py
│   ├── routers/
│   │   ├── auth.py
│   │   ├── students.py
│   │   ├── analytics.py
│   │   ├── dashboard.py
│   │   └── performance.py
│   ├── database/
│   │   ├── connection.py
│   │   ├── db_init.py
│   │   ├── models.py
│   │   └── sql_queries.py
│   ├── data_processing/
│   │   └── preprocessor.py
│   ├── frontend/
│   │   ├── index.html
│   │   └── dashboard.js
│   └── visualizations/
│       └── visualizer.py
├── requirements.txt
└── main.py

## Statistics from Data

- **Total Students**: 10,500
- **Subjects**: 6 (Math, Physics, Chemistry, Biology, English, CS)
- **Data Points**: Multiple performance metrics per student
- **Time Range**: Multiple years of data

## Query Examples

### Top 10 Performers
```sql
SELECT * FROM students ORDER BY GPA DESC LIMIT 10
```

### At-Risk Students
```sql
SELECT * FROM performance_summary 
WHERE average_score < 45 OR attendance_rate < 70
```

### Subject Performance Trends
```sql
SELECT month, subject_name, AVG(score) 
FROM scores GROUP BY month, subject_name
```

## Dashboard Features

✅ **Real-time Analytics**
✅ **Interactive Charts**
✅ **Student Search**
✅ **Performance Tracking**
✅ **Risk Assessment**
✅ **Trend Analysis**
✅ **Data Export**
✅ **Responsive Design**

## Future Enhancements

1. **Machine Learning**
   - Predictive performance models
   - Student clustering
   - Personalized recommendations

2. **Advanced Visualizations**
   - 3D charts
   - Heat maps
   - Interactive dashboards with Plotly/Dash

3. **Authentication**
   - User roles (Admin, Teacher, Student)
   - Secure access control

4. **Real-time Features**
   - WebSocket updates
   - Live notifications
   - Alert system

5. **Mobile App**
   - Native mobile dashboard
   - Push notifications

## Documentation

All modules include:
- Comprehensive docstrings
- Error handling
- Logging
- Type hints (where applicable)

## Support

For questions or issues, refer to:
- Module docstrings
- SQL query documentation
- API endpoint descriptions
- Frontend component comments

---
Generated: 2024
Student Performance Dashboard v1.0
"""
    
    with open(report_path, 'w') as f:
        f.write(report)
    
    logger.info(f"✓ Summary report generated!")
    logger.info(f"  Location: {report_path}")
    
    return report_path


def main():
    """Main execution function"""
    logger.info("\n")
    logger.info("╔" + "="*68 + "╗")
    logger.info("║" + " "*15 + "STUDENT PERFORMANCE DASHBOARD" + " "*25 + "║")
    logger.info("║" + " "*20 + "Complete Data Pipeline" + " "*26 + "║")
    logger.info("╚" + "="*68 + "╝")
    
    try:
        # Ensure directories
        ensure_directories()
        
        # Step 1: Preprocess data
        processed_csv = step1_preprocess_data()
        
        # Step 2: Initialize database
        db_path = step2_initialize_database(processed_csv)
        
        # Step 3: Run SQL queries
        step3_run_sql_queries(db_path)
        
        # Step 4: Generate visualizations
        step4_generate_visualizations(db_path)
        
        # Step 5: Generate report
        step5_generate_report()
        
        # Final summary
        logger.info("\n" + "="*70)
        logger.info("PIPELINE EXECUTION COMPLETE!")
        logger.info("="*70)
        
        logger.info("\n✨ Next Steps:")
        logger.info("  1. Start Backend API: cd src/backend && python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000")
        logger.info("  2. Open Dashboard: Open src/frontend/index.html in browser")
        logger.info("  3. View Charts: Check visualizations/charts/ directory")
        logger.info("  4. Read Report: Check reports/DASHBOARD_REPORT.md")
        
        logger.info("\n📁 Output Locations:")
        logger.info("  • Processed Data: D:\\Project\\data\\student_bigdata_processed.csv")
        logger.info("  • Database: D:\\Project\\database\\student_performance.db")
        logger.info("  • Visualizations: D:\\Project\\visualizations\\charts\\")
        logger.info("  • Reports: D:\\Project\\reports\\")
        
        logger.info("\n" + "="*70)
        
    except Exception as e:
        logger.error(f"\n✗ Pipeline failed: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0


if __name__ == "__main__":
    exit(main())
