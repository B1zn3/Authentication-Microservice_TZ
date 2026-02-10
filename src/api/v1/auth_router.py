from fastapi import APIRouter, Depends, HTTPException
from dependencies.database_deps import get_db
from sqlalchemy.ext.asyncio import AsyncSession

from src.cruds.user_crud import usercrud
from src.schemas.AuthSchema import UserCreate
#from utils.create_tokens import hash_password, verify_password, create_access_token, create_refresh_token




auth_router = APIRouter(prefix="/auth")

@auth_router.post('/register_by_local', summary="Register local a new user", tags=["Authentication"])
async def local_register(user: UserCreate, db: AsyncSession = Depends(get_db)):
    new_user = await usercrud.createUser(db, user)
    return {"msg": "User create!", "user":new_user}