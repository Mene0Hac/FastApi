from datetime import date, datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from models import Task
from schemas import TaskCreate, TaskResponse, TaskUpdate
from utils import calculate_urgency, determine_quadrant

router = APIRouter(prefix="/tasks", tags=["Задачи"])
QUADRANTS = ("Q1", "Q2", "Q3", "Q4")
STATUSES = ("completed", "pending")


def apply_deadline_calculations(task: Task) -> None:
    task.is_urgent = calculate_urgency(task.deadline_at)
    task.quadrant = determine_quadrant(task.is_important, task.is_urgent)


def serialize_tasks(tasks: list[Task]) -> list[TaskResponse]:
    return [TaskResponse.model_validate(task) for task in tasks]


@router.get("", summary="Получить все задачи")
async def get_all_tasks(db: AsyncSession = Depends(get_db)) -> dict:
    result = await db.execute(select(Task).order_by(Task.id))
    tasks = list(result.scalars().all())
    return {"count": len(tasks), "tasks": serialize_tasks(tasks)}


@router.post(
    "",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Создать задачу с необязательным дедлайном",
)
async def create_task(task_data: TaskCreate, db: AsyncSession = Depends(get_db)) -> Task:
    values = task_data.model_dump()
    task = Task(
        **values,
        is_urgent=False,
        quadrant="Q4",
        completed=False,
        completed_at=None,
    )
    apply_deadline_calculations(task)
    db.add(task)
    await db.commit()
    await db.refresh(task)
    return task


@router.get("/quadrant/{quadrant}", summary="Фильтр задач по квадранту")
async def get_tasks_by_quadrant(quadrant: str, db: AsyncSession = Depends(get_db)) -> dict:
    quadrant = quadrant.upper()
    if quadrant not in QUADRANTS:
        raise HTTPException(
            status_code=400,
            detail="Неверный квадрант. Используйте Q1, Q2, Q3 или Q4",
        )
    result = await db.execute(select(Task).where(Task.quadrant == quadrant).order_by(Task.id))
    tasks = list(result.scalars().all())
    return {"quadrant": quadrant, "count": len(tasks), "tasks": serialize_tasks(tasks)}


@router.get("/status/{task_status}", summary="Фильтр задач по статусу")
async def get_tasks_by_status(task_status: str, db: AsyncSession = Depends(get_db)) -> dict:
    if task_status not in STATUSES:
        raise HTTPException(
            status_code=404,
            detail="Статус не найден. Используйте completed или pending",
        )
    completed = task_status == "completed"
    result = await db.execute(
        select(Task).where(Task.completed.is_(completed)).order_by(Task.id)
    )
    tasks = list(result.scalars().all())
    return {"status": task_status, "count": len(tasks), "tasks": serialize_tasks(tasks)}


@router.get("/search", summary="Поиск задач по тексту")
async def search_tasks(
    q: str = Query(..., min_length=2, description="Не менее двух символов"),
    db: AsyncSession = Depends(get_db),
) -> dict:
    query = q.strip()
    if len(query) < 2:
        raise HTTPException(
            status_code=422,
            detail="Поисковый запрос должен содержать минимум 2 символа",
        )
    pattern = f"%{query}%"
    result = await db.execute(
        select(Task)
        .where(or_(Task.title.ilike(pattern), Task.description.ilike(pattern)))
        .order_by(Task.id)
    )
    tasks = list(result.scalars().all())
    return {"query": query, "count": len(tasks), "tasks": serialize_tasks(tasks)}


@router.get("/{task_id}", response_model=TaskResponse, summary="Получить задачу по ID")
async def get_task_by_id(task_id: int, db: AsyncSession = Depends(get_db)) -> Task:
    task = await db.get(Task, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail=f"Задача с ID {task_id} не найдена")
    return task


@router.put("/{task_id}", response_model=TaskResponse, summary="Обновить задачу")
async def update_task(
    task_id: int,
    task_update: TaskUpdate,
    db: AsyncSession = Depends(get_db),
) -> Task:
    task = await db.get(Task, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail=f"Задача с ID {task_id} не найдена")

    changes = task_update.model_dump(exclude_unset=True)
    was_completed = task.completed
    for field_name, value in changes.items():
        setattr(task, field_name, value)

    if "deadline_at" in changes or "is_important" in changes:
        apply_deadline_calculations(task)

    if "completed" in changes and task.completed != was_completed:
        task.completed_at = datetime.now(timezone.utc) if task.completed else None

    await db.commit()
    await db.refresh(task)
    return task


@router.patch(
    "/{task_id}/complete",
    response_model=TaskResponse,
    summary="Отметить задачу выполненной",
)
async def complete_task(task_id: int, db: AsyncSession = Depends(get_db)) -> Task:
    task = await db.get(Task, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail=f"Задача с ID {task_id} не найдена")
    if not task.completed:
        task.completed = True
        task.completed_at = datetime.now(timezone.utc)
        await db.commit()
        await db.refresh(task)
    return task


@router.delete(
    "/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Удалить задачу",
)
async def delete_task(task_id: int, db: AsyncSession = Depends(get_db)) -> Response:
    task = await db.get(Task, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail=f"Задача с ID {task_id} не найдена")
    await db.delete(task)
    await db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
