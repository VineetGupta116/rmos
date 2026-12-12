from app.modules.execution.schemas import TaskCreate
from app.modules.execution.service import new_task, run_allowlisted_action, verify_result


def test_task_lifecycle_core() -> None:
    task = new_task(
        TaskCreate(
            objective="Normalize a short text string",
            action="uppercase_text",
            payload={"text": "closed loop"},
        )
    )
    assert task["status"] == "queued"

    result = run_allowlisted_action(task)
    verification = verify_result(task, result)

    assert result == {"text": "CLOSED LOOP"}
    assert verification["passed"] is True


def test_action_rejects_empty_input() -> None:
    task = new_task(
        TaskCreate(
            objective="Normalize a short text string",
            action="uppercase_text",
            payload={"text": " "},
        )
    )
    try:
        run_allowlisted_action(task)
    except ValueError as exc:
        assert "non-empty" in str(exc)
    else:
        raise AssertionError("Empty input must be rejected")


def test_verifier_detects_wrong_result() -> None:
    task = new_task(
        TaskCreate(
            objective="Normalize a short text string",
            action="uppercase_text",
            payload={"text": "closed loop"},
        )
    )
    verification = verify_result(task, {"text": "incorrect"})
    assert verification["passed"] is False
