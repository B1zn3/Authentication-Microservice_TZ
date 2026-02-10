from src.cruds.base_crud import BaseCrud
from src.models.model import Users
from sqlalchemy.future import select


class UserCrud(BaseCrud):
    def __init__(self, model):
        super().__init__(model)

    async def createUser(self, db, obj_data):
        return await self.create(db, obj_data)
    
    async def get_User_By_Email(self, db, email: str):
        result = await db.execute(select(self.model).filter(self.model.email == email))
        return result.scalars().first()
    
    
usercrud = UserCrud(model=Users)