from copy import deepcopy
from datetime import datetime, timezone

QUADRANTS = ("Q1", "Q2", "Q3", "Q4")
STATUSES = ("completed", "pending")


def _build_initial_tasks() -> list[dict]:
    now = datetime.now(timezone.utc)
    return [
        {
            "id": 1,
            "title": "Сдать отчёт по проекту",
            "description": "Подготовить и отправить отчёт по учебному проекту до дедлайна.",
            "is_important": True,
            "is_urgent": True,
            "quadrant": "Q1",
            "completed": False,
            "created_at": now,
            "completed_at": None,
        },
        {
            "id": 2,
            "title": "Составить план проекта",
            "description": "Продумать этапы и сроки выполнения учебного проекта.",
            "is_important": True,
            "is_urgent": False,
            "quadrant": "Q2",
            "completed": False,
            "created_at": now,
            "completed_at": None,
        },
        {
            "id": 3,
            "title": "Ответить на рабочие сообщения",
            "description": "Разобрать входящие сообщения и дать необходимые ответы.",
            "is_important": False,
            "is_urgent": True,
            "quadrant": "Q3",
            "completed": True,
            "created_at": now,
            "completed_at": now,
        },
        {
            "id": 4,
            "title": "Посмотреть развлекательное видео",
            "description": "Посмотреть видео в свободное время после выполнения важных дел.",
            "is_important": False,
            "is_urgent": False,
            "quadrant": "Q4",
            "completed": False,
            "created_at": now,
            "completed_at": None,
        },
    ]


INITIAL_TASKS = _build_initial_tasks()
tasks_db: list[dict] = deepcopy(INITIAL_TASKS)


def next_task_id() -> int:
    return max((task["id"] for task in tasks_db), default=0) + 1


def get_task(task_id: int) -> dict | None:
    return next((task for task in tasks_db if task["id"] == task_id), None)


def calculate_quadrant(is_important: bool, is_urgent: bool) -> str:
    if is_important and is_urgent:
        return "Q1"
    if is_important and not is_urgent:
        return "Q2"
    if not is_important and is_urgent:
        return "Q3"
    return "Q4"
