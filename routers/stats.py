from fastapi import APIRouter

from database import QUADRANTS, STATUSES, tasks_db

router = APIRouter(prefix="/stats", tags=["Статистика"])


@router.get("", summary="Статистика задач")
async def get_tasks_stats() -> dict:
    by_quadrant = {
        quadrant: sum(1 for task in tasks_db if task["quadrant"] == quadrant)
        for quadrant in QUADRANTS
    }
    by_status = {
        task_status: sum(
            1
            for task in tasks_db
            if ("completed" if task["completed"] else "pending") == task_status
        )
        for task_status in STATUSES
    }

    return {
        "total_tasks": len(tasks_db),
        "by_quadrant": by_quadrant,
        "by_status": by_status,
    }
