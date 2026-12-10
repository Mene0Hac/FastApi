from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from dependencies import get_current_user
from models import Task, User, UserRole
from schemas import TaskResponse
from utils import business_today

router = APIRouter(prefix="/api/v2/tasks", tags=["Задачи v2"])


@router.get("/today", summary="Задачи с дедлайном сегодня (по московской дате)")
async def get_tasks_due_today(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict:
    today = business_today()
    statement = select(Task).where(Task.deadline_at == today)
    if current_user.role != UserRole.ADMIN:
        statement = statement.where(Task.user_id == current_user.id)
    result = await db.execute(statement.order_by(Task.id))
    tasks = list(result.scalars().all())
    return {
        "date": today,
        "count": len(tasks),
        "tasks": [TaskResponse.model_validate(task) for task in tasks],
    }
