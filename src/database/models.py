"""
SQLAlchemy ORM Models
"""

from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Index, Date
from sqlalchemy.orm import relationship
from datetime import datetime
from database.connection import Base

class Student(Base):
    """Student model"""
    __tablename__ = "students"
    
    student_id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    age = Column(Integer)
    grade_level = Column(Integer)
    socioeconomic_status = Column(String(50))
    study_hours_per_week = Column(Float, default=0)
    extracurricular_activities = Column(Integer, default=0)
    performance_category = Column(String(50))
    gpa_category = Column(String(50))
    created_date = Column(DateTime, default=datetime.utcnow)
    updated_date = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    scores = relationship("Score", back_populates="student", cascade="all, delete-orphan")
    attendance = relationship("Attendance", back_populates="student", cascade="all, delete-orphan")
    
    __table_args__ = (
        Index('idx_student_name', 'name'),
        Index('idx_student_performance', 'performance_category'),
    )

class Subject(Base):
    """Subject model"""
    __tablename__ = "subjects"
    
    subject_id = Column(Integer, primary_key=True, index=True)
    subject_name = Column(String(100), unique=True, nullable=False, index=True)
    description = Column(String(500))
    created_date = Column(DateTime, default=datetime.utcnow)
    
    scores = relationship("Score", back_populates="subject", cascade="all, delete-orphan")

class Score(Base):
    """Academic scores model"""
    __tablename__ = "scores"
    
    score_id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.student_id"), nullable=False, index=True)
    subject_id = Column(Integer, ForeignKey("subjects.subject_id"), nullable=False, index=True)
    score = Column(Float, nullable=False)
    date = Column(Date, nullable=False)
    month = Column(String(20))
    year = Column(Integer)
    created_date = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    student = relationship("Student", back_populates="scores")
    subject = relationship("Subject", back_populates="scores")
    
    __table_args__ = (
        Index('idx_score_student', 'student_id'),
        Index('idx_score_subject', 'subject_id'),
        Index('idx_score_student_subject', 'student_id', 'subject_id'),
        Index('idx_score_date', 'date'),
    )

class Attendance(Base):
    """Attendance and engagement model"""
    __tablename__ = "attendance"
    
    attendance_id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.student_id"), nullable=False, index=True)
    attendance_rate = Column(Float, nullable=False)
    class_participation = Column(Float)
    assignment_completion_rate = Column(Float)
    library_visits_per_month = Column(Integer)
    date = Column(Date, nullable=False)
    month = Column(String(20))
    year = Column(Integer)
    created_date = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    student = relationship("Student", back_populates="attendance")
    
    __table_args__ = (
        Index('idx_attendance_student', 'student_id'),
        Index('idx_attendance_student_month', 'student_id', 'month'),
        Index('idx_attendance_date', 'date'),
    )

class PerformanceSummary(Base):
    """Aggregate performance metrics"""
    __tablename__ = "performance_summary"
    
    summary_id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.student_id"), nullable=False, unique=True, index=True)
    average_score = Column(Float)
    gpa = Column(Float)
    highest_score = Column(Float)
    lowest_score = Column(Float)
    attendance_rate = Column(Float)
    month = Column(String(20))
    year = Column(Integer)
    updated_date = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    __table_args__ = (
        Index('idx_performance_student_month', 'student_id', 'month'),
    )

class AuditLog(Base):
    """Audit log for tracking changes"""
    __tablename__ = "audit_logs"
    
    log_id = Column(Integer, primary_key=True, index=True)
    action = Column(String(255), nullable=False)
    entity_type = Column(String(100))
    entity_id = Column(Integer)
    user_id = Column(String(255))
    details = Column(String(1000))
    created_date = Column(DateTime, default=datetime.utcnow, index=True)
    
    __table_args__ = (
        Index('idx_audit_date', 'created_date'),
    )
