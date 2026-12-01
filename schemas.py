from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, StrictBool, model_validator


class TaskBase(BaseModel):
    title: str = Field(
        ...,
        min_length=3,
        max_length=100,
        description="Название задачи длиной от 3 до 100 символов",
        examples=["Подготовить отчёт"],
    )
    description: str = Field(
        default="",
        max_length=500,
        description="Описание задачи, не более 500 символов",
        examples=["Подготовить и проверить итоговый документ"],
    )
    is_important: StrictBool = Field(
        ...,
        description="Важность задачи. Допускаются true или false",
        examples=[True],
    )
    is_urgent: StrictBool = Field(
        ...,
        description="Срочность задачи. Допускаются true или false",
        examples=[True],
    )


class TaskCreate(TaskBase):
    model_config = ConfigDict(extra="forbid")


class TaskUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: Optional[str] = Field(
        default=None,
        min_length=3,
        max_length=100,
        description="Новое название задачи",
    )
    description: Optional[str] = Field(
        default=None,
        max_length=500,
        description="Новое описание задачи",
    )
    is_important: Optional[StrictBool] = Field(
        default=None,
        description="Новая важность задачи",
    )
    is_urgent: Optional[StrictBool] = Field(
        default=None,
        description="Новая срочность задачи",
    )
    completed: Optional[StrictBool] = Field(
        default=None,
        description="Новый статус выполнения",
    )

    @model_validator(mode="after")
    def validate_update_fields(self):
        if not self.model_fields_set:
            raise ValueError("Необходимо передать хотя бы одно поле для обновления")
        for field_name in self.model_fields_set:
            if getattr(self, field_name) is None:
                raise ValueError(f"Поле '{field_name}' не может быть null")
        return self


class TaskResponse(TaskBase):
    model_config = ConfigDict(from_attributes=True)

    id: int = Field(..., description="Уникальный идентификатор задачи", examples=[1])
    quadrant: str = Field(
        ...,
        description="Квадрант матрицы Эйзенхауэра: Q1, Q2, Q3 или Q4",
        examples=["Q1"],
    )
    completed: bool = Field(default=False, description="Статус выполнения задачи")
    created_at: datetime = Field(..., description="Дата и время создания задачи")
    completed_at: Optional[datetime] = Field(
        default=None,
        description="Дата и время завершения задачи; null, если задача не выполнена",
    )
