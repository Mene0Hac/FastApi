from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from models import Task
from schemas import TaskResponse
from utils import business_today

router = APIRouter(prefix="/api/v2/tasks", tags=["Задачи v2"])


@router.get("/today", summary="Все задачи с дедлайном сегодня")
async def get_tasks_due_today(db: AsyncSession = Depends(get_db)) -> dict:
    today = business_today()
    result = await db.execute(
        select(Task)
        .where(Task.deadline_at == today)
        .order_by(Task.id)
    )
    tasks = list(result.scalars().all())
    return {
        "date": today,
        "count": len(tasks),
        "tasks": [TaskResponse.model_validate(task) for task in tasks],
    }
