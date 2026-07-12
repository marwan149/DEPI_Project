"""Robust student data ETL pipeline for CLI and Airflow usage."""

from __future__ import annotations

import json
import shutil
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional

from fastapi.testclient import TestClient

import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SRC_ROOT = PROJECT_ROOT / "src"
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from data_processing.preprocessor import DataPreprocessor
from database.db_init import StudentDatabase
from database.models import Attendance, PerformanceSummary, Score, Student
from utils.paths import PathManager
from warehouse.loader import WarehouseLoader
from warehouse.models import Base as WarehouseBase
from analytics.advanced_analytics import AdvancedAnalytics
from backend.main import app as fastapi_app


def _create_sqlalchemy_session(db_path: Path):
    db_uri = f"sqlite:///{db_path.resolve().as_posix()}"
    engine = create_engine(db_uri, echo=False, connect_args={"check_same_thread": False})
    Session = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    return Session()


def _normalize_date(value: Any) -> pd.Timestamp:
    parsed = pd.to_datetime(value, errors="coerce")
    if pd.isna(parsed):
        return pd.Timestamp(datetime.now().date())
    return parsed


def _load_processed_csv_into_db(processed_csv_path: Path, db_path: Path) -> Dict[str, int]:
    session = _create_sqlalchemy_session(db_path)
    try:
        inserted_student_ids = set()
        summary_by_student = {}
        score_rows = []
        attendance_rows = []
        student_objects = []

        for chunk_index, chunk in enumerate(pd.read_csv(processed_csv_path, chunksize=5000), start=1):
            chunk_student_objects = []
            chunk_score_rows = []
            chunk_attendance_rows = []

            for _, row in chunk.iterrows():
                student_id = int(row["Student_id"])
                if student_id not in inserted_student_ids:
                    chunk_student_objects.append(
                        Student(
                            student_id=student_id,
                            name=row.get("name"),
                            age=int(row["age"]) if pd.notna(row.get("age")) else None,
                            grade_level=int(row["grade_level"]) if pd.notna(row.get("grade_level")) else None,
                            socioeconomic_status=row.get("socioeconomic_status"),
                            study_hours_per_week=float(row["study_hours_per_week"]) if pd.notna(row.get("study_hours_per_week")) else None,
                            extracurricular_activities=int(row["extracurricular_activities"]) if pd.notna(row.get("extracurricular_activities")) else None,
                            performance_category=row.get("performance_category"),
                            gpa_category=row.get("gpa_category"),
                        )
                    )
                    inserted_student_ids.add(student_id)

                date = _normalize_date(row.get("date"))
                month = date.strftime("%Y-%m")
                year = date.year
                date_value = date.date()

                for subject_col, subject_id in {
                    "Math_score": 1,
                    "Physics_score": 2,
                    "Chemistry_score": 3,
                    "Biology_score": 4,
                    "English_score": 5,
                    "CS_score": 6,
                }.items():
                    if pd.notna(row.get(subject_col)):
                        chunk_score_rows.append(
                            {
                                "student_id": student_id,
                                "subject_id": subject_id,
                                "score": float(row[subject_col]),
                                "date": date_value,
                                "month": month,
                                "year": year,
                            }
                        )

                chunk_attendance_rows.append(
                    {
                        "student_id": student_id,
                        "attendance_rate": float(row["attendance"]) if pd.notna(row.get("attendance")) else None,
                        "class_participation": float(row["class_participation"]) if pd.notna(row.get("class_participation")) else None,
                        "assignment_completion_rate": float(row["assignment_completion_rate"]) if pd.notna(row.get("assignment_completion_rate")) else None,
                        "library_visits_per_month": int(row["library_visits_per_month"]) if pd.notna(row.get("library_visits_per_month")) else None,
                        "date": date_value,
                        "month": month,
                        "year": year,
                    }
                )

                summary_by_student[student_id] = {
                    "student_id": student_id,
                    "average_score": float(row["average_score"]) if pd.notna(row.get("average_score")) else None,
                    "gpa": float(row["GPA"]) if pd.notna(row.get("GPA")) else None,
                    "performance_level": row.get("performance_category"),
                    "month": month,
                    "year": year,
                }

            if chunk_student_objects:
                session.add_all(chunk_student_objects)
            if chunk_score_rows:
                score_rows.extend(chunk_score_rows)
            if chunk_attendance_rows:
                attendance_rows.extend(chunk_attendance_rows)
            session.commit()

        if score_rows:
            session.bulk_insert_mappings(Score, score_rows)
        if attendance_rows:
            session.bulk_insert_mappings(Attendance, attendance_rows)
        if summary_by_student:
            session.bulk_insert_mappings(PerformanceSummary, list(summary_by_student.values()))
        session.commit()

        return {
            "students": len(inserted_student_ids),
            "scores": len(score_rows),
            "attendance": len(attendance_rows),
        }
    finally:
        session.close()


