from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from dependencies import get_current_admin
from models import Task, User
from schemas_auth import AdminUserResponse

router = APIRouter(prefix="/admin", tags=["Администрирование"])


@router.get(
    "/users",
    response_model=list[AdminUserResponse],
    summary="Список пользователей и количество их задач (только admin)",
)
async def get_users_with_task_counts(
    _admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
) -> list[AdminUserResponse]:
    result = await db.execute(
        select(
            User.id,
            User.nickname,
            User.email,
            User.role,
            func.count(Task.id).label("task_count"),
        )
        .outerjoin(Task, Task.user_id == User.id)
        .group_by(User.id)
        .order_by(User.id)
    )
    return [
        AdminUserResponse(
            id=row.id,
            nickname=row.nickname,
            email=row.email,
            role=row.role.value,
            task_count=row.task_count,
        )
        for row in result.all()
    ]
