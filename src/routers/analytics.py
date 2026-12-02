"""
Analytics API Router
Advanced analytics and insights endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import String, and_, cast, desc, func
from typing import List
import logging
import pandas as pd

from config import settings
from analytics.advanced_analytics import AdvancedAnalytics
from data_processing.preprocessor import DataPreprocessor
from database.connection import get_db
from database.models import Student, Score, Attendance, Subject
from schemas.responses import (
    TopPerformerResponse, AtRiskStudentResponse, TrendAnalysisResponse,
    SubjectPerformanceResponse, PerformanceDistributionResponse
)
from routers.auth import get_current_user
from utils.cache import cached

logger = logging.getLogger(__name__)

router = APIRouter()

@router.get("/top-performers", response_model=List[dict], summary="Get top performers")
@cached(lambda limit, db, current_user: f"analytics:top_performers:limit={limit}")
async def get_top_performers(
    limit: int = 10,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
) -> List[dict]:
    """
    Get top performing students based on average scores
    """
    try:
        query = db.query(
            Student.student_id,
            Student.name,
            func.avg(Score.score).label('average_score')
        ).join(Score, Student.student_id == Score.student_id).group_by(
            Student.student_id, Student.name
        ).order_by(desc('average_score')).limit(limit).all()
        
        result = []
        for rank, (student_id, name, avg_score) in enumerate(query, 1):
            result.append({
                "rank": rank,
                "student_id": student_id,
                "name": name,
                "average_score": round(avg_score, 2) if avg_score else 0
            })
        
        return result
    except Exception as e:
        logger.error(f"Error getting top performers: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve top performers"
        )

@router.get("/at-risk-students", response_model=List[dict], summary="Get at-risk students")
@cached(lambda threshold, db, current_user: f"analytics:at_risk_students:threshold={threshold}")
async def get_at_risk_students(
    threshold: float = 40,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
) -> List[dict]:
    """
    Get students at risk (average score below threshold)
    
    **Parameters:**
    - threshold: Score threshold for at-risk classification (default: 40)
    """
    try:
        query = db.query(
            Student.student_id,
            Student.name,
            func.avg(Score.score).label('average_score'),
            func.avg(Attendance.attendance_rate).label('attendance_rate')
        ).join(Score, Student.student_id == Score.student_id).join(
            Attendance, Student.student_id == Attendance.student_id
        ).group_by(
            Student.student_id, Student.name
        ).having(func.avg(Score.score) < threshold).all()
        
        result = []
        for student_id, name, avg_score, att_rate in query:
            # Determine risk level
            if avg_score < 30:
                risk_level = "Critical"
            elif avg_score < 40:
                risk_level = "High"
            else:
                risk_level = "Medium"
            
            result.append({
                "student_id": student_id,
                "name": name,
                "average_score": round(avg_score, 2) if avg_score else 0,
                "attendance_rate": round(att_rate, 2) if att_rate else 0,
                "risk_level": risk_level
            })
        
        return result
    except Exception as e:
        logger.error(f"Error getting at-risk students: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve at-risk students"
        )

@router.get("/subject-performance", response_model=List[dict], summary="Get subject statistics")
@cached(lambda db, current_user: "analytics:subject_performance")
async def get_subject_performance(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
) -> List[dict]:
    """
    Get performance statistics for each subject
    """
    try:
        query = db.query(
            Subject.subject_name,
            func.avg(Score.score).label('average_score'),
            func.max(Score.score).label('max_score'),
            func.min(Score.score).label('min_score'),
            func.count(Score.score_id).label('count')
        ).join(Score, Subject.subject_id == Score.subject_id).group_by(
            Subject.subject_id, Subject.subject_name
        ).all()
        
        result = []
        for subject_name, avg_score, max_score, min_score, count in query:
            result.append({
                "subject_name": subject_name,
                "average_score": round(avg_score, 2) if avg_score else 0,
                "highest_score": round(max_score, 2) if max_score else 0,
                "lowest_score": round(min_score, 2) if min_score else 0,
                "student_count": count
            })
        
        return result
    except Exception as e:
        logger.error(f"Error getting subject performance: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve subject performance"
        )

@router.get("/performance-distribution", response_model=dict, summary="Get performance distribution")
async def get_performance_distribution(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
) -> dict:
    """
    Get distribution of students by performance bands
    """
    try:
        total_scores = db.query(func.count(Score.score_id)).scalar()
        
        excellent = db.query(func.count(Score.score_id)).filter(
            Score.score >= 80
        ).scalar()
        
        good = db.query(func.count(Score.score_id)).filter(
            and_(Score.score >= 60, Score.score < 80)
        ).scalar()
        
        average = db.query(func.count(Score.score_id)).filter(
            and_(Score.score >= 40, Score.score < 60)
        ).scalar()
        
        poor = db.query(func.count(Score.score_id)).filter(
            Score.score < 40
        ).scalar()
        
        return {
            "excellent_80_100": excellent or 0,
            "good_60_79": good or 0,
            "average_40_59": average or 0,
            "poor_below_40": poor or 0,
            "total": total_scores or 0
        }
    except Exception as e:
        logger.error(f"Error getting performance distribution: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve performance distribution"
        )

@router.get("/top-performers-by-subject/{subject_name}", response_model=List[dict], summary="Get top performers by subject")
async def get_top_performers_by_subject(
    subject_name: str,
    limit: int = 10,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
) -> List[dict]:
    """Get top performing students in a specific subject"""
    try:
        query = db.query(
            Student.student_id,
            Student.name,
            Student.grade_level,
            func.avg(Score.score).label('average_score'),
            func.count(Score.score_id).label('assessments')
        ).join(Score, Student.student_id == Score.student_id).join(
            Subject, Score.subject_id == Subject.subject_id
        ).filter(Subject.subject_name == subject_name).group_by(
            Student.student_id, Student.name, Student.grade_level
        ).order_by(desc('average_score')).limit(limit).all()
        
        result = []
        for student_id, name, grade_level, avg_score, assessments in query:
            result.append({
                "student_id": student_id,
                "name": name,
                "grade_level": grade_level,
                "average_score": round(avg_score, 2) if avg_score else 0,
                "assessments": assessments
            })
        
        return result
    except Exception as e:
        logger.error(f"Error getting top performers by subject: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve top performers by subject"
        )

@router.get("/trends/attendance", response_model=List[dict], summary="Get attendance trends")
async def get_attendance_trends(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
) -> List[dict]:
    """Get attendance trends over time"""
    try:
        query = db.query(
            Attendance.month,
            func.avg(Attendance.attendance_rate).label('avg_attendance'),
            func.min(Attendance.attendance_rate).label('min_attendance'),
            func.max(Attendance.attendance_rate).label('max_attendance'),
            func.count(Attendance.student_id.distinct()).label('total_students')
        ).group_by(Attendance.month).order_by(Attendance.month).all()
        
        result = []
        for month, avg_att, min_att, max_att, total_students in query:
            result.append({
                "month": month,
                "avg_attendance": round(avg_att, 2) if avg_att else 0,
                "min_attendance": round(min_att, 2) if min_att else 0,
                "max_attendance": round(max_att, 2) if max_att else 0,
                "total_students": total_students or 0
            })
        
        return result
    except Exception as e:
        logger.error(f"Error getting attendance trends: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve attendance trends"
        )

@router.get("/trends/scores", response_model=List[dict], summary="Get score trends")
@cached(lambda db, current_user: "analytics:score_trends")
async def get_score_trends(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
) -> List[dict]:
    """Get score trends over time"""
    try:
        query = db.query(
            Score.month,
            func.avg(Score.score).label('average_score'),
            func.count(Score.score_id).label('students_assessed')
        ).group_by(Score.month).order_by(Score.month).all()
        
        result = []
        for month, avg_score, students_assessed in query:
            result.append({
                "month": month,
                "average_score": round(avg_score, 2) if avg_score else 0,
                "students_assessed": students_assessed or 0
            })
        
        return result
    except Exception as e:
        logger.error(f"Error getting score trends: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve score trends"
        )

@router.get("/grade-levels", response_model=List[dict], summary="Get grade level statistics")
async def get_grade_level_stats(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
) -> List[dict]:
    """Get statistics by grade level"""
    try:
        query = db.query(
            Student.grade_level,
            func.count(Student.student_id.distinct()).label('total_students'),
            func.avg(Score.score).label('avg_score'),
            func.avg(Attendance.attendance_rate).label('avg_attendance')
        ).join(Score, Student.student_id == Score.student_id).join(
            Attendance, Student.student_id == Attendance.student_id
        ).group_by(Student.grade_level).order_by(Student.grade_level).all()
        
        result = []
        for grade_level, total_students, avg_score, avg_attendance in query:
            result.append({
                "grade_level": grade_level,
                "total_students": total_students or 0,
                "avg_score": round(avg_score, 2) if avg_score else 0,
                "avg_attendance": round(avg_attendance, 2) if avg_attendance else 0
            })
        
        return result
    except Exception as e:
        logger.error(f"Error getting grade level statistics: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve grade level statistics"
        )

@router.get("/data-transformation", response_model=dict, summary="Get data transformation summary")
async def get_data_transformation_summary(
    current_user: dict = Depends(get_current_user)
) -> dict:
    """Get summary of the preprocessing and transformation pipeline"""
    try:
        if settings.PROCESSED_DATA_FILE.exists():
            df = pd.read_csv(settings.PROCESSED_DATA_FILE)
        else:
            preprocessor = DataPreprocessor(str(settings.RAW_DATA_FILE))
            df = preprocessor.preprocess()

        category_counts = {
            "performance_category": df['performance_category'].value_counts(dropna=False).to_dict() if 'performance_category' in df.columns else {},
            "gpa_category": df['gpa_category'].value_counts(dropna=False).to_dict() if 'gpa_category' in df.columns else {}
        }

        return {
            "total_records": len(df),
            "total_columns": len(df.columns),
            "missing_values": df.isnull().sum().to_dict(),
            "performance_category_counts": category_counts['performance_category'],
            "gpa_category_counts": category_counts['gpa_category']
        }
    except Exception as e:
        logger.error(f"Error getting data transformation summary: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve data transformation summary"
        )

@router.get("/ml-clustering", response_model=dict, summary="Get ML clustering results")
async def get_ml_clustering(
    current_user: dict = Depends(get_current_user)
) -> dict:
    """Get ML clustering and prediction summary"""
    try:
        if settings.PROCESSED_DATA_FILE.exists():
            df = pd.read_csv(settings.PROCESSED_DATA_FILE)
        else:
            preprocessor = DataPreprocessor(str(settings.RAW_DATA_FILE))
            df = preprocessor.preprocess()

        analytics = AdvancedAnalytics(df)
        cluster_analysis = analytics.identify_learning_patterns()
        prediction_summary = analytics.predict_student_success()

        return {
            "cluster_analysis": cluster_analysis,
            "prediction_summary": prediction_summary
        }
    except Exception as e:
        logger.error(f"Error getting ML clustering results: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve ML clustering results"
        )

@router.get("/search-students", response_model=List[dict], summary="Search students")
async def search_students(
    q: str = Query(..., min_length=2, description="Search query (name or student ID)"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
) -> List[dict]:
    """Search students by name or student ID"""
    try:
        query_pattern = f"%{q}%"
        
        results = db.query(
            Student.student_id,
            Student.name,
            Student.grade_level,
            Student.performance_category
        ).filter(
            (Student.name.ilike(query_pattern)) | 
            (cast(Student.student_id, String) == q)
        ).limit(20).all()
        
        result = []
        for student_id, name, grade_level, perf_category in results:
            result.append({
                "student_id": student_id,
                "name": name,
                "grade_level": grade_level,
                "performance_category": perf_category
            })
        
        return result
    except Exception as e:
        logger.error(f"Error searching students: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to search students"
        )
