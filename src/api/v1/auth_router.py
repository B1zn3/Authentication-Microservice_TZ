from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from src.dependencies.database_deps import get_db
from src.cruds.user_crud import usercrud
from src.schemas.AuthSchema import UserCreate, UserLogin
from src.services.user_service import UserService
#from utils.create_tokens import hash_password, verify_password, create_access_token, create_refresh_token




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
async def local_login(user: UserLogin, db: AsyncSession = Depends(get_db)):
    try:
        tokens = await UserService(usercrud).login_user(db, user)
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