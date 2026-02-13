from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.schemas.AuthSchema import UserCreate, UserResponse, UserLogin, TokenResponse
from src.schemas.UserSchema import UserUpdate, UserUpdateEmail, UserUpdatePassword
from src.cruds.user_crud import UserCrud
from src.services.auth_service import AuthService
from src.utils.auth_utils import JWTToken

from src.cache.redis_client import RedisClient

class UserService:
    def __init__(self, user_crud: UserCrud):
        self.user_crud = user_crud
    
    async def create_user(self,
                        db: AsyncSession, 
                        user_data: UserCreate) -> UserResponse:
        if await self.user_crud.get_User_By_Email(db, user_data.email):
            raise HTTPException(status_code=401, detail="Пользователь с таким email уже существует!")
    
        
        hashed_password = AuthService.get_password_hash(user_data.password_hash)
        user_to_create = user_data.dict(exclude={"password"})
        user_to_create["password_hash"] = hashed_password
        
        new_user = await self.user_crud.createUser(db, user_to_create)
        return UserResponse.model_validate(new_user)
    
    async def login_user(self,
                        db: AsyncSession, 
                        user_data: UserLogin,
                        redis_client: RedisClient) -> TokenResponse:
        user_db_data = await self.user_crud.get_User_By_Email(db, user_data.email)
        if not user_db_data:
            raise HTTPException(status_code=401, detail="Пользователь с таким email не найден!")

        if not user_db_data.is_active:
            raise HTTPException(status_code=401, detail="Пользователь не существует или удален")

        if not AuthService.verify_password(user_data.password_hash, user_db_data.password_hash):
            raise HTTPException(status_code=401, detail="Неверный пароль или email!")
        

        tokens = {
            "access_token": JWTToken.create_access_token({"sub": str(user_db_data.id), "email": user_db_data.email, "first_name": user_db_data.first_name, "last_name": user_db_data.last_name}),
            "refresh_token": JWTToken.create_refresh_token({"sub": str(user_db_data.id)})
        }
       
        await redis_client.save_refresh_token(str(user_db_data.id), tokens['refresh_token'])

        return TokenResponse.model_validate(tokens)

    async def refresh_tokens(
        self,
        refresh_token: str,
        db: AsyncSession,
        redis_client: RedisClient
    ) -> TokenResponse:
        payload = JWTToken.verify_refresh_token(refresh_token)
        if not payload:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Недействительный refresh токен"
            )
        
        user_id = payload.get("sub")
        
        stored_token = await redis_client.get_refresh_token(user_id)
        if not stored_token or stored_token != refresh_token:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Refresh токен не найден или устарел"
            )
        
        user = await self.user_crud.get(db, int(user_id))
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Пользователь не найден"
            )
    
        new_access_token = JWTToken.create_access_token({
            "sub": str(user.id),
            "email": user.email,
            "first_name": user.first_name,
            "last_name": user.last_name
        })
        
        new_refresh_token = JWTToken.create_refresh_token({
            "sub": str(user.id)
        })
        
        await redis_client.save_refresh_token(str(user.id), new_refresh_token)
        
        return TokenResponse(
            access_token=new_access_token,
            refresh_token=new_refresh_token
        )
    
    async def logout_user(
        self,
        user_id: str,
        access_token: str,
        redis_client: RedisClient
    ) -> bool:
        await redis_client.delete_refresh_token(user_id)
        await redis_client.add_to_blacklist(access_token)
        return True
    
    async def delete_user(
        self,
        user_id: str,
        db: AsyncSession,
    ) -> bool:
        await self.user_crud.delete_user(db=db, user_id=user_id)
        return True
    
    async def update_user(
        self,
        user_id: str,
        db: AsyncSession,
        user_data: UserUpdate 
    ) -> bool:
        user = await self.user_crud.update(db=db, id=user_id, obj_data=user_data)
        return user
    
    async def update_user_password(
        self,
        user_id: str,
        db: AsyncSession,
        user_data: UserUpdatePassword
    ) -> bool:
        user_db_data = await self.user_crud.get(db, user_id)
        if AuthService.verify_password(user_data.password_hash, user_db_data.password_hash):
            new_password_hash = AuthService.get_password_hash(user_data.new_password)
            await self.user_crud.update_password(db, user_id, new_password_hash)
            return True
        raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Неверный пароль"
            ) 
    
    async def update_user_email(
        self,
        user_id: str,
        db: AsyncSession,
        user_data: UserUpdateEmail
    ) -> bool:
        user_db_data = await self.user_crud.get(db, user_id)
        if AuthService.verify_password(user_data.password_hash, user_db_data.password_hash):
            await self.user_crud.update_email(db, user_id, user_data.new_email)
            return True
        raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Неверный пароль"
            ) 