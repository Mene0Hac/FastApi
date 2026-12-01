from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, StrictBool


Quadrant = Literal["Q1", "Q2", "Q3", "Q4"]
TaskStatus = Literal["completed", "pending"]


class TaskCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str = Field(
        ...,
        min_length=3,
        max_length=100,
        description="Название задачи: от 3 до 100 символов",
        examples=["Подготовить отчёт"],
    )
    is_important: StrictBool = Field(
        ...,
        description="Важная ли задача. Допускаются только true или false",
        examples=[True],
    )
    description: str = Field(
        default="",
        max_length=500,
        description="Описание задачи, не более 500 символов",
    )
    quadrant: Quadrant = Field(
        default="Q2",
        description="Квадрант матрицы Эйзенхауэра",
    )
    status: TaskStatus = Field(
        default="pending",
        description="Статус выполнения задачи",
    )


class TaskResponse(TaskCreate):
    id: int
