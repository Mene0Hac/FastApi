import os
from contextlib import asynccontextmanager
from pathlib import Path

from dotenv import load_dotenv
from fastapi import Depends, FastAPI
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from database import close_db, get_db, init_db
from routers.stats import router as stats_router
from routers.tasks import router as tasks_router

load_dotenv(Path(__file__).resolve().with_name(".env"), override=False)

STUDENT_NAME = os.getenv("STUDENT_NAME", "Isaev Leonid")
API_PREFIX = "/api/v1"


@asynccontextmanager
async def lifespan(app: FastAPI):
    auto_create = os.getenv("AUTO_CREATE_TABLES", "true").strip().lower() in {
        "1", "true", "yes", "on"
    }
    if auto_create:
        await init_db()
    try:
        yield
    finally:
        await close_db()


app = FastAPI(
    title="ToDo API — Матрица Эйзенхауэра",
    description=(
        "REST API для управления задачами по матрице Эйзенхауэра. "
        "Данные хранятся в PostgreSQL Supabase; доступ выполняется "
        "асинхронно через SQLAlchemy 2.x и asyncpg."
    ),
    version="4.0.0",
    contact={"name": STUDENT_NAME},
    lifespan=lifespan,
)

app.include_router(tasks_router, prefix=API_PREFIX)
app.include_router(stats_router, prefix=API_PREFIX)


@app.get("/", tags=["Общая информация"], summary="Информация об API")
async def get_api_info() -> dict:
    return {
        "message": "ToDo API работает",
        "title": app.title,
        "description": app.description,
        "version": app.version,
        "contact": app.contact,
        "api_prefix": API_PREFIX,
        "docs_url": app.docs_url,
        "redoc_url": app.redoc_url,
        "openapi_url": app.openapi_url,
    }


@app.get(f"{API_PREFIX}/health", tags=["Общая информация"], summary="Проверка API и БД")
async def health_check(db: AsyncSession = Depends(get_db)) -> dict:
    await db.execute(text("SELECT 1"))
    return {"status": "ok", "database": "connected"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host=os.getenv("API_HOST", "127.0.0.1"),
        port=int(os.getenv("API_PORT", "8000")),
        reload=os.getenv("ENVIRONMENT", "development").lower() == "development",
    )
