from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from src.services.admin_service import AdminService, get_admin_service
from src.dependencies.database_deps import get_db
from src.dependencies.auth_deps import require_permission
from src.schemas.AdminSchema import (
    DeletePermissionResponse, DeleteRoleResponse, DeleteUserResponse, RoleCreate, RoleResponse, RoleUpdate,
    PermissionCreate, PermissionResponse,
    UserResponse, UserUpdateAdmin,
    UserRoleAssignment, RolePermissionAssignment
)

admin_router = APIRouter(prefix="/admin", tags=["Administration"])


@admin_router.get(
    "/users",
    response_model=List[UserResponse],
    summary="Получить всех пользователей",
    description="Возвращает список пользователей с пагинацией. Требуется право 'manage:users'."
)
async def get_all_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    include_inactive: bool = False,
    db: AsyncSession = Depends(get_db),
    admin_service: AdminService = Depends(get_admin_service),
    _ = Depends(require_permission("manage:users"))
):
    try:
        return await admin_service.get_all_users(db, skip, limit, include_inactive)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Внутренняя ошибка сервера: {str(e)}")


@admin_router.get(
    "/users/{user_id}",
    response_model=UserResponse,
    summary="Получить пользователя по ID",
    description="Детальная информация о пользователе. Требуется право 'manage:users'."
)
async def get_user_detail(
    user_id: int,
    db: AsyncSession = Depends(get_db),
    admin_service: AdminService = Depends(get_admin_service),
    _ = Depends(require_permission("manage:users"))
):
    try:
        return await admin_service.get_user_detail(db, user_id)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Внутренняя ошибка сервера: {str(e)}")


@admin_router.patch(
    "/users/update/{user_id}",
    response_model=UserResponse,
    summary="Обновить пользователя",
    description="Обновляет только переданные поля. Требуется право 'manage:users'."
)
async def update_user(
    user_id: int,
    update_data: UserUpdateAdmin,
    db: AsyncSession = Depends(get_db),
    admin_service: AdminService = Depends(get_admin_service),
    _ = Depends(require_permission("manage:users"))
):
    try:
        return await admin_service.update_user(db, user_id, update_data)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Внутренняя ошибка сервера: {str(e)}")


@admin_router.delete(
    "/users/delete/{user_id}",
    summary="Удалить пользователя",
    response_model=DeleteUserResponse,
    description="Полное удаление пользователя. Требуется право 'manage:users'."
)
async def delete_user(
    user_id: int,
    db: AsyncSession = Depends(get_db),
    admin_service: AdminService = Depends(get_admin_service),
    _ = Depends(require_permission("manage:users"))
):
    try:
        await admin_service.delete_user(db, user_id)
        return DeleteUserResponse()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Внутренняя ошибка сервера: {str(e)}")


@admin_router.get(
    "/roles",
    response_model=List[RoleResponse],
    summary="Получить все роли",
    description="Возвращает все роли с их разрешениями. Требуется право 'manage:roles'."
)
async def get_roles(
    db: AsyncSession = Depends(get_db),
    admin_service: AdminService = Depends(get_admin_service),
    _ = Depends(require_permission("manage:roles"))
):
    try:
        return await admin_service.get_all_roles(db)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Внутренняя ошибка сервера: {str(e)}")


@admin_router.post(
    "/roles/create_role",
    response_model=RoleResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Создать роль",
    description="Создаёт новую роль. Требуется право 'manage:roles'."
)
async def create_role(
    role_data: RoleCreate,
    db: AsyncSession = Depends(get_db),
    admin_service: AdminService = Depends(get_admin_service),
    _ = Depends(require_permission("manage:roles"))
):
    try:
        return await admin_service.create_role(db, role_data)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Внутренняя ошибка сервера: {str(e)}")


@admin_router.patch(
    "/roles/update/{role_id}",
    response_model=RoleResponse,
    summary="Обновить роль",
    description="Обновляет существующую роль. Требуется право 'manage:roles'."
)
async def update_role(
    role_id: int,
    role_data: RoleUpdate,
    db: AsyncSession = Depends(get_db),
    admin_service: AdminService = Depends(get_admin_service),
    _ = Depends(require_permission("manage:roles"))
):
    try:
        return await admin_service.update_role(db, role_id, role_data)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Внутренняя ошибка сервера: {str(e)}")

