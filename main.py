from fastapi import FastAPI

from routers.stats import router as stats_router
from routers.tasks import router as tasks_router

STUDENT_NAME = "Isaev Leonid"


app = FastAPI(
    title="ToDo API — Матрица Эйзенхауэра",
    description=(
        "Учебное API для создания, хранения, поиска и классификации задач "
        "по матрице Эйзенхауэра. Входные данные проверяются моделями Pydantic."
    ),
    version="2.0.0",
    contact={"name": STUDENT_NAME},
)

app.include_router(stats_router)
app.include_router(tasks_router)


@app.get("/", summary="Информация об API", tags=["Общая информация"])
async def get_api_info() -> dict:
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


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
    )
