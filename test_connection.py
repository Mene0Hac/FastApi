import asyncio
import traceback
import uuid

from sqlalchemy import inspect, select, text

from database import close_db, get_engine, get_session_factory, init_db
from models import Task  # noqa: F401 — регистрирует ORM-модель


async def run_checks() -> None:
    print("Проверка Supabase PostgreSQL через SQLAlchemy 2.x + asyncpg")
    engine = None
    try:
        engine = get_engine()
        async with engine.connect() as connection:
            result = await connection.scalar(text("SELECT 1"))
            assert result == 1, f"Ожидался SELECT 1 = 1, получено: {result!r}"
            print("[OK] Подключение установлено; SELECT 1 = 1")

            version = await connection.scalar(text("SELECT version()"))
            database = await connection.scalar(text("SELECT current_database()"))
            schema = await connection.scalar(text("SELECT current_schema()"))
            print(f"[OK] PostgreSQL: {version.split(',')[0]}")
            print(f"[OK] База данных: {database}; схема: {schema}")

        print("\nПроверка ORM-схемы и создание отсутствующих таблиц...")
        await init_db()
        async with engine.connect() as connection:
            table_names = await connection.run_sync(
                lambda sync_connection: inspect(sync_connection).get_table_names()
            )
        assert "tasks" in table_names, "Таблица tasks не найдена после init_db()"
        print(f"[OK] Таблица tasks существует; таблиц в схеме: {len(table_names)}")

        print("\nПроверка записи и чтения ORM...")
        session_factory = get_session_factory()
        probe_title = f"__connection_check_{uuid.uuid4().hex[:12]}__"
        probe_id = None
        try:
            async with session_factory() as session:
                probe = Task(
                    title=probe_title,
                    description="Временная запись test_connection.py",
                    is_important=True,
                    is_urgent=False,
                    quadrant="Q2",
                    completed=False,
                )
                session.add(probe)
                await session.commit()
                await session.refresh(probe)
                probe_id = probe.id
                print(f"[OK] INSERT: создана временная задача ID={probe_id}")

            async with session_factory() as session:
                stored = await session.scalar(
                    select(Task).where(Task.id == probe_id)
                )
                assert stored is not None and stored.title == probe_title
                print("[OK] SELECT: запись успешно прочитана из PostgreSQL")
                await session.delete(stored)
                await session.commit()
                print("[OK] DELETE: временная запись удалена")
        finally:
            # Дополнительная очистка на случай ошибки между INSERT и DELETE.
            if probe_id is not None:
                async with session_factory() as session:
                    leftover = await session.get(Task, probe_id)
                    if leftover is not None:
                        await session.delete(leftover)
                        await session.commit()

        print("\nВСЕ ПРОВЕРКИ ПРОЙДЕНЫ. Supabase готова к работе.")
    except Exception:
        print("\nПРОВЕРКА НЕ ПРОЙДЕНА. Подробности ошибки:")
        traceback.print_exc()
        raise
    finally:
        if engine is not None:
            await close_db()


if __name__ == "__main__":
    asyncio.run(run_checks())