@admin_router.delete(
    "/roles/delete/{role_id}",
    response_model=DeleteRoleResponse,
    summary="Удалить роль",
    description="Удаляет роль. Требуется право 'manage:roles'."
)
async def delete_role(
    role_id: int,
    db: AsyncSession = Depends(get_db),
    admin_service: AdminService = Depends(get_admin_service),
    _ = Depends(require_permission("manage:roles"))
):
    try:
        await admin_service.delete_role(db, role_id)
        return DeleteRoleResponse()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Внутренняя ошибка сервера: {str(e)}")


@admin_router.get(
    "/permissions",
    response_model=List[PermissionResponse],
    summary="Получить все разрешения",
    description="Возвращает все доступные разрешения. Требуется право 'manage:permissions'."
)
async def get_permissions(
    db: AsyncSession = Depends(get_db),
    admin_service: AdminService = Depends(get_admin_service),
    _ = Depends(require_permission("manage:permissions"))
):
    try:
        return await admin_service.get_all_permissions(db)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Внутренняя ошибка сервера: {str(e)}")


@admin_router.post(
    "/permissions/create_permission",
    response_model=PermissionResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Создать разрешение",
    description="Создаёт новое разрешение. Требуется право 'manage:permissions'."
)
async def create_permission(
    perm_data: PermissionCreate,
    db: AsyncSession = Depends(get_db),
    admin_service: AdminService = Depends(get_admin_service),
    _ = Depends(require_permission("manage:permissions"))
):
    try:
        return await admin_service.create_permission(db, perm_data)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Внутренняя ошибка сервера: {str(e)}")


@admin_router.delete(
    "/permissions/delete/{permission_id}",
    response_model=DeletePermissionResponse,
    summary="Удалить разрешение",
    description="Удаляет разрешение. Требуется право 'manage:permissions'."
)
async def delete_permission(
    permission_id: int,
    db: AsyncSession = Depends(get_db),
    admin_service: AdminService = Depends(get_admin_service),
    _ = Depends(require_permission("manage:permissions"))
):
    try:
        await admin_service.delete_permission(db, permission_id)
        return DeletePermissionResponse()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Внутренняя ошибка сервера: {str(e)}")

@admin_router.post(
    "/roles/permissions",
    response_model=RoleResponse,
    summary="Назначить разрешение роли",
    description="Добавляет разрешение к роли. Требуется право 'manage:roles'."
)
async def add_permission_to_role(
    assignment: RolePermissionAssignment,
    db: AsyncSession = Depends(get_db),
    admin_service: AdminService = Depends(get_admin_service),
    _ = Depends(require_permission("manage:roles"))
):
    try:
        return await admin_service.add_permission_to_role(db, assignment.role_id, assignment.permission_id)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Внутренняя ошибка сервера: {str(e)}")

@admin_router.delete(
    "/roles/permissions/delete",
    response_model=RoleResponse,
    summary="Убрать разрешение у роли",
    description="Удаляет разрешение у роли. Требуется право 'manage:roles'."
)
async def remove_permission_from_role(
    assignment: RolePermissionAssignment,
    db: AsyncSession = Depends(get_db),
    admin_service: AdminService = Depends(get_admin_service),
    _ = Depends(require_permission("manage:roles"))
):
    try:
        return await admin_service.remove_permission_from_role(db, assignment.role_id, assignment.permission_id)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Внутренняя ошибка сервера: {str(e)}")

@admin_router.post(
    "/users/roles",
    response_model=UserResponse,
    summary="Назначить роль пользователю",
    description="Добавляет роль пользователю. Требуется право 'manage:users'."
)
async def assign_role_to_user(
    assignment: UserRoleAssignment,
    db: AsyncSession = Depends(get_db),
    admin_service: AdminService = Depends(get_admin_service),
    _ = Depends(require_permission("manage:users"))
):
    try:
        return await admin_service.assign_role_to_user(db, assignment)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Внутренняя ошибка сервера: {str(e)}")


@admin_router.delete(
    "/users/roles/delete",
    response_model=UserResponse,
    summary="Убрать роль у пользователя",
    description="Удаляет роль у пользователя. Требуется право 'manage:users'."
)
async def remove_role_from_user(
    assignment: UserRoleAssignment,
    db: AsyncSession = Depends(get_db),
    admin_service: AdminService = Depends(get_admin_service),
    _ = Depends(require_permission("manage:users"))
):
    try:
        return await admin_service.remove_role_from_user(db, assignment)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Внутренняя ошибка сервера: {str(e)}")