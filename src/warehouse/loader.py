"""Load curated warehouse facts from the operational database."""

from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime

from database.models import Student, Score, Attendance, Subject
from warehouse.models import Base as WarehouseBase, WarehouseStudentFact, WarehouseSubjectFact


class WarehouseLoader:
    """Populate warehouse tables with aggregate analytics facts."""

    def __init__(self, db: Session):
        self.db = db

    def build(self) -> dict:
        """Refresh warehouse tables and return a summary."""
        WarehouseBase.metadata.create_all(bind=self.db.get_bind())
        self._load_student_facts()
        self._load_subject_facts()
        self.db.commit()
        return {
            "students_loaded": self.db.query(WarehouseStudentFact).count(),
            "subjects_loaded": self.db.query(WarehouseSubjectFact).count(),
            "loaded_at": datetime.utcnow().isoformat(),
        }

    def _load_student_facts(self) -> None:
        self.db.query(WarehouseStudentFact).delete()
        student_rows = (
            self.db.query(
                Student.student_id,
                Student.name,
                Student.grade_level,
                Student.performance_category,
                Student.gpa_category,
                func.avg(Score.score).label("average_score"),
                func.avg(Attendance.attendance_rate).label("attendance_rate"),
            )
            .outerjoin(Score, Score.student_id == Student.student_id)
            .outerjoin(Attendance, Attendance.student_id == Student.student_id)
            .group_by(
                Student.student_id,
                Student.name,
                Student.grade_level,
                Student.performance_category,
                Student.gpa_category,
            )
            .all()
        )

        for row in student_rows:
            self.db.add(
                WarehouseStudentFact(
                    student_id=row.student_id,
                    name=row.name,
                    grade_level=row.grade_level,
                    performance_category=row.performance_category,
                    gpa_category=row.gpa_category,
                    average_score=round(row.average_score, 2) if row.average_score is not None else 0.0,
                    attendance_rate=round(row.attendance_rate, 2) if row.attendance_rate is not None else 0.0,
                )
            )

    def _load_subject_facts(self) -> None:
        self.db.query(WarehouseSubjectFact).delete()
        subject_rows = (
            self.db.query(
                Subject.subject_id,
                Subject.subject_name,
                func.avg(Score.score).label("average_score"),
                func.count(Score.score_id).label("assessment_count"),
            )
            .join(Score, Score.subject_id == Subject.subject_id)
            .group_by(Subject.subject_id, Subject.subject_name)
            .all()
        )

        for row in subject_rows:
            self.db.add(
                WarehouseSubjectFact(
                    subject_id=row.subject_id,
                    subject_name=row.subject_name,
                    average_score=round(row.average_score, 2) if row.average_score is not None else 0.0,
                    assessment_count=int(row.assessment_count or 0),
                )
            )
