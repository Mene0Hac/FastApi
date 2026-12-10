from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from auth_utils import create_access_token, get_password_hash, verify_password
from database import get_db
from dependencies import get_current_user
from models import User, UserRole
from schemas_auth import ChangePasswordRequest, Token, UserCreate, UserResponse

router = APIRouter(prefix="/auth", tags=["Аутентификация"])


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Зарегистрировать пользователя",
)
async def register(user_data: UserCreate, db: AsyncSession = Depends(get_db)) -> User:
    email = str(user_data.email).strip().lower()
    nickname = user_data.nickname.strip()

    existing_email = await db.scalar(
        select(User.id).where(func.lower(User.email) == email)
    )
    if existing_email is not None:
        raise HTTPException(status_code=400, detail="Пользователь с таким email уже существует")

    existing_nickname = await db.scalar(
        select(User.id).where(func.lower(User.nickname) == nickname.lower())
    )
    if existing_nickname is not None:
        raise HTTPException(
            status_code=400,
            detail="Пользователь с таким никнеймом уже существует",
        )

    user = User(
        nickname=nickname,
        email=email,
        hashed_password=get_password_hash(user_data.password),
        role=UserRole.USER,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


@router.post("/login", response_model=Token, summary="Войти и получить JWT-токен")
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db),
) -> dict:
    # В OAuth2PasswordRequestForm поле username содержит email.
    email = form_data.username.strip().lower()
    result = await db.execute(select(User).where(func.lower(User.email) == email))
    user = result.scalar_one_or_none()
    if user is None or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверный email или пароль",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = create_access_token(
        data={"sub": str(user.id), "role": user.role.value}
    )
    return {"access_token": access_token, "token_type": "bearer"}


@router.get("/me", response_model=UserResponse, summary="Информация о текущем пользователе")
async def get_me(current_user: User = Depends(get_current_user)) -> User:
    return current_user


@router.patch("/change-password", summary="Сменить пароль текущего пользователя")
async def change_password(
    password_data: ChangePasswordRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    if not verify_password(password_data.old_password, current_user.hashed_password):
        raise HTTPException(status_code=400, detail="Старый пароль указан неверно")
    if password_data.old_password == password_data.new_password:
        raise HTTPException(
            status_code=400,
            detail="Новый пароль должен отличаться от старого",
        )

    current_user.hashed_password = get_password_hash(password_data.new_password)
    await db.commit()
    return {"message": "Пароль успешно изменен"}
