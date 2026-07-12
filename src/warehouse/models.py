"""Warehouse models for curated analytics facts."""

from sqlalchemy import Column, Integer, String, Float, Date, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime

from database.connection import Base


class WarehouseStudentFact(Base):
    """Curated student-level fact table for warehouse-style analytics."""
    __tablename__ = "warehouse_student_facts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(Integer, nullable=False, unique=True)
    name = Column(String(255), nullable=False)
    grade_level = Column(Integer)
    performance_category = Column(String(50))
    gpa_category = Column(String(50))
    average_score = Column(Float)
    attendance_rate = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)


class WarehouseSubjectFact(Base):
    """Curated subject-level fact table for warehouse-style analytics."""
    __tablename__ = "warehouse_subject_facts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    subject_id = Column(Integer, nullable=False, unique=True)
    subject_name = Column(String(100), nullable=False)
    average_score = Column(Float)
    assessment_count = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)
