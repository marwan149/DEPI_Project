"""
Analytics API Router
Advanced analytics and insights endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, desc
from typing import List
import logging

from database.connection import get_db
from database.models import Student, Score, Attendance, Subject
from schemas.responses import (
    TopPerformerResponse, AtRiskStudentResponse, TrendAnalysisResponse,
    SubjectPerformanceResponse, PerformanceDistributionResponse
)
from routers.auth import get_current_user

logger = logging.getLogger(__name__)

router = APIRouter()

@router.get("/top-performers", response_model=List[dict], summary="Get top performers")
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
