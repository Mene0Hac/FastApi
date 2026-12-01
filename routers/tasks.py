from fastapi import APIRouter, HTTPException, Query, status as http_status

from schemas import TaskCreate, TaskResponse

router = APIRouter(prefix="/tasks", tags=["Задачи"])

QUADRANTS = ("Q1", "Q2", "Q3", "Q4")
STATUSES = ("completed", "pending")

tasks_db: list[dict] = [
    {
        "id": 1,
        "title": "Сдать отчёт по проекту",
        "description": "Подготовить и отправить отчёт по учебному проекту до дедлайна.",
        "quadrant": "Q1",
        "status": "pending",
        "is_important": True,
    },
    {
        "id": 2,
        "title": "Составить план проекта",
        "description": "Продумать этапы и сроки выполнения учебного проекта.",
        "quadrant": "Q2",
        "status": "pending",
        "is_important": True,
    },
    {
        "id": 3,
        "title": "Ответить на рабочие сообщения",
        "description": "Разобрать входящие сообщения и дать необходимые ответы.",
        "quadrant": "Q3",
        "status": "completed",
        "is_important": False,
    },
    {
        "id": 4,
        "title": "Посмотреть развлекательное видео",
        "description": "Посмотреть видео в свободное время после выполнения важных дел.",
        "quadrant": "Q4",
        "status": "pending",
        "is_important": False,
    },
]


@router.get("", summary="Получить все задачи")
async def get_all_tasks() -> dict:
    return {"count": len(tasks_db), "tasks": tasks_db}


@router.post(
    "",
    response_model=TaskResponse,
    status_code=http_status.HTTP_201_CREATED,
    summary="Создать задачу",
)
async def create_task(task: TaskCreate) -> TaskResponse:
    new_id = max((item["id"] for item in tasks_db), default=0) + 1
    new_task = {"id": new_id, **task.model_dump()}
    tasks_db.append(new_task)
    return new_task


@router.get("/quadrant/{quadrant}", summary="Фильтр задач по квадранту")
async def get_tasks_by_quadrant(quadrant: str) -> dict:
    if quadrant not in QUADRANTS:
        raise HTTPException(
            status_code=400,
            detail="Неверный квадрант. Используйте: Q1, Q2, Q3, Q4",
        )

    filtered_tasks = [task for task in tasks_db if task["quadrant"] == quadrant]
    return {
        "quadrant": quadrant,
        "count": len(filtered_tasks),
        "tasks": filtered_tasks,
    }


@router.get("/status/{status}", summary="Фильтр задач по статусу")
async def get_tasks_by_status(status: str) -> dict:
    if status not in STATUSES:
        raise HTTPException(
            status_code=404,
            detail="Статус не найден. Используйте: completed, pending",
        )

    filtered_tasks = [task for task in tasks_db if task["status"] == status]
    return {
        "status": status,
        "count": len(filtered_tasks),
        "tasks": filtered_tasks,
    }


@router.get("/search", summary="Поиск задач по тексту")
async def search_tasks(
    q: str = Query(
        ...,
        min_length=2,
        description="Поисковое слово длиной не менее двух символов",
        examples=["проект"],
    ),
) -> dict:
    query = q.strip()
    if len(query) < 2:
        raise HTTPException(
            status_code=422,
            detail="Поисковый запрос должен содержать минимум 2 символа",
        )

    normalized_query = query.casefold()
    found_tasks = [
        task
        for task in tasks_db
        if normalized_query in task["title"].casefold()
        or normalized_query in task["description"].casefold()
    ]
    return {"query": query, "count": len(found_tasks), "tasks": found_tasks}

@router.get("/{task_id}", response_model=TaskResponse, summary="Получить задачу по ID")
async def get_task_by_id(task_id: int) -> TaskResponse:
    for task in tasks_db:
        if task["id"] == task_id:
            return task

    raise HTTPException(
        status_code=404,
        detail=f"Задача с ID {task_id} не найдена",
    )
