import os
from datetime import datetime, timezone
from uuid import uuid4

import httpx
from fastapi import HTTPException

from app.modules.execution.schemas import TaskCreate


class SupabaseTaskStore:
    """Small PostgREST adapter. Uses a server-side service key; never expose it to clients."""

    def __init__(self) -> None:
        self.url = os.getenv("SUPABASE_URL", "").rstrip("/")
        self.key = os.getenv("SUPABASE_SERVICE_ROLE_KEY", "")

    def _headers(self) -> dict[str, str]:
        if not self.url or not self.key:
            raise HTTPException(status_code=503, detail="Task persistence is not configured")
        return {
            "apikey": self.key,
            "Authorization": f"Bearer {self.key}",
            "Content-Type": "application/json",
        }

    async def insert(self, record: dict) -> dict:
        async with httpx.AsyncClient(timeout=15) as client:
            response = await client.post(
                f"{self.url}/rest/v1/execution_tasks",
                headers={**self._headers(), "Prefer": "return=representation"},
                json=record,
            )
        if response.is_error:
            raise HTTPException(status_code=502, detail="Task persistence failed")
        return response.json()[0]

    async def get(self, task_id: str) -> dict:
        async with httpx.AsyncClient(timeout=15) as client:
            response = await client.get(
                f"{self.url}/rest/v1/execution_tasks",
                headers=self._headers(),
                params={"id": f"eq.{task_id}", "select": "*"},
            )
        if response.is_error:
            raise HTTPException(status_code=502, detail="Task lookup failed")
        rows = response.json()
        if not rows:
            raise HTTPException(status_code=404, detail="Task not found")
        return rows[0]

    async def update(self, task_id: str, changes: dict) -> dict:
        async with httpx.AsyncClient(timeout=15) as client:
            response = await client.patch(
                f"{self.url}/rest/v1/execution_tasks",
                headers={**self._headers(), "Prefer": "return=representation"},
                params={"id": f"eq.{task_id}"},
                json={**changes, "updated_at": datetime.now(timezone.utc).isoformat()},
            )
        if response.is_error:
            raise HTTPException(status_code=502, detail="Task update failed")
        rows = response.json()
        if not rows:
            raise HTTPException(status_code=404, detail="Task not found")
        return rows[0]


def new_task(payload: TaskCreate) -> dict:
    now = datetime.now(timezone.utc).isoformat()
    return {
        "id": str(uuid4()),
        "objective": payload.objective,
        "action": payload.action,
        "payload": payload.payload,
        "status": "queued",
        "result": None,
        "verification": None,
        "created_at": now,
        "updated_at": now,
    }


def run_allowlisted_action(task: dict) -> dict:
    if task["action"] != "uppercase_text":
        raise ValueError("Action is not allowlisted")
    text = task["payload"].get("text")
    if not isinstance(text, str) or not text.strip():
        raise ValueError("payload.text must be a non-empty string")
    return {"text": text.upper()}


def verify_result(task: dict, result: dict) -> dict:
    expected = task["payload"]["text"].upper()
    passed = result.get("text") == expected
    return {
        "passed": passed,
        "checks": [{"name": "uppercase_matches_expected", "passed": passed}],
        "verified_at": datetime.now(timezone.utc).isoformat(),
    }
