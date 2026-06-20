"""
Pydantic schemas for request/response validation
"""

from pydantic import BaseModel, EmailStr, Field, ConfigDict
from datetime import datetime, date
from typing import Optional, List

# ============ Response Schemas ============

class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    message: str
    version: str

class StudentBase(BaseModel):
    """Base student schema"""
    name: str = Field(..., min_length=1, max_length=255)
    age: Optional[int] = None
    grade_level: Optional[int] = None
    socioeconomic_status: Optional[str] = None
    study_hours_per_week: Optional[float] = 0
    extracurricular_activities: Optional[int] = 0

class StudentCreate(StudentBase):
    """Student creation schema"""
    pass

class StudentUpdate(BaseModel):
    """Student update schema"""
    name: Optional[str] = None
    age: Optional[int] = None
    grade_level: Optional[int] = None
    study_hours_per_week: Optional[float] = None
    extracurricular_activities: Optional[int] = None

class StudentResponse(StudentBase):
    """Student response schema"""
    student_id: int
    performance_category: Optional[str] = None
    gpa_category: Optional[str] = None
    created_date: datetime
    updated_date: datetime
    
    model_config = ConfigDict(from_attributes=True)

class ScoreBase(BaseModel):
    """Base score schema"""
    student_id: int
    subject_id: int
    score: float = Field(..., ge=0, le=100)
    date: date

class ScoreCreate(ScoreBase):
    """Score creation schema"""
    pass

class ScoreResponse(ScoreBase):
    """Score response schema"""
    score_id: int
    month: Optional[str] = None
    year: Optional[int] = None
    created_date: datetime
    
    model_config = ConfigDict(from_attributes=True)

class AttendanceBase(BaseModel):
    """Base attendance schema"""
    student_id: int
    attendance_rate: float = Field(..., ge=0, le=100)
    class_participation: Optional[float] = None
    assignment_completion_rate: Optional[float] = None
    library_visits_per_month: Optional[int] = None
    date: date

class AttendanceCreate(AttendanceBase):
    """Attendance creation schema"""
    pass

class AttendanceResponse(AttendanceBase):
    """Attendance response schema"""
    attendance_id: int
    month: Optional[str] = None
    year: Optional[int] = None
    created_date: datetime
    
    model_config = ConfigDict(from_attributes=True)

class SubjectBase(BaseModel):
    """Base subject schema"""
    subject_name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = None

class SubjectCreate(SubjectBase):
    """Subject creation schema"""
    pass

class SubjectResponse(SubjectBase):
    """Subject response schema"""
    subject_id: int
    created_date: datetime
    
    model_config = ConfigDict(from_attributes=True)

# ============ Analytics Schemas ============

class StatisticsResponse(BaseModel):
    """Overall statistics response"""
    total_students: int
    total_scores: int
    total_subjects: int
    total_attendance_records: int
    average_score: float
    average_gpa: float
    average_attendance: float

class TopPerformerResponse(BaseModel):
    """Top performer response"""
    student_id: int
    name: str
    average_score: float
    gpa: float
    rank: int
    
    model_config = ConfigDict(from_attributes=True)

class AtRiskStudentResponse(BaseModel):
    """At-risk student response"""
    student_id: int
    name: str
    average_score: float
    gpa: float
    attendance_rate: float
    risk_level: str
    
    model_config = ConfigDict(from_attributes=True)

class TrendAnalysisResponse(BaseModel):
    """Trend analysis response"""
    month: str
    average_score: float
    attendance_rate: float
    student_count: int
    
    model_config = ConfigDict(from_attributes=True)

class SubjectPerformanceResponse(BaseModel):
    """Subject performance response"""
    subject_name: str
    average_score: float
    highest_score: float
    lowest_score: float
    student_count: int

class PerformanceDistributionResponse(BaseModel):
    """Performance distribution response"""
    excellent: int  # 80-100
    good: int       # 60-79
    average: int    # 40-59
    poor: int       # Below 40

# ============ Authentication Schemas ============

class TokenResponse(BaseModel):
    """Token response schema"""
    access_token: str
    token_type: str
    expires_in: int

class LoginRequest(BaseModel):
    """Login request schema"""
    username: str
    password: str

# ============ Pagination Schema ============

class PaginationParams(BaseModel):
    """Pagination parameters"""
    skip: int = Field(0, ge=0)
    limit: int = Field(10, ge=1, le=100)

class PaginatedResponse(BaseModel):
    """Paginated response wrapper"""
    total: int
    skip: int
    limit: int
    items: List[dict]
