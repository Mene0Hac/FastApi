import asyncio
import traceback
import uuid
from datetime import timedelta

from sqlalchemy import inspect, select, text

from database import DB_SCHEMA, ORM_SCHEMA, close_db, get_engine, get_session_factory, init_db
from models import Task, User, UserRole  # noqa: F401 — регистрация ORM-моделей
from utils import business_today


async def run_checks() -> None:
    print("Проверка Supabase PostgreSQL через SQLAlchemy 2.x + asyncpg")
    engine = None
    session_factory = None
    probe_user_id = None
    probe_task_id = None
    probe_tag = uuid.uuid4().hex[:12]
    try:
        engine = get_engine()
        async with engine.connect() as connection:
            result = await connection.scalar(text("SELECT 1"))
            assert result == 1, f"Ожидался SELECT 1 = 1, получено: {result!r}"
            version = await connection.scalar(text("SELECT version()"))
            database = await connection.scalar(text("SELECT current_database()"))
            schema = await connection.scalar(text("SELECT current_schema()"))
            print("[OK] Подключение установлено; SELECT 1 = 1")
            print(f"[OK] PostgreSQL: {version.split(',')[0]}")
            print(f"[OK] База данных: {database}; текущая схема подключения: {schema}; схема приложения: {DB_SCHEMA}")

        print("\nПроверка ORM-схемы...")
        await init_db()
        async with engine.connect() as connection:
            task_columns = await connection.run_sync(
                lambda conn: inspect(conn).get_columns("tasks", schema=ORM_SCHEMA)
            )
            user_columns = await connection.run_sync(
                lambda conn: inspect(conn).get_columns("users", schema=ORM_SCHEMA)
            )
        task_names = {column["name"] for column in task_columns}
        user_names = {column["name"] for column in user_columns}
        required_tasks = {"deadline_at", "is_urgent", "user_id"}
        required_users = {"id", "nickname", "email", "hashed_password", "role"}
        if not required_tasks.issubset(task_names):
            raise RuntimeError(f"В tasks отсутствуют колонки: {sorted(required_tasks - task_names)}")
        if not required_users.issubset(user_names):
            raise RuntimeError(f"В users отсутствуют колонки: {sorted(required_users - user_names)}")
        print("[OK] Найдены users, tasks.user_id и поля дедлайна")

        print("\nПроверка связи пользователь -> задачи...")
        session_factory = get_session_factory()
        probe_user = User(
            nickname=f"__dbcheck_{probe_tag}",
            email=f"__dbcheck_{probe_tag}@example.invalid",
            hashed_password="not-a-login-password-hash",
            role=UserRole.USER,
        )
        async with session_factory() as session:
            session.add(probe_user)
            await session.commit()
            await session.refresh(probe_user)
            probe_user_id = probe_user.id

            probe_task = Task(
                title=f"__connection_check_{probe_tag}__",
                description="Временная запись test_connection.py",
                is_important=True,
                deadline_at=business_today() + timedelta(days=7),
                is_urgent=False,
                quadrant="Q2",
                completed=False,
                user_id=probe_user_id,
            )
            session.add(probe_task)
            await session.commit()
            await session.refresh(probe_task)
            probe_task_id = probe_task.id
            print(f"[OK] INSERT: создан временный пользователь ID={probe_user_id} и задача ID={probe_task_id}")

        async with session_factory() as session:
            stored = await session.scalar(select(Task).where(Task.id == probe_task_id))
            assert stored is not None
            assert stored.user_id == probe_user_id
            assert stored.deadline_at == business_today() + timedelta(days=7)
            print("[OK] SELECT: задача связана с правильным пользователем")

        print("\nВСЕ ПРОВЕРКИ ПРОЙДЕНЫ. Supabase и схема части 6 готовы к работе.")
    except Exception:
        print("\nПРОВЕРКА НЕ ПРОЙДЕНА. Подробности ошибки:")
        traceback.print_exc()
        raise
    finally:
        if session_factory is not None and (probe_task_id is not None or probe_user_id is not None):
            async with session_factory() as session:
                if probe_task_id is not None:
                    task = await session.get(Task, probe_task_id)
                    if task is not None:
                        await session.delete(task)
                if probe_user_id is not None:
                    user = await session.get(User, probe_user_id)
                    if user is not None:
                        await session.delete(user)
                await session.commit()
        if engine is not None:
            await close_db()


if __name__ == "__main__":
    asyncio.run(run_checks())
