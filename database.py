from __future__ import annotations

import os
from collections.abc import AsyncGenerator
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv
from sqlalchemy.engine import URL, make_url
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.pool import NullPool

load_dotenv(Path(__file__).resolve().with_name(".env"), override=False)


class Base(DeclarativeBase):
    """Общая база для ORM-моделей."""


def build_async_database_url(raw_url: str) -> URL:
    value = (raw_url or "").strip().strip('"').strip("'")
    if not value:
        raise RuntimeError(
            "Не задан DATABASE_URL. Создайте .env рядом с main.py и "
            "скопируйте строку подключения из Supabase → Connect."
        )

    if value.startswith("postgres://"):
        value = "postgresql://" + value[len("postgres://") :]

    try:
        url = make_url(value)
    except Exception as exc:
        raise RuntimeError(
            "DATABASE_URL имеет неправильный формат. Проверьте URI из Supabase Connect."
        ) from exc

    supported_input_drivers = {
        "postgres",
        "postgresql",
        "postgresql+asyncpg",
        "postgresql+psycopg",
        "postgresql+psycopg2",
    }
    if url.drivername not in supported_input_drivers:
        raise RuntimeError(
            "Ожидается PostgreSQL URI. Используйте postgresql:// из Supabase Connect; "
            "проект автоматически переключит его на postgresql+asyncpg://."
        )
    url = url.set(drivername="postgresql+asyncpg")
    query = dict(url.query)
    query.pop("sslmode", None)
    query.pop("ssl", None)
    query.pop("pgbouncer", None)
    query["prepared_statement_cache_size"] = "0"
    return url.set(query=query)


_engine = None
_session_factory: Optional[async_sessionmaker[AsyncSession]] = None


def get_engine():
    global _engine
    if _engine is not None:
        return _engine

    raw_url = os.getenv("DATABASE_URL", "")
    url = build_async_database_url(raw_url)
    sql_echo = os.getenv("SQL_ECHO", "false").strip().lower() in {
        "1", "true", "yes", "on"
    }
    ssl_setting = os.getenv("DATABASE_SSL", "require").strip().lower()
    if ssl_setting in {"0", "false", "off", "disable", "disabled"}:
        ssl_value = False
    else:
        ssl_value = "require"

    engine_options = {
        "echo": sql_echo,
        "connect_args": {
            # Настройка asyncpg: отключение кеша prepared statements.
            "statement_cache_size": 0,
            "ssl": ssl_value,
            "command_timeout": 30,
        },
    }

    if url.port == 6543:
        engine_options["poolclass"] = NullPool
    else:
        engine_options.update(
            pool_pre_ping=True,
            pool_size=int(os.getenv("DB_POOL_SIZE", "3")),
            max_overflow=int(os.getenv("DB_MAX_OVERFLOW", "2")),
            pool_recycle=1800,
        )

    _engine = create_async_engine(url, **engine_options)
    return _engine


def get_session_factory() -> async_sessionmaker[AsyncSession]:
    global _session_factory
    if _session_factory is None:
        _session_factory = async_sessionmaker(
            bind=get_engine(),
            class_=AsyncSession,
            expire_on_commit=False,
            autoflush=False,
        )
    return _session_factory


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with get_session_factory()() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise


async def init_db() -> None:
    from models import Task  # noqa: F401 — регистрация Task в Base.metadata

    async with get_engine().begin() as connection:
        await connection.run_sync(Base.metadata.create_all)


async def close_db() -> None:
    global _engine, _session_factory
    if _engine is not None:
        await _engine.dispose()
    _engine = None
    _session_factory = None
