"""Health endpoint: liveness + database check."""

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db

router = APIRouter(prefix="/api", tags=["health"])


@router.get("/health")
def health(db: Session = Depends(get_db)) -> dict:
    try:
        db.execute(text("SELECT 1"))
        database = "ok"
    except Exception:  # noqa: BLE001 — any DB failure means unhealthy
        database = "error"
    status = "ok" if database == "ok" else "degraded"
    return {"status": status, "database": database, "version": settings.app_version}
