from datetime import date, datetime
from sqlalchemy import Boolean, CheckConstraint, Date, DateTime, Integer, String, Text, func, text
from sqlalchemy.orm import Mapped, mapped_column

from database import Base
from utils import calculate_days_until_deadline, calculate_status_message


class Task(Base):
    __tablename__ = "tasks"
    __table_args__ = (
        CheckConstraint("quadrant IN ('Q1', 'Q2', 'Q3', 'Q4')", name="ck_tasks_quadrant"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(256), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_important: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False, server_default=text("false")
    )
    deadline_at: Mapped[date | None] = mapped_column(Date, nullable=True, index=True)
    is_urgent: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False, server_default=text("false")
    )
    quadrant: Mapped[str] = mapped_column(String(2), nullable=False, default="Q4")
    completed: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False, server_default=text("false")
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    @property
    def days_until_deadline(self) -> int | None:
        return calculate_days_until_deadline(self.deadline_at)

    @property
    def days_remaining(self) -> int | None:
        return self.days_until_deadline

    @property
    def status_message(self) -> str:
        return calculate_status_message(self.deadline_at)

    def __repr__(self) -> str:
        return (
            f"<Task(id={self.id}, title={self.title!r}, quadrant={self.quadrant!r}, "
            f"deadline_at={self.deadline_at!r})>"
        )
