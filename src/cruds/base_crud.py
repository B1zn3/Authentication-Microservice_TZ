from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

class BaseCrud():
    def __init__(self, model):
        self.model = model

    async def get(self, db: AsyncSession, id: int):
        result = await db.execute(select(self.model).filter(self.model.id == id))
        return result.scalars().first()
    
    async def get_all(self, db: AsyncSession):
        result = await db.execute(select(self.model))
        return result.scalars().all()
    
    async def create(self, db: AsyncSession, obj_data):
        job_data = self.model(**obj_data.dict())

        db.add(job_data)
        await db.commit()
        await db.refresh(job_data)
    
        return job_data
    
    async def update(self, db: AsyncSession, obj_data, id):
        db_obj = await self.get(db, id)
        

        if db_obj:
            job_data = obj_data.dict()
            for key, value in job_data.items():
                setattr(db_obj, key, value)

            await db.commit()
            await db.refresh(db_obj) 

        return db_obj   
    
    async def delete(self,  db: AsyncSession, id):
        db_obj = await self.get(db, id)
        if db_obj:
            await db.delete(db_obj)
            await db.commit 