from datetime import timezone

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from dependencies import get_current_user
from models import Task, User, UserRole
from schemas import TimingStatsResponse
from utils import BUSINESS_TIMEZONE, business_today, calculate_days_until_deadline

router = APIRouter(prefix="/stats", tags=["Статистика"])
QUADRANTS = ("Q1", "Q2", "Q3", "Q4")


def _scope(statement, current_user: User):
    if current_user.role != UserRole.ADMIN:
        return statement.where(Task.user_id == current_user.id)
    return statement


@router.get("", summary="Общая статистика доступных пользователю задач")
async def get_tasks_stats(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict:
    total_result = await db.execute(
        _scope(select(func.count(Task.id)), current_user)
    )
    total_tasks = total_result.scalar_one()

    quadrant_result = await db.execute(
        _scope(select(Task.quadrant, func.count(Task.id)).group_by(Task.quadrant), current_user)
    )
    by_quadrant = {quadrant: 0 for quadrant in QUADRANTS}
    by_quadrant.update({quadrant: count for quadrant, count in quadrant_result.all()})

    status_result = await db.execute(
        _scope(select(Task.completed, func.count(Task.id)).group_by(Task.completed), current_user)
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
async def get_timing_stats(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> TimingStatsResponse:
    """Считает соблюдение сроков по календарной дате Europe/Moscow."""
    today = business_today()
    statement = _scope(select(Task), current_user)
    result = await db.execute(statement)
    tasks = list(result.scalars().all())

    completed_on_time = 0
    completed_late = 0
    on_plan_pending = 0
    overtime_pending = 0

    for task in tasks:
        if task.deadline_at is None:
            continue
        if task.completed:
            if task.completed_at is None:
                continue
            completed_at = task.completed_at
            if completed_at.tzinfo is None:
                completed_at = completed_at.replace(tzinfo=timezone.utc)
            completed_date = completed_at.astimezone(BUSINESS_TIMEZONE).date()
            if completed_date <= task.deadline_at:
                completed_on_time += 1
            else:
                completed_late += 1
        elif task.deadline_at >= today:
            on_plan_pending += 1
        else:
            overtime_pending += 1

    return TimingStatsResponse(
        completed_on_time=completed_on_time,
        completed_late=completed_late,
        on_plan_pending=on_plan_pending,
        overtime_pending=overtime_pending,
    )


@router.get("/deadlines", summary="Дедлайны незавершённых доступных задач")
async def get_pending_deadlines(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict:
    statement = select(Task).where(
        Task.completed.is_(False), Task.deadline_at.is_not(None)
    )
    statement = _scope(statement, current_user).order_by(Task.deadline_at, Task.id)
    result = await db.execute(statement)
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
            "user_id": task.user_id,
        }
        for task in tasks
    ]
    return {"count": len(items), "tasks": items}
