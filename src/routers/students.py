"""
Students API Router
Endpoints for managing student records
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from typing import List
import logging
import pandas as pd
import csv
from io import StringIO

from database.connection import get_db
from database.models import Student, Score, Attendance
from schemas.responses import (
    StudentResponse, StudentCreate, StudentUpdate, 
    PaginationParams, PaginatedResponse
)
from routers.auth import get_current_user
from config import settings
from utils.cache import cache_invalidate

logger = logging.getLogger(__name__)

router = APIRouter()

@router.get("/", response_model=PaginatedResponse, summary="List all students")
async def list_students(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
) -> PaginatedResponse:
    """
    Get paginated list of all students
    
    **Parameters:**
    - skip: Number of records to skip
    - limit: Number of records to return (max 100)
    """
    try:
        # Get total count
        total = db.query(func.count(Student.student_id)).scalar()
        
        # Get paginated students
        students = db.query(Student).offset(skip).limit(limit).all()
        
        return PaginatedResponse(
            total=total,
            skip=skip,
            limit=limit,
            items=[StudentResponse.model_validate(s).model_dump() for s in students]
        )
    except Exception as e:
        logger.error(f"Error listing students: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve students"
        )

@router.get("/{student_id}", response_model=StudentResponse, summary="Get student by ID")
async def get_student(
    student_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
) -> StudentResponse:
    """Get detailed information about a specific student"""
    try:
        student = db.query(Student).filter(
            Student.student_id == student_id
        ).first()
        
        if not student:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Student {student_id} not found"
            )
        
        return StudentResponse.model_validate(student)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving student: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve student"
        )

@router.post("/", response_model=StudentResponse, status_code=status.HTTP_201_CREATED, summary="Create student")
async def create_student(
    student: StudentCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
) -> StudentResponse:
    """Create a new student record"""
    try:
        db_student = Student(**student.model_dump())
        db.add(db_student)
        db.commit()
        db.refresh(db_student)
        cache_invalidate(prefix="analytics")
        cache_invalidate(prefix="performance")
        
        logger.info(f"Student created: {db_student.student_id}")
        
        return StudentResponse.model_validate(db_student)
    except Exception as e:
        db.rollback()
        logger.error(f"Error creating student: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create student"
        )

@router.put("/{student_id}", response_model=StudentResponse, summary="Update student")
async def update_student(
    student_id: int,
    student_update: StudentUpdate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
) -> StudentResponse:
    """Update an existing student record"""
    try:
        db_student = db.query(Student).filter(
            Student.student_id == student_id
        ).first()
        
        if not db_student:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Student {student_id} not found"
            )
        
        # Update only provided fields
        update_data = student_update.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_student, field, value)
        
        db.add(db_student)
        db.commit()
        db.refresh(db_student)
        cache_invalidate(prefix="analytics")
        cache_invalidate(prefix="performance")
        
        logger.info(f"Student updated: {student_id}")
        
        return StudentResponse.model_validate(db_student)
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"Error updating student: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update student"
        )

@router.delete("/{student_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete student")
async def delete_student(
    student_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
) -> None:
    """Delete a student record"""
    try:
        db_student = db.query(Student).filter(
            Student.student_id == student_id
        ).first()
        
        if not db_student:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Student {student_id} not found"
            )
        
        db.delete(db_student)
        db.commit()
        cache_invalidate(prefix="analytics")
        cache_invalidate(prefix="performance")
        
        logger.info(f"Student deleted: {student_id}")
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"Error deleting student: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete student"
        )

@router.get("/{student_id}/scores", response_model=List[dict], summary="Get student scores")
async def get_student_scores(
    student_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
) -> List[dict]:
    """Get all scores for a specific student"""
    try:
        scores = db.query(Score).filter(
            Score.student_id == student_id
        ).all()
        
        if not scores:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"No scores found for student {student_id}"
            )
        
        return [
            {
                "score_id": s.score_id,
                "subject_id": s.subject_id,
                "score": s.score,
                "date": s.date,
                "month": s.month,
                "year": s.year
            }
            for s in scores
        ]
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving scores: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve scores"
        )

@router.get("/{student_id}/attendance", response_model=List[dict], summary="Get student attendance")
async def get_student_attendance(
    student_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
) -> List[dict]:
    """Get all attendance records for a specific student"""
    try:
        attendance = db.query(Attendance).filter(
            Attendance.student_id == student_id
        ).all()
        
        if not attendance:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"No attendance records found for student {student_id}"
            )
        
        return [
            {
                "attendance_id": a.attendance_id,
                "student_id": a.student_id,
                "attendance_rate": a.attendance_rate,
                "class_participation": a.class_participation,
                "assignment_completion_rate": a.assignment_completion_rate,
                "library_visits_per_month": a.library_visits_per_month,
                "date": a.date,
                "month": a.month,
                "year": a.year
            }
            for a in attendance
        ]
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving attendance: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve attendance"
        )

@router.get("/export/csv", summary="Export students as CSV")
async def export_students_csv(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Export all student data as CSV file"""
    try:
        # Ensure reports directory exists
        settings.REPORTS_DIR.mkdir(parents=True, exist_ok=True)
        
        # Query students with their average scores
        students = db.query(
            Student.student_id,
            Student.name,
            Student.age,
            Student.grade_level,
            Student.performance_category,
            func.avg(Score.score).label('avg_score')
        ).join(Score, Student.student_id == Score.student_id, isouter=True).group_by(
            Student.student_id
        ).all()
        
        if not students:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No students found for export"
            )
        
        # Create CSV content
        output = StringIO()
        writer = csv.writer(output)
        
        # Write header
        writer.writerow(['student_id', 'name', 'age', 'grade_level', 'performance_category', 'average_score'])
        
        # Write data rows
        for student_id, name, age, grade_level, perf_category, avg_score in students:
            writer.writerow([
                student_id,
                name,
                age,
                grade_level,
                perf_category,
                round(avg_score, 2) if avg_score else 0
            ])
        
        # Save to file
        export_path = settings.REPORTS_DIR / "students_export.csv"
        with open(export_path, 'w', newline='') as f:
            f.write(output.getvalue())
        
        logger.info(f"Students exported to {export_path}")
        
        return FileResponse(
            path=export_path,
            filename="students.csv",
            media_type="text/csv"
        )
    except Exception as e:
        logger.error(f"Error exporting students: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to export students"
        )
