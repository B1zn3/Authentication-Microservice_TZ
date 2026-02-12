from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession
from src.cache.redis_client import RedisClient
from src.cruds import user_crud
from src.dependencies.auth_deps import get_current_user, get_redis_service
from src.dependencies.database_deps import get_db
from src.schemas.UserSchema import DeleteResponse, LogoutResponse, UserRead, UserUpdate
from src.services.user_service import UserService
from src.cruds.user_crud import usercrud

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
    current_user: dict = Depends(get_current_user),
    redis_client: RedisClient = Depends(get_redis_service)
):
    try:
        if credentials:
            access_token = credentials.credentials
            await UserService(user_crud).logout_user(
                current_user["id"],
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
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    try:
        user = await usercrud.get(db, int(current_user["id"]))
        
        
        return {
            "user": UserRead.model_validate(user)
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
    current_user: dict = Depends(get_current_user),
    redis_client: RedisClient = Depends(get_redis_service),
    db: AsyncSession = Depends(get_db)
):
    try:
        if credentials:
            await UserService(usercrud).delete_user(int(current_user["id"]), db)
            access_token = credentials.credentials
            await UserService(usercrud).logout_user(
                current_user["id"],
                access_token,
                redis_client
            )
        
        return DeleteResponse()
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ошибка при выходе: {str(e)}"
        )

@user_router.put(
    "/update/user",
    response_model=UserUpdate,
    summary="Изменение ФИО аккаунта", 
    tags=["User_operation"]
)
async def update_user(
    user: UserUpdate,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    try:
        if credentials:
            user = await UserService(usercrud).update_user(int(current_user["id"]), db, user)

        return UserRead.model_validate(user)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ошибка при выходе: {str(e)}"
        )