def run_student_pipeline(
    raw_csv_path: Optional[Path | str] = None,
    processed_csv_path: Optional[Path | str] = None,
    db_path: Optional[Path | str] = None,
    build_warehouse: bool = True,
    backup_existing_db: bool = True,
) -> Dict[str, Any]:
    """Run preprocessing, database load, and optional warehouse refresh."""
    raw_csv_path = Path(raw_csv_path or PathManager.raw_data() / "student_bigdata.csv")
    processed_csv_path = Path(processed_csv_path or PathManager.processed_data() / "student_bigdata_processed.csv")
    db_path = Path(db_path or PathManager.database() / "student_performance.db")

    processed_csv_path.parent.mkdir(parents=True, exist_ok=True)
    db_path.parent.mkdir(parents=True, exist_ok=True)

    if backup_existing_db and db_path.exists():
        backup_path = db_path.with_suffix(db_path.suffix + ".bak")
        shutil.copy2(db_path, backup_path)

    if not raw_csv_path.exists():
        raise FileNotFoundError(f"Raw data file not found: {raw_csv_path}")

    preprocessor = DataPreprocessor(str(raw_csv_path))
    preprocessor.load_data()
    preprocessor.handle_missing_values()
    preprocessor.remove_duplicates()
    preprocessor.validate_data_types()
    preprocessor.normalize_scores()
    preprocessor.ensure_data_quality()
    preprocessor.save_processed_data(str(processed_csv_path))

    db = StudentDatabase(str(db_path))
    db.connect()
    db.create_schema()
    db.insert_subjects()
    db.create_indexes()
    db.close()

    stats = _load_processed_csv_into_db(processed_csv_path, db_path)

    if build_warehouse:
        engine = create_engine(f"sqlite:///{db_path.resolve().as_posix()}", echo=False, connect_args={"check_same_thread": False})
        Session = sessionmaker(bind=engine, autocommit=False, autoflush=False)
        warehouse_session = Session()
        try:
            WarehouseBase.metadata.create_all(bind=engine)
            WarehouseLoader(warehouse_session).build()
        finally:
            warehouse_session.close()
            engine.dispose()

    final_stats = StudentDatabase(str(db_path))
    final_stats.connect()
    try:
        final_stats_stats = final_stats.get_statistics()
    finally:
        final_stats.close()

    analytics_result = {}
    try:
        processed_df = pd.read_csv(processed_csv_path)
        analytics = AdvancedAnalytics(processed_df)
        analytics_result = {
            "clustering": analytics.identify_learning_patterns(),
            "prediction": analytics.predict_student_success(),
            "correlation": analytics.correlation_analysis(),
        }
    except Exception as exc:  # pragma: no cover - defensive
        analytics_result = {"error": str(exc)}

    app_health = {}
    try:
        frontend_dir = PROJECT_ROOT / "src" / "frontend"
        frontend_index = frontend_dir / "index.html"
        frontend_dashboard_js = frontend_dir / "dashboard.js"
        client = TestClient(fastapi_app)
        health_response = client.get("/api/v1/health")
        root_response = client.get("/", follow_redirects=False)
        login_response = client.post(
            "/api/v1/auth/login",
            json={"username": "demo", "password": "demo"},
        )
        token = login_response.json().get("access_token") if login_response.status_code == 200 else None
        auth_headers = {"Authorization": f"Bearer {token}"} if token else {}
        dashboard_response = client.get("/api/v1/dashboard/statistics", headers=auth_headers)
        students_response = client.get("/api/v1/students/", headers=auth_headers)
        analytics_response = client.get("/api/v1/analytics/top-performers", headers=auth_headers)
        warehouse_response = client.get("/api/v1/warehouse/overview", headers=auth_headers)

        app_health = {
            "app_title": fastapi_app.title,
            "routes": len(fastapi_app.routes),
            "root_path": fastapi_app.root_path,
            "frontend": {
                "index_exists": frontend_index.exists(),
                "dashboard_js_exists": frontend_dashboard_js.exists(),
                "frontend_dir_exists": frontend_dir.exists(),
                "index_served": client.get("/frontend/index.html").status_code == 200,
                "dashboard_js_served": client.get("/frontend/dashboard.js").status_code == 200,
            },
            "api": {
                "health_status": health_response.status_code,
                "root_status": root_response.status_code,
                "login_status": login_response.status_code,
                "dashboard_status": dashboard_response.status_code,
                "students_status": students_response.status_code,
                "analytics_status": analytics_response.status_code,
                "warehouse_status": warehouse_response.status_code,
            },
        }
    except Exception as exc:  # pragma: no cover - defensive
        app_health = {"error": str(exc)}

    result = {
        "status": "success",
        "raw_csv": str(raw_csv_path),
        "processed_csv": str(processed_csv_path),
        "db_path": str(db_path),
        "rows_loaded": stats["students"],
        "stats": final_stats_stats,
        "analytics": analytics_result,
        "application": app_health,
        "loaded_at": datetime.utcnow().isoformat(),
    }

    report_path = PROJECT_ROOT / "reports" / "pipeline_report.json"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    with report_path.open("w", encoding="utf-8") as report_file:
        json.dump(result, report_file, indent=2, default=str)

    return result
