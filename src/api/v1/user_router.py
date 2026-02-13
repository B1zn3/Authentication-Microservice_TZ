from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession
from src.cache.redis_client import RedisClient
from src.cruds import user_crud
from src.dependencies.auth_deps import get_redis_service
from src.dependencies.database_deps import get_db
from src.models.model import Users
from src.schemas.UserSchema import (
    DeleteResponse, LogoutResponse, UpdateEmailResponse,
    UpdatePasswordResponse, UserRead, UserUpdate,
    UserUpdateEmail, UserUpdatePassword
)
from src.services.user_service import UserService
from src.cruds.user_crud import usercrud
from src.dependencies.auth_deps import require_permission

security = HTTPBearer(auto_error=False)

user_router = APIRouter(prefix="/user")


@user_router.post(
    "/logout/user",
    response_model=LogoutResponse,
    summary="Выход пользователя",
    tags=["User_operation"]
)
async def logout(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    current_user: Users = Depends(require_permission("read:profile_own")),
    redis_client: RedisClient = Depends(get_redis_service)
):
    try:
        if credentials:
            access_token = credentials.credentials
            await UserService(user_crud).logout_user(
                current_user.id,
                access_token,
                redis_client
            )
        return LogoutResponse()
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ошибка при выходе: {str(e)}"
        )


@user_router.get(
    "/me",
    summary="Получение данных текущего пользователя",
    tags=["User_operation"]
)
async def get_me(
    current_user: Users = Depends(require_permission("read:profile_own")),
):
    try:
        return {
            "user": UserRead.model_validate(current_user)
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ошибка при получении данных пользователя: {str(e)}"
        )


@user_router.post(
    "/delete/user",
    response_model=DeleteResponse,
    summary="Удаление аккаунта",
    tags=["User_operation"]
)
async def delete_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    current_user: Users = Depends(require_permission("delete:profile_own")),  
    redis_client: RedisClient = Depends(get_redis_service),
    db: AsyncSession = Depends(get_db)
):
    try:
        if credentials:
            await UserService(usercrud).delete_user(current_user.id, db)      
            access_token = credentials.credentials
            await UserService(usercrud).logout_user(
                current_user.id,
                access_token,
                redis_client
            )
        return DeleteResponse()
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ошибка удаления аккаунта: {str(e)}"
        )


@user_router.put(
    "/update/user",
    response_model=UserRead,
    summary="Изменение ФИО аккаунта",
    tags=["User_operation"]
)
async def update_user(
    user: UserUpdate,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    current_user: Users = Depends(require_permission("update:profile_own")),
    db: AsyncSession = Depends(get_db)
):
    try:
        if credentials:
            user_data = await UserService(usercrud).update_user(current_user.id, db, user)  
        return UserRead.model_validate(user_data)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ошибка изменения ФИО: {str(e)}"
        )


@user_router.put(
    "/update_password/user",
    response_model=UpdatePasswordResponse,
    summary="Изменение пароля аккаунта",
    tags=["User_operation"]
)
async def update_password(
    password_data: UserUpdatePassword,                    
    credentials: HTTPAuthorizationCredentials = Depends(security),
    current_user: Users = Depends(require_permission("update:profile_own")), 
    db: AsyncSession = Depends(get_db)
):
    try:
        if credentials:
            await UserService(usercrud).update_user_password(
                current_user.id,
                db,
                password_data                             
            )
        return UpdatePasswordResponse()
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ошибка изменения пароля: {str(e)}"
        )


@user_router.put(
    "/update_email/user",
    response_model=UpdateEmailResponse,
    summary="Изменение email аккаунта",
    tags=["User_operation"]
)
async def update_email(
    email_data: UserUpdateEmail,                          
    credentials: HTTPAuthorizationCredentials = Depends(security),
    current_user: Users = Depends(require_permission("update:profile_own")),  
    db: AsyncSession = Depends(get_db)
):
    try:
        if credentials:
            await UserService(usercrud).update_user_email(
                current_user.id,
                db,
                email_data                               
            )
        return UpdateEmailResponse()
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ошибка изменения email: {str(e)}"
        )