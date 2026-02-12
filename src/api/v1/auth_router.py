from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.dependencies.database_deps import get_db
from src.cruds.user_crud import usercrud
from src.schemas.AuthSchema import UserCreate, UserLogin, TokenResponse, RefreshTokenRequest
from src.services.user_service import UserService

from src.cache.redis_client import RedisClient
from src.dependencies.auth_deps import get_redis_service




auth_router = APIRouter(prefix="/auth")

@auth_router.post('/register', summary="Register a new user", tags=["Authentication"])
async def local_register(user: UserCreate, db: AsyncSession = Depends(get_db)):
    try:
        await UserService(usercrud).create_user(db, user)

        return {"msg": "User create success!"}
    except HTTPException:
        await db.rollback()
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f'Ошибка регистрации: {str(e)}'
        )

@auth_router.post('/login', summary="Login user", tags=["Authentication"])
async def local_login(user: UserLogin, 
                      db: AsyncSession = Depends(get_db),
                      redis_client: RedisClient = Depends(get_redis_service)
                      ):
    try:
        tokens = await UserService(usercrud).login_user(db, user, redis_client)
        return {
            "msg": "User login success!",
            "access_token": tokens.access_token,
            "refresh_token": tokens.refresh_token,
        }
        
    except HTTPException:
        await db.rollback()
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f'Ошибка логина: {str(e)}'
        )
    
@auth_router.post(
    "/refresh",
    response_model=TokenResponse,
    summary="Обновление access токена",
    tags=["Authentication"]
)
async def refresh(
    refresh_request: RefreshTokenRequest,
    db: AsyncSession = Depends(get_db),
    redis_client: RedisClient = Depends(get_redis_service)
):
    try:
        tokens = await UserService(usercrud).refresh_tokens(
            refresh_request.refresh_token,
            db,
            redis_client
        )
        return tokens
        
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ошибка при обновлении токена: {str(e)}"
        )


