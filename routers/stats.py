from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from models import Task

router = APIRouter(prefix="/stats", tags=["Статистика"])
QUADRANTS = ("Q1", "Q2", "Q3", "Q4")


@router.get("", summary="Статистика задач")
async def get_tasks_stats(db: AsyncSession = Depends(get_db)) -> dict:
    total_result = await db.execute(select(func.count(Task.id)))
    total_tasks = total_result.scalar_one()

    quadrant_result = await db.execute(
        select(Task.quadrant, func.count(Task.id)).group_by(Task.quadrant)
    )
    by_quadrant = {quadrant: 0 for quadrant in QUADRANTS}
    by_quadrant.update({quadrant: count for quadrant, count in quadrant_result.all()})

    status_result = await db.execute(
        select(Task.completed, func.count(Task.id)).group_by(Task.completed)
    )
    status_counts = {True: 0, False: 0}
    status_counts.update({completed: count for completed, count in status_result.all()})

    return {
        "total_tasks": total_tasks,
        "by_quadrant": by_quadrant,
        "by_status": {
            "completed": status_counts[True],
            "pending": status_counts[False],
        },
    }
