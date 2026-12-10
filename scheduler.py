from __future__ import annotations
import os
from typing import Any

from sqlalchemy import select

from database import get_session_factory
from models import Task
from utils import BUSINESS_TIMEZONE, business_today, calculate_urgency, determine_quadrant


def _get_apscheduler():
    try:
        from apscheduler.schedulers.asyncio import AsyncIOScheduler
    except ImportError as exc:
        raise RuntimeError(
            "Для планировщика установите зависимости проекта: pip install -r requirements.txt"
        ) from exc
    return AsyncIOScheduler


async def update_task_urgency(session_factory=None) -> int:
    factory = session_factory or get_session_factory()
    print(f"[{business_today().isoformat()}] Пересчёт срочности и квадрантов задач...")
    async with factory() as db:
        try:
            result = await db.execute(select(Task).where(Task.completed.is_(False)))
            tasks = list(result.scalars().all())
            updated_count = 0
            for task in tasks:
                new_urgent = calculate_urgency(task.deadline_at)
                new_quadrant = determine_quadrant(task.is_important, new_urgent)
                if task.is_urgent != new_urgent or task.quadrant != new_quadrant:
                    task.is_urgent = new_urgent
                    task.quadrant = new_quadrant
                    updated_count += 1
            if updated_count:
                await db.commit()
            else:
                await db.rollback()
            print(f"Изменено задач: {updated_count}; проверено: {len(tasks)}")
            return updated_count
        except Exception:
            await db.rollback()
            raise


def start_scheduler(test_mode: bool | None = None):
    AsyncIOScheduler = _get_apscheduler()
    if test_mode is None:
        test_mode = os.getenv("SCHEDULER_TEST_MODE", "false").strip().lower() in {
            "1", "true", "yes", "on"
        }

    scheduler: Any = AsyncIOScheduler(timezone=BUSINESS_TIMEZONE)
    if test_mode:
        scheduler.add_job(
            update_task_urgency,
            trigger="interval",
            minutes=5,
            id="update_urgency_test",
            name="Тестовое обновление срочности каждые 5 минут",
            replace_existing=True,
            max_instances=1,
            coalesce=True,
        )
        print("Планировщик запущен в тестовом режиме: каждые 5 минут")
    else:
        scheduler.add_job(
            update_task_urgency,
            trigger="cron",
            hour=9,
            minute=0,
            id="update_urgency",
            name="Ежедневное обновление срочности задач",
            replace_existing=True,
            max_instances=1,
            coalesce=True,
        )
        print("Планировщик запущен: ежедневно в 09:00 Europe/Moscow")

    scheduler.start()
    return scheduler
