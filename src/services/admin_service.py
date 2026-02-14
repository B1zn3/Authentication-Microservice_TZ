from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from src.cruds.admin_crud import AdminCrud
from src.models.model import Role
from src.schemas.AdminSchema import (
    PermissionCreate, PermissionResponse,
    RoleCreate, RoleResponse, RoleUpdate,
    UserResponse, UserRoleAssignment, UserUpdateAdmin
)

class AdminService:
    def __init__(self, admin_crud: AdminCrud):
        self.admin_crud = admin_crud

    def _user_to_response(self, user):
        return UserResponse(
            id=user.id,
            email=user.email,
            is_active=user.is_active,
            created_at=user.created_at,
            updated_at=user.updated_at,
            roles=[role.name for role in user.roles]
        )

    async def get_all_users(
        self,
        db: AsyncSession,
        skip: int = 0,
        limit: int = 100,
        include_inactive: bool = False
    ) -> List[UserResponse]:
        users = await self.admin_crud.get_all_users(db, skip, limit, include_inactive)
        return [self._user_to_response(u) for u in users]

    async def get_user_detail(self, db: AsyncSession, user_id: int) -> UserResponse:
        user = await self.admin_crud.get_user_by_id(db, user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        return self._user_to_response(user)

    async def update_user(
        self,
        db: AsyncSession,
        user_id: int,
        update_data: UserUpdateAdmin
    ) -> UserResponse:
        existing_user = await self.admin_crud.get_user_by_id(db, user_id)
        if not existing_user:
            raise HTTPException(status_code=404, detail="Пользователь не найден")

        if update_data.email and update_data.email != existing_user.email:
            user_with_email = await self.admin_crud.get_user_by_email(db, update_data.email)
            if user_with_email and user_with_email.id != user_id:
                raise HTTPException(
                    status_code=400,
                    detail="Пользователь с таким email уже существует"
                )

        update_dict = update_data.dict(exclude_unset=True)
        if not update_dict:
            raise HTTPException(status_code=400, detail="Нет полей для обновления")

        updated_user = await self.admin_crud.update_user(db, user_id, update_dict)
        return self._user_to_response(updated_user)

    async def delete_user(self, db: AsyncSession, user_id: int) -> None:
        user = await self.admin_crud.get_user_by_id(db, user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        await self.admin_crud.delete_user(db, user_id)

    async def get_all_roles(self, db: AsyncSession) -> List[RoleResponse]:
        roles = await self.admin_crud.get_all_roles(db)
        return [
            RoleResponse(
                id=r.id,
                name=r.name,
                description=r.description,
                permissions=[p.name for p in r.permissions]
            )
            for r in roles
        ]

    async def get_role_by_id(self, db: AsyncSession, role_id: int) -> RoleResponse:
        role = await self.admin_crud.get_role_by_id(db, role_id)
        if not role:
            raise HTTPException(status_code=404, detail="Role not found")
        return RoleResponse(
            id=role.id,
            name=role.name,
            description=role.description,
            permissions=[p.name for p in role.permissions]
        )

    async def create_role(self, db: AsyncSession, role_data: RoleCreate) -> RoleResponse:
        existing = await self.admin_crud.get_role_by_name(db, role_data.name)
        if existing:
            raise HTTPException(status_code=400, detail="Role with this name already exists")
        role = await self.admin_crud.create_role(db, role_data.dict())
        return await self.get_role_by_id(db, role.id)

    async def update_role(
        self,
        db: AsyncSession,
        role_id: int,
        role_data: RoleUpdate
    ) -> RoleResponse:
        existing = await self.admin_crud.get_role_by_id(db, role_id)
        if not existing:
            raise HTTPException(status_code=404, detail="Role not found")
        update_dict = role_data.dict(exclude_unset=True)
        if not update_dict:
            raise HTTPException(status_code=400, detail="No fields to update")
        role = await self.admin_crud.update_role(db, role_id, update_dict)
        return await self.get_role_by_id(db, role_id)

    async def delete_role(self, db: AsyncSession, role_id: int) -> None:
        role = await self.admin_crud.get_role_by_id(db, role_id)
        if not role:
            raise HTTPException(status_code=404, detail="Role not found")
        await self.admin_crud.delete_role(db, role_id)
        return True

    async def get_all_permissions(self, db: AsyncSession) -> List[PermissionResponse]:
        perms = await self.admin_crud.get_all_permissions(db)
        return [PermissionResponse.model_validate(p) for p in perms]

    async def create_permission(self, db: AsyncSession, perm_data: PermissionCreate) -> PermissionResponse:
        existing = await self.admin_crud.get_permission_by_name(db, perm_data.name)
        if existing:
            raise HTTPException(status_code=400, detail="Permission already exists")
        perm = await self.admin_crud.create_permission(db, perm_data.dict())
        return PermissionResponse.model_validate(perm)

    async def delete_permission(self, db: AsyncSession, perm_id: int) -> None:
        perm = await self.admin_crud.get_permission_by_id(db, perm_id)
        if not perm:
            raise HTTPException(status_code=404, detail="Permission not found")
        await self.admin_crud.delete_permission(db, perm_id)

    async def add_permission_to_role(
        self,
        db: AsyncSession,
        role_id: int,
        permission_id: int
    ) -> RoleResponse:
        await self.admin_crud.add_permission_to_role(db, role_id, permission_id)
        return await self.get_role_by_id(db, role_id)

    async def remove_permission_from_role(
        self,
        db: AsyncSession,
        role_id: int,
        permission_id: int
    ) -> RoleResponse:
        await self.admin_crud.remove_permission_from_role(db, role_id, permission_id)
        return await self.get_role_by_id(db, role_id)

    async def assign_role_to_user(
        self,
        db: AsyncSession,
        assignment: UserRoleAssignment
    ) -> UserResponse:
        await self.admin_crud.assign_role_to_user(db, assignment.user_id, assignment.role_ids)
        return await self.get_user_detail(db, assignment.user_id)

    async def remove_role_from_user(
        self,
        db: AsyncSession,
        assignment: UserRoleAssignment
    ) -> UserResponse:
        await self.admin_crud.remove_user_roles(db, assignment.user_id, assignment.role_ids)
        return await self.get_user_detail(db, assignment.user_id)


async def get_admin_service():
    admin_crud = AdminCrud(Role) 
    return AdminService(admin_crud)