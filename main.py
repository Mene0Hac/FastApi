from fastapi import FastAPI, HTTPException
import uvicorn


STUDENT_NAME = "Isaev Leonid"

app = FastAPI(
    title="ToDo API — Матрица Эйзенхауэра",
    description=(
        "Учебное API для хранения, поиска и классификации задач "
        "по матрице Эйзенхауэра."
    ),
    version="1.0.0",
    contact={"name": STUDENT_NAME},
)

tasks_db: list[dict] = [
    {
        "id": 1,
        "title": "Сдать отчёт по проекту",
        "description": "Подготовить и отправить отчёт по учебному проекту до дедлайна.",
        "quadrant": "Q1",
        "status": "pending",
    },
    {
        "id": 2,
        "title": "Составить план проекта",
        "description": "Продумать этапы и сроки выполнения учебного проекта.",
        "quadrant": "Q2",
        "status": "pending",
    },
    {
        "id": 3,
        "title": "Ответить на рабочие сообщения",
        "description": "Разобрать входящие сообщения и дать необходимые ответы.",
        "quadrant": "Q3",
        "status": "completed",
    },
    {
        "id": 4,
        "title": "Посмотреть развлекательное видео",
        "description": "Посмотреть видео в свободное время после выполнения важных дел.",
        "quadrant": "Q4",
        "status": "pending",
    },
]

QUADRANTS = ("Q1", "Q2", "Q3", "Q4")
STATUSES = ("completed", "pending")


@app.get("/", summary="Информация об API")
async def get_api_info() -> dict:
    """Возвращает приветствие и основные параметры приложения FastAPI."""
    return {
        "message": "Привет, студент!",
        "title": app.title,
        "description": app.description,
        "version": app.version,
        "contact": app.contact,
        "docs_url": app.docs_url,
        "redoc_url": app.redoc_url,
        "openapi_url": app.openapi_url,
    }

@app.get("/tasks", summary="Получить все задачи")
async def get_all_tasks() -> dict:
    """Возвращает общее количество задач и полный список."""
    return {
        "count": len(tasks_db),
        "tasks": tasks_db,
    }


@app.get("/tasks/quadrant/{quadrant}", summary="Фильтр задач по квадранту")
async def get_tasks_by_quadrant(quadrant: str) -> dict:
    """Возвращает задачи выбранного квадранта Q1–Q4."""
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

@app.get("/tasks/stats", summary="Статистика задач")
async def get_tasks_stats() -> dict:
    """Подсчитывает задачи по квадрантам и статусам выполнения."""
    by_quadrant = {
        quadrant: sum(1 for task in tasks_db if task["quadrant"] == quadrant)
        for quadrant in QUADRANTS
    }
    by_status = {
        status: sum(1 for task in tasks_db if task["status"] == status)
        for status in STATUSES
    }

    return {
        "total_tasks": len(tasks_db),
        "by_quadrant": by_quadrant,
        "by_status": by_status,
    }

@app.get("/tasks/status/{status}", summary="Фильтр задач по статусу")
async def get_tasks_by_status(status: str) -> dict:
    """Возвращает выполненные или невыполненные задачи."""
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

@app.get("/tasks/search", summary="Поиск задач по тексту")
async def search_tasks(q: str) -> dict:
    """Ищет ключевое слово в названии и описании задач без учёта регистра."""
    query = q.strip()
    if len(query) < 2:
        raise HTTPException(
            status_code=400,
            detail="Поисковый запрос должен содержать минимум 2 символа",
        )

    normalized_query = query.casefold()
    found_tasks = [
        task
        for task in tasks_db
        if normalized_query in task["title"].casefold()
        or normalized_query in task["description"].casefold()
    ]

    return {
        "query": query,
        "count": len(found_tasks),
        "tasks": found_tasks,
    }

@app.get("/tasks/{task_id}", summary="Получить задачу по ID")
async def get_task_by_id(task_id: int) -> dict:
    """Возвращает одну задачу по идентификатору или ошибку 404."""
    for task in tasks_db:
        if task["id"] == task_id:
            return task

    raise HTTPException(
        status_code=404,
        detail=f"Задача с ID {task_id} не найдена",
    )

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host="localhost",
        port=8000,
        reload=True
    )