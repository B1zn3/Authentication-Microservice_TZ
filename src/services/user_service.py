from src.schemas.AuthSchema import UserCreate, UserResponse, UserLogin, TokenResponse
from src.cruds.user_crud import UserCrud
from src.services.auth_service import AuthService
from src.utils.auth_utils import JWTToken
from fastapi import HTTPException



class UserService:
    def __init__(self, user_crud: UserCrud):
        self.user_crud = user_crud
    
    async def create_user(self, db, user_data: UserCreate) -> UserResponse:
        if await self.user_crud.get_User_By_Email(db, user_data.email):
            raise HTTPException(status_code=401, detail="Пользователь с таким email уже существует!")
        
        hashed_password = AuthService.get_password_hash(user_data.password_hash)
        user_to_create = user_data.dict(exclude={"password"})
        user_to_create["password_hash"] = hashed_password
        
        new_user = await self.user_crud.createUser(db, user_to_create)
        return UserResponse.model_validate(new_user)
    
    async def login_user(self, db, user_data: UserLogin) -> TokenResponse:
        user_db_data = await self.user_crud.get_User_By_Email(db, user_data.email)
        if not user_db_data:
            raise HTTPException(status_code=401, detail="Пользователь с таким email не найден!")

        if not AuthService.verify_password(user_data.password_hash, user_db_data.password_hash):
            raise HTTPException(status_code=401, detail="Неверный пароль или email!")
        
        tokens = {
            "access_token": JWTToken.create_access_token({"sub": str(user_db_data.id), "email": user_db_data.email, "first_name": user_db_data.first_name, "last_name": user_db_data.last_name}),
            "refresh_token": JWTToken.create_refresh_token({"sub": str(user_db_data.id)})
        }
       

        
        return TokenResponse.model_validate(tokens)

