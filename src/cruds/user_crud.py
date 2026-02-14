from src.cruds.base_crud import BaseCrud
from src.models.model import Users
from sqlalchemy.future import select
from sqlalchemy import select
from src.models.model import Role
from sqlalchemy.ext.asyncio import AsyncSession
from src.schemas.AuthSchema import UserCreate

class UserCrud(BaseCrud):
    def __init__(self, model):
        super().__init__(model)

    async def createUser(self, db: AsyncSession, obj_data: UserCreate):
    
        new_user = await self.create(db, obj_data)
        
        await db.refresh(new_user, ["roles"])
        role_stmt = select(Role).where(Role.name == "user")
        role_result = await db.execute(role_stmt)
        user_role = role_result.scalar_one_or_none()
        if not user_role:
            user_role = Role(name="user", description="Обычный пользователь")
            db.add(user_role)
            await db.flush()
        new_user.roles.append(user_role)

        await db.commit()
        await db.refresh(new_user, ["roles"])
        return new_user
    
    async def get_User_By_Email(self, db: AsyncSession, email: str):
        user = await db.execute(select(self.model).filter(self.model.email == email))
        return user.scalars().first()
    
    async def delete_user(self, db: AsyncSession, user_id: int):
        user = await self.get(db, user_id)
        user.is_active = False

        await db.commit()
        await db.refresh(user)
        return True
    
    async def update_password(self, db: AsyncSession, id: int, new_password: str):
        user = await self.get(db, id)
        user.password_hash = new_password

        await db.commit()
        await db.refresh(user)
        return True
    
    async def update_email(self, db: AsyncSession, id: int, new_email: str):
        user = await self.get(db, id)
        user.email = new_email

        await db.commit()
        await db.refresh(user)
        return True
    
    
usercrud = UserCrud(model=Users)