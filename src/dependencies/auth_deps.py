from typing import List
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession

from src.dependencies.database_deps import get_db
from src.cache.redis_client import RedisClient
from src.models.model import Role, Users
from src.utils.auth_utils import JWTToken

security = HTTPBearer(auto_error=False)


async def get_redis_service():
    redis_client = RedisClient()
    await redis_client.connect()
    try:
        yield redis_client
    finally:
        await redis_client.close()

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    redis_service: RedisClient = Depends(get_redis_service),
    db: AsyncSession = Depends(get_db)
) -> Users:
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Требуется аутентификация",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    token = credentials.credentials
    
    if await redis_service.is_blacklisted(token):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Токен недействителен"
        )

    payload = JWTToken.verify_access_token(token)
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Недействительный или просроченный токен"
        )

    user_id = payload.get("sub")
    stmt = (
        select(Users)
        .where(Users.id == int(user_id))
        .options(
            selectinload(Users.roles).selectinload(Role.permissions)
        )
    )
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Пользователь не найден"
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Пользователь неактивен"
        )
    
    return user

class PermissionChecker:
    def __init__(self, required_permissions: List[str]):
        self.required_permissions = required_permissions

    async def __call__(
        self,
        current_user: Users = Depends(get_current_user),
        redis: RedisClient = Depends(get_redis_service)
    ) -> Users:
        cached_perms = await redis.get_cached_user_permissions(current_user.id)
        if cached_perms is not None:
            for perm in self.required_permissions:
                if perm not in cached_perms:
                    raise HTTPException(
                        status_code=status.HTTP_403_FORBIDDEN,
                        detail="Недостаточно прав"
                    )
            return current_user

        user_permissions = set()
        for role in current_user.roles:
            for perm in role.permissions:
                user_permissions.add(perm.name)

        await redis.cache_user_permissions(current_user.id, list(user_permissions))

        for perm in self.required_permissions:
            if perm not in user_permissions:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Недостаточно прав"
                )
        return current_user

def require_permission(permission: str):
    return PermissionChecker([permission])