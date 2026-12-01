from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException, Query, Response, status

from database import (
    QUADRANTS,
    STATUSES,
    calculate_quadrant,
    get_task,
    next_task_id,
    tasks_db,
)
from schemas import TaskCreate, TaskResponse, TaskUpdate

router = APIRouter(prefix="/tasks", tags=["Задачи"])


def _task_status(task: dict) -> str:
    return "completed" if task["completed"] else "pending"


@router.get("", summary="Получить все задачи")
async def get_all_tasks() -> dict:
    return {"count": len(tasks_db), "tasks": tasks_db}


@router.post(
    "",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Создать задачу",
)
async def create_task(task: TaskCreate) -> TaskResponse:
    task_data = task.model_dump()
    new_task = {
        "id": next_task_id(),
        **task_data,
        "quadrant": calculate_quadrant(
            task_data["is_important"], task_data["is_urgent"]
        ),
        "completed": False,
        "created_at": datetime.now(timezone.utc),
        "completed_at": None,
    }
    tasks_db.append(new_task)
    return new_task


@router.get("/quadrant/{quadrant}", summary="Фильтр задач по квадранту")
async def get_tasks_by_quadrant(quadrant: str) -> dict:
    quadrant = quadrant.upper()
    if quadrant not in QUADRANTS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Неверный квадрант. Используйте: Q1, Q2, Q3 или Q4",
        )

    found = [task for task in tasks_db if task["quadrant"] == quadrant]
    return {"quadrant": quadrant, "count": len(found), "tasks": found}


@router.get("/status/{task_status}", summary="Фильтр задач по статусу")
async def get_tasks_by_status(task_status: str) -> dict:
    if task_status not in STATUSES:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Статус не найден. Используйте: completed или pending",
        )

    found = [task for task in tasks_db if _task_status(task) == task_status]
    return {"status": task_status, "count": len(found), "tasks": found}


@router.get("/search", summary="Поиск задач по тексту")
async def search_tasks(
    q: str = Query(
        ...,
        min_length=2,
        description="Поисковая строка длиной не менее двух символов",
        examples=["проект"],
    ),
) -> dict:
    query = q.strip()
    if len(query) < 2:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Поисковый запрос должен содержать минимум 2 символа",
        )

    normalized_query = query.casefold()
    found = [
        task
        for task in tasks_db
        if normalized_query in task["title"].casefold()
        or normalized_query in task["description"].casefold()
    ]
    return {"query": query, "count": len(found), "tasks": found}


@router.get(
    "/{task_id}",
    response_model=TaskResponse,
    summary="Получить задачу по ID",
)
async def get_task_by_id(task_id: int) -> TaskResponse:
    task = get_task(task_id)
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Задача с ID {task_id} не найдена",
        )
    return task


@router.put(
    "/{task_id}",
    response_model=TaskResponse,
    summary="Обновить задачу",
)
async def update_task(task_id: int, task_update: TaskUpdate) -> TaskResponse:
    task = get_task(task_id)
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Задача с ID {task_id} не найдена",
        )

    update_data = task_update.model_dump(exclude_unset=True)
    was_completed = task["completed"]
    task.update(update_data)

    if "is_important" in update_data or "is_urgent" in update_data:
        task["quadrant"] = calculate_quadrant(
            task["is_important"], task["is_urgent"]
        )

    if "completed" in update_data and task["completed"] != was_completed:
        task["completed_at"] = datetime.now(timezone.utc) if task["completed"] else None

    return task


@router.patch(
    "/{task_id}/complete",
    response_model=TaskResponse,
    summary="Отметить задачу выполненной",
)
async def complete_task(task_id: int) -> TaskResponse:
    task = get_task(task_id)
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Задача с ID {task_id} не найдена",
        )

    task["completed"] = True
    task["completed_at"] = datetime.now(timezone.utc)
    return task


@router.delete(
    "/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Удалить задачу",
)
async def delete_task(task_id: int) -> Response:
    task = get_task(task_id)
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Задача с ID {task_id} не найдена",
        )

    tasks_db.remove(task)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
