# src/cruds/admin_crud.py
from sqlalchemy import select, update, delete
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from typing import List, Optional
from src.cruds.base_crud import BaseCrud
from src.models.model import Users, Role, Permission

class AdminCrud(BaseCrud):
    def __init__(self, model):
        super().__init__(model)

    async def get_all_roles(self, db: AsyncSession) -> List[Role]:
        result = await db.execute(
            select(self.model).options(selectinload(self.model.permissions))
        )
        return result.scalars().all()

    async def get_role_by_id(self, db: AsyncSession, role_id: int) -> Optional[Role]:
        result = await db.execute(
            select(self.model)
            .where(self.model.id == role_id)
            .options(selectinload(self.model.permissions))
        )
        return result.scalar_one_or_none()

    async def get_role_by_name(self, db: AsyncSession, name: str) -> Optional[Role]:
        result = await db.execute(select(Role).where(Role.name == name))
        return result.scalar_one_or_none()

    async def get_roles_by_ids(self, db: AsyncSession, role_ids: List[int]) -> List[Role]:
        if not role_ids:
            return []
        result = await db.execute(
            select(Role).where(Role.id.in_(role_ids))
        )
        return result.scalars().all()

    async def create_role(self, db: AsyncSession, role_data: dict) -> Role:
        role = self.model(**role_data)
        db.add(role)
        await db.commit()
        await db.refresh(role)
        return role

    async def update_role(self, db: AsyncSession, role_id: int, update_data: dict) -> Optional[Role]:
        await db.execute(
            update(self.model)
            .where(self.model.id == role_id)
            .values(**update_data)
        )
        await db.commit()
        return await self.get_role_by_id(db, role_id)

    async def delete_role(self, db: AsyncSession, role_id: int) -> None:
        await db.execute(delete(self.model).where(self.model.id == role_id))
        await db.commit()

    async def get_all_permissions(self, db: AsyncSession) -> List[Permission]:
        result = await db.execute(select(Permission))
        return result.scalars().all()

    async def get_permission_by_id(self, db: AsyncSession, perm_id: int) -> Optional[Permission]:
        result = await db.execute(select(Permission).where(Permission.id == perm_id))
        return result.scalar_one_or_none()

    async def get_permission_by_name(self, db: AsyncSession, name: str) -> Optional[Permission]:
        result = await db.execute(select(Permission).where(Permission.name == name))
        return result.scalar_one_or_none()

    async def create_permission(self, db: AsyncSession, perm_data: dict) -> Permission:
        perm = Permission(**perm_data)
        db.add(perm)
        await db.commit()
        await db.refresh(perm)
        return perm

    async def delete_permission(self, db: AsyncSession, perm_id: int) -> None:
        await db.execute(delete(Permission).where(Permission.id == perm_id))
        await db.commit()

    async def add_permission_to_role(self, db: AsyncSession, role_id: int, permission_id: int) -> None:
        role = await self.get_role_by_id(db, role_id)
        perm = await self.get_permission_by_id(db, permission_id)
        if role and perm:
            role.permissions.append(perm)
            await db.commit()

    async def remove_permission_from_role(self, db: AsyncSession, role_id: int, permission_id: int) -> None:
        role = await self.get_role_by_id(db, role_id)
        if role:
            role.permissions = [p for p in role.permissions if p.id != permission_id]
            await db.commit()

    async def get_all_users(
        self,
        db: AsyncSession,
        skip: int = 0,
        limit: int = 100,
        include_inactive: bool = False
    ) -> List[Users]:
        query = select(Users).offset(skip).limit(limit)
        if not include_inactive:
            query = query.where(Users.is_active == True)
        query = query.options(selectinload(Users.roles))
        result = await db.execute(query)
        return result.scalars().all()

    async def get_user_by_id(self, db: AsyncSession, user_id: int) -> Optional[Users]:
        result = await db.execute(
            select(Users)
            .where(Users.id == user_id)
            .options(selectinload(Users.roles))
        )
        return result.scalar_one_or_none()

    async def get_user_by_email(self, db: AsyncSession, email: str) -> Optional[Users]:
        result = await db.execute(
            select(Users).where(Users.email == email)
        )
        return result.scalar_one_or_none()

    async def update_user(self, db: AsyncSession, user_id: int, update_data: dict) -> Optional[Users]:
        await db.execute(
            update(Users)
            .where(Users.id == user_id)
            .values(**update_data)
        )
        await db.commit()
        return await self.get_user_by_id(db, user_id)

    async def delete_user(self, db: AsyncSession, user_id: int) -> None:
        await db.execute(delete(Users).where(Users.id == user_id))
        await db.commit()

    async def set_user_roles(self, db: AsyncSession, user_id: int, role_ids: List[int]) -> None:
        user = await self.get_user_by_id(db, user_id)
        if not user:
            return
        roles = await self.get_roles_by_ids(db, role_ids)
        user.roles = roles
        await db.commit()

    async def remove_user_roles(self, db: AsyncSession, user_id: int, role_ids: List[int]) -> None:
        user = await self.get_user_by_id(db, user_id)
        if user:
            user.roles = [r for r in user.roles if r.id not in role_ids]
            await db.commit()

    async def assign_role_to_user(self, db: AsyncSession, user_id: int, role_ids: List[int]) -> None:
        await self.set_user_roles(db, user_id, role_ids)

    async def remove_role_from_user(self, db: AsyncSession, user_id: int, role_ids: List[int]) -> None:
        await self.remove_user_roles(db, user_id, role_ids)