from fastapi import APIRouter, Depends
from sqlalchemy import case, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from models import Task
from schemas import TimingStatsResponse
from utils import business_today, calculate_days_until_deadline

router = APIRouter(prefix="/stats", tags=["Статистика"])
QUADRANTS = ("Q1", "Q2", "Q3", "Q4")


@router.get("", summary="Общая статистика задач")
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


@router.get("/timing", response_model=TimingStatsResponse, summary="Статистика соблюдения дедлайнов")
async def get_timing_stats(db: AsyncSession = Depends(get_db)) -> TimingStatsResponse:
    today = business_today()
    completed_date = func.date(Task.completed_at)
    deadline_is_set = Task.deadline_at.is_not(None)

    statement = select(
        func.sum(
            case(
                (Task.completed.is_(True) & deadline_is_set & (completed_date <= Task.deadline_at), 1),
                else_=0,
            )
        ).label("completed_on_time"),
        func.sum(
            case(
                (Task.completed.is_(True) & deadline_is_set & (completed_date > Task.deadline_at), 1),
                else_=0,
            )
        ).label("completed_late"),
        func.sum(
            case(
                (Task.completed.is_(False) & deadline_is_set & (Task.deadline_at >= today), 1),
                else_=0,
            )
        ).label("on_plan_pending"),
        func.sum(
            case(
                (Task.completed.is_(False) & deadline_is_set & (Task.deadline_at < today), 1),
                else_=0,
            )
        ).label("overtime_pending"),
    ).select_from(Task)

    row = (await db.execute(statement)).one()
    return TimingStatsResponse(
        completed_on_time=row.completed_on_time or 0,
        completed_late=row.completed_late or 0,
        on_plan_pending=row.on_plan_pending or 0,
        overtime_pending=row.overtime_pending or 0,
    )


@router.get("/deadlines", summary="Дедлайны незавершённых задач")
async def get_pending_deadlines(db: AsyncSession = Depends(get_db)) -> dict:
    result = await db.execute(
        select(Task)
        .where(Task.completed.is_(False), Task.deadline_at.is_not(None))
        .order_by(Task.deadline_at, Task.id)
    )
    tasks = list(result.scalars().all())
    items = [
        {
            "id": task.id,
            "title": task.title,
            "description": task.description,
            "created_at": task.created_at,
            "deadline_at": task.deadline_at,
            "days_remaining": calculate_days_until_deadline(task.deadline_at),
            "days_until_deadline": calculate_days_until_deadline(task.deadline_at),
            "status_message": task.status_message,
        }
        for task in tasks
    ]
    return {"count": len(items), "tasks": items}
