"""Warehouse API endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func

from database.connection import get_db
from routers.auth import get_current_user
from warehouse.loader import WarehouseLoader
from warehouse.models import WarehouseStudentFact, WarehouseSubjectFact

router = APIRouter()


@router.get("/overview", summary="Get warehouse overview")
async def warehouse_overview(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    """Expose curated warehouse aggregates for dashboards."""
    try:
        loader = WarehouseLoader(db)
        summary = loader.build()
        student_count = db.query(func.count(WarehouseStudentFact.id)).scalar() or 0
        subject_count = db.query(func.count(WarehouseSubjectFact.id)).scalar() or 0
        average_score = db.query(func.avg(WarehouseStudentFact.average_score)).scalar() or 0.0
        return {
            "total_students": student_count,
            "total_subjects": subject_count,
            "average_score": round(float(average_score), 2),
            "warehouse_loaded": summary,
        }
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Warehouse overview failed: {exc}",
        )
