from fastapi import FastAPI

from routers.stats import router as stats_router
from routers.tasks import router as tasks_router

STUDENT_NAME = "Isaev Leonid"
API_PREFIX = "/api/v1"

app = FastAPI(
    title="ToDo API — Матрица Эйзенхауэра",
    description=(
        "Учебное REST API для управления задачами. "
        "Данные проверяются с помощью Pydantic, статистика вынесена "
        "в отдельный маршрутизатор."
    ),
    version="3.0.0",
    contact={"name": STUDENT_NAME},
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


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host="127.0.0.1",
        port=8000,
        reload=True,
    )
