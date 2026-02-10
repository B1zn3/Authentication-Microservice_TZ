from src.schemas.AuthSchema import UserCreate, UserResponse
from src.cruds.user_crud import UserCrud
from src.services.auth_service import AuthService




class UserService:
    def __init__(self, user_crud: UserCrud):
        self.user_crud = user_crud
    
    async def create_user(self, db, user_data: UserCreate) -> UserCreate:
        hashed_password = AuthService.get_password_hash(user_data.password_hash)
        user_to_create = user_data.dict(exclude={"password"})
        user_to_create["password_hash"] = hashed_password
        
        new_user = await self.user_crud.createUser(db, user_to_create)
        return UserResponse.model_validate(new_user)

