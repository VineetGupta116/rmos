import os
import secrets

from fastapi import APIRouter, Depends, Header, HTTPException

from app.modules.execution.schemas import TaskCreate
from app.modules.execution.service import (
    SupabaseTaskStore,
    new_task,
    run_allowlisted_action,
    verify_result,
)

router = APIRouter(prefix="/execution", tags=["execution"])


def require_execution_token(authorization: str | None = Header(default=None)) -> None:
    expected = os.getenv("EXECUTION_API_TOKEN", "")
    supplied = authorization.removeprefix("Bearer ").strip() if authorization else ""
    if not expected or not secrets.compare_digest(supplied, expected):
        raise HTTPException(status_code=401, detail="Unauthorized")


def get_store() -> SupabaseTaskStore:
    return SupabaseTaskStore()


@router.post("/tasks", dependencies=[Depends(require_execution_token)])
async def create_task(payload: TaskCreate, store: SupabaseTaskStore = Depends(get_store)):
    return await store.insert(new_task(payload))


@router.get("/tasks/{task_id}", dependencies=[Depends(require_execution_token)])
async def get_task(task_id: str, store: SupabaseTaskStore = Depends(get_store)):
    return await store.get(task_id)


@router.post("/tasks/{task_id}/execute", dependencies=[Depends(require_execution_token)])
async def execute_task(task_id: str, store: SupabaseTaskStore = Depends(get_store)):
    task = await store.get(task_id)
    if task["status"] == "succeeded":
        return task
    if task["status"] != "queued":
        raise HTTPException(status_code=409, detail=f"Task cannot execute from {task['status']}")

    await store.update(task_id, {"status": "running"})
    try:
        result = run_allowlisted_action(task)
        verification = verify_result(task, result)
        status = "succeeded" if verification["passed"] else "failed"
        return await store.update(
            task_id,
            {"status": status, "result": result, "verification": verification},
        )
    except (ValueError, KeyError) as exc:
        return await store.update(
            task_id,
            {
                "status": "failed",
                "result": {"error": str(exc)},
                "verification": {"passed": False, "reason": "execution_error"},
            },
        )
