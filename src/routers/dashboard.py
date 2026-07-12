"""
Dashboard API Router
Dashboard statistics and overview endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta
import logging

from database.connection import get_db
from database.models import Student, Score, Attendance, Subject, PerformanceSummary
from routers.auth import get_current_user

logger = logging.getLogger(__name__)

router = APIRouter()

@router.get("/statistics", response_model=dict, summary="Get dashboard statistics")
async def get_statistics(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
) -> dict:
    """
    Get overall statistics for dashboard
    """
    try:
        student_count = db.query(func.count(Student.student_id)).scalar()
        score_count = db.query(func.count(Score.score_id)).scalar()
        subject_count = db.query(func.count(Subject.subject_id)).scalar()
        attendance_count = db.query(func.count(Attendance.attendance_id)).scalar()
        
        avg_score = db.query(func.avg(Score.score)).scalar()
        avg_attendance = db.query(func.avg(Attendance.attendance_rate)).scalar()
        avg_gpa = db.query(func.avg(PerformanceSummary.gpa)).scalar()
        
        return {
            "total_students": student_count or 0,
            "total_scores": score_count or 0,
            "total_subjects": subject_count or 0,
            "total_attendance_records": attendance_count or 0,
            "average_score": round(avg_score, 2) if avg_score else 0,
            "average_attendance": round(avg_attendance, 2) if avg_attendance else 0,
            "average_gpa": round(avg_gpa, 2) if avg_gpa else 0,
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"Error getting statistics: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve statistics"
        )

@router.get("/recent-activity", response_model=dict, summary="Get recent activity")
async def get_recent_activity(
    days: int = 7,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
) -> dict:
    """
    Get recent activity from the last N days
    """
    try:
        cutoff_date = datetime.utcnow().date() - timedelta(days=days)
        
        recent_scores = db.query(func.count(Score.score_id)).filter(
            Score.date >= cutoff_date
        ).scalar()
        
        recent_attendance = db.query(func.count(Attendance.attendance_id)).filter(
            Attendance.date >= cutoff_date
        ).scalar()
        
        return {
            "period_days": days,
            "recent_scores": recent_scores or 0,
            "recent_attendance_records": recent_attendance or 0,
            "cutoff_date": str(cutoff_date)
        }
    except Exception as e:
        logger.error(f"Error getting recent activity: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve recent activity"
        )

@router.get("/class-statistics", response_model=dict, summary="Get class statistics")
async def get_class_statistics(
    grade_level: int = None,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
) -> dict:
    """
    Get statistics for a specific grade level
    """
    try:
        query = db.query(Student)
        if grade_level:
            query = query.filter(Student.grade_level == grade_level)
        
        students_in_class = query.count()
        
        avg_score_in_class = db.query(func.avg(Score.score)).select_from(
            Student
        ).join(Score, Student.student_id == Score.student_id).filter(
            Student.grade_level == grade_level
        ).scalar() if grade_level else db.query(func.avg(Score.score)).scalar()
        
        return {
            "grade_level": grade_level,
            "total_students": students_in_class,
            "average_score": round(avg_score_in_class, 2) if avg_score_in_class else 0
        }
    except Exception as e:
        logger.error(f"Error getting class statistics: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve class statistics"
        )
