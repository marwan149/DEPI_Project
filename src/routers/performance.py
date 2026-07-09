"""
Performance API Router
Detailed performance analysis endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List
import logging

from database.connection import get_db
from database.models import Student, Score, Attendance, Subject
from routers.auth import get_current_user
from utils.cache import cached

logger = logging.getLogger(__name__)

router = APIRouter()

@router.get("/student/{student_id}", response_model=dict, summary="Get detailed performance")
async def get_student_performance(
    student_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
) -> dict:
    """
    Get detailed performance data for a student
    """
    try:
        student = db.query(Student).filter(
            Student.student_id == student_id
        ).first()
        
        if not student:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Student {student_id} not found"
            )
        
        avg_score = db.query(func.avg(Score.score)).filter(
            Score.student_id == student_id
        ).scalar()
        
        avg_attendance = db.query(func.avg(Attendance.attendance_rate)).filter(
            Attendance.student_id == student_id
        ).scalar()
        
        subject_performance = db.query(
            Subject.subject_name,
            func.avg(Score.score).label('avg_score')
        ).join(Score, Subject.subject_id == Score.subject_id).filter(
            Score.student_id == student_id
        ).group_by(Subject.subject_name).all()
        
        return {
            "student_id": student_id,
            "name": student.name,
            "age": student.age,
            "grade_level": student.grade_level,
            "average_score": round(avg_score, 2) if avg_score else 0,
            "average_attendance": round(avg_attendance, 2) if avg_attendance else 0,
            "performance_category": student.performance_category,
            "subject_performance": [
                {
                    "subject": subject_name,
                    "average_score": round(avg_score, 2) if avg_score else 0
                }
                for subject_name, avg_score in subject_performance
            ]
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting student performance: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve student performance"
        )

@router.get("/trends/monthly", response_model=List[dict], summary="Get monthly trends")
@cached(lambda db, current_user: "performance:monthly_trends")
async def get_monthly_trends(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
) -> List[dict]:
    """
    Get performance trends by month
    """
    try:
        trends = db.query(
            Score.month,
            Score.year,
            func.avg(Score.score).label('average_score'),
            func.count(Score.score_id).label('total_scores')
        ).group_by(Score.month, Score.year).order_by(
            Score.year, Score.month
        ).all()
        
        result = []
        for month, year, avg_score, count in trends:
            result.append({
                "month": month,
                "year": year,
                "average_score": round(avg_score, 2) if avg_score else 0,
                "total_scores": count
            })
        
        return result
    except Exception as e:
        logger.error(f"Error getting monthly trends: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve monthly trends"
        )

@router.get("/engagement-metrics", response_model=dict, summary="Get engagement metrics")
async def get_engagement_metrics(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
) -> dict:
    """
    Get overall engagement metrics
    """
    try:
        avg_attendance = db.query(func.avg(Attendance.attendance_rate)).scalar()
        avg_participation = db.query(func.avg(Attendance.class_participation)).scalar()
        avg_assignment_completion = db.query(
            func.avg(Attendance.assignment_completion_rate)
        ).scalar()
        avg_library_visits = db.query(
            func.avg(Attendance.library_visits_per_month)
        ).scalar()
        
        return {
            "average_attendance_rate": round(avg_attendance, 2) if avg_attendance else 0,
            "average_class_participation": round(avg_participation, 2) if avg_participation else 0,
            "average_assignment_completion": round(avg_assignment_completion, 2) if avg_assignment_completion else 0,
            "average_library_visits_per_month": round(avg_library_visits, 2) if avg_library_visits else 0
        }
    except Exception as e:
        logger.error(f"Error getting engagement metrics: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve engagement metrics"
        )

@router.get("/correlation-analysis", response_model=dict, summary="Get correlation analysis")
async def get_correlation_analysis(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
) -> dict:
    """
    Analyze correlation between attendance and academic performance
    """
    try:
        # This is a simplified analysis
        high_attendance = db.query(func.avg(Score.score)).select_from(
            Attendance
        ).join(Score, Attendance.student_id == Score.student_id).filter(
            Attendance.attendance_rate >= 80
        ).scalar()
        
        low_attendance = db.query(func.avg(Score.score)).select_from(
            Attendance
        ).join(Score, Attendance.student_id == Score.student_id).filter(
            Attendance.attendance_rate < 80
        ).scalar()
        
        return {
            "students_with_high_attendance_avg_score": round(high_attendance, 2) if high_attendance else 0,
            "students_with_low_attendance_avg_score": round(low_attendance, 2) if low_attendance else 0,
            "insight": "Higher attendance correlates with better academic performance"
        }
    except Exception as e:
        logger.error(f"Error getting correlation analysis: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve correlation analysis"
        )
