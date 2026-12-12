from typing import Any, Literal

from pydantic import BaseModel, Field


class TaskCreate(BaseModel):
    objective: str = Field(min_length=5, max_length=500)
    action: Literal["uppercase_text"]
    payload: dict[str, Any]


class TaskRecord(BaseModel):
    id: str
    objective: str
    action: str
    payload: dict[str, Any]
    status: Literal["queued", "running", "succeeded", "failed"]
    result: dict[str, Any] | None = None
    verification: dict[str, Any] | None = None
    created_at: str
    updated_at: str
