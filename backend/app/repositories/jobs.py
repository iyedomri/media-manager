"""Repository: job queries — always scoped to the owning user."""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.processing_job import ProcessingJob


def get_job_for_user(db: Session, *, job_id: str, user_id: int) -> ProcessingJob | None:
    return db.scalar(
        select(ProcessingJob).where(
            ProcessingJob.id == job_id, ProcessingJob.user_id == user_id
        )
    )


def list_jobs_for_user(
    db: Session, *, user_id: int, limit: int = 50, offset: int = 0
) -> tuple[list[ProcessingJob], int]:
    total = db.scalar(
        select(func.count()).select_from(ProcessingJob).where(
            ProcessingJob.user_id == user_id
        )
    ) or 0
    jobs = list(
        db.scalars(
            select(ProcessingJob)
            .where(ProcessingJob.user_id == user_id)
            .order_by(ProcessingJob.created_at.desc(), ProcessingJob.id)
            .limit(limit)
            .offset(offset)
        )
    )
    return jobs, total
