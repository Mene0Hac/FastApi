from datetime import date, datetime
from pydantic import BaseModel, ConfigDict, Field, StrictBool, model_validator


class TaskCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str = Field(..., min_length=3, max_length=100)
    description: str | None = Field(default="", max_length=500)
    is_important: StrictBool
    deadline_at: date | None = Field(
        default=None,
        description="Плановая дата выполнения в формате YYYY-MM-DD. Можно не указывать.",
        examples=["2026-12-10", None],
    )


class TaskUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str | None = Field(default=None, min_length=3, max_length=100)
    description: str | None = Field(default=None, max_length=500)
    is_important: StrictBool | None = None
    deadline_at: date | None = Field(
        default=None,
        description="Новая дата YYYY-MM-DD; null удаляет дедлайн.",
    )
    completed: StrictBool | None = None

    @model_validator(mode="after")
    def validate_update_fields(self):
        if not self.model_fields_set:
            raise ValueError("Необходимо передать хотя бы одно поле для обновления")
        for field_name in self.model_fields_set:
            if field_name != "deadline_at" and getattr(self, field_name) is None:
                raise ValueError(f"Поле '{field_name}' не может быть null")
        return self


class TaskResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str | None = None
    is_important: bool
    is_urgent: bool = Field(description="Срочно, если до дедлайна осталось не более 3 дней")
    deadline_at: date | None = None
    days_until_deadline: int | None = Field(
        default=None, description="Количество календарных дней до дедлайна; отрицательное число - просрочка"
    )
    
    days_remaining: int | None = None
    status_message: str | None = None
    quadrant: str
    completed: bool
    created_at: datetime
    completed_at: datetime | None = None
    user_id: int = Field(description="ID пользователя-владельца задачи")


class TimingStatsResponse(BaseModel):
    completed_on_time: int = Field(description="Количество задач, завершенных в срок")
    completed_late: int = Field(description="Количество задач, завершенных с нарушением сроков")
    on_plan_pending: int = Field(description="Количество незавершенных задач, выполняемых по плану")
    overtime_pending: int = Field(description="Количество просроченных незавершенных задач")
