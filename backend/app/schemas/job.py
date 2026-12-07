"""Job schemas."""

from datetime import datetime

from pydantic import BaseModel


class JobOut(BaseModel):
    id: str
    type: str
    status: str
    progress: float
    error: str | None
    attempt_count: int
    max_attempts: int
    created_at: datetime
    started_at: datetime | None
    completed_at: datetime | None

    model_config = {"from_attributes": True}


class JobPage(BaseModel):
    items: list[JobOut]
    total: int
    limit: int
    offset: int
