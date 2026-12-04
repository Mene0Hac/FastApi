from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, StrictBool, model_validator


class TaskBase(BaseModel):
    title: str = Field(..., min_length=3, max_length=100)
    description: str | None = Field(default="", max_length=500)
    is_important: StrictBool
    is_urgent: StrictBool


class TaskCreate(TaskBase):
    model_config = ConfigDict(extra="forbid")


class TaskUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str | None = Field(default=None, min_length=3, max_length=100)
    description: str | None = Field(default=None, max_length=500)
    is_important: StrictBool | None = None
    is_urgent: StrictBool | None = None
    completed: StrictBool | None = None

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

    id: int
    quadrant: str
    completed: bool
    created_at: datetime
    completed_at: datetime | None = None
