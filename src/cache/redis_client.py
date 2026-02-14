import json
from typing import List, Optional
import redis.asyncio as redis
from src.core.config import setting
from src.utils.auth_utils import JWTToken
from datetime import datetime

class RedisClient:

    def __init__(self):
        self.client = None
    
    async def connect(self):
        if self.client is None:
            self.client = await redis.from_url(url=setting.REDIS_URL, decode_responses=True)
        
    async def close(self):
        if self.client:
            await self.client.close()
            self.client = None

    async def ping(self) -> bool:
        if not self.client:
            await self.connect()
        return await self.client.ping()
    
    async def save_refresh_token(self, user_id: str, token: str) -> bool:
        key = f"user:{user_id}:refresh_token"
        expire_seconds = setting.REFRESH_TOKEN_EXPIRE_DAYS * 24 * 3600
        
        result = await self.client.setex(
            name=key,
            time=expire_seconds,
            value=token
        )
        return bool(result)
    
    async def get_refresh_token(self, user_id: str) -> str:
        key = f"user:{user_id}:refresh_token"
        return await self.client.get(key)
    
    async def delete_refresh_token(self, user_id: str) -> bool:
        key = f"user:{user_id}:refresh_token"
        result = await self.client.delete(key)
        return result > 0

    async def add_to_blacklist(self, token: str, expire_seconds: int = 900) -> bool:
        payload = JWTToken.decode_token(token)
        
        if payload and "exp" in payload:
            expire_time = payload["exp"]
            current_time = int(datetime.utcnow().timestamp())
            expire_seconds = max(expire_time - current_time, 60)
        
        key = f"blacklist:token:{token}"
        result = await self.client.setex(
            name=key,
            time=expire_seconds,
            value="1"
        )
        return bool(result)
    
    async def is_blacklisted(self, token: str) -> bool:
        key = f"blacklist:token:{token}"
        return await self.client.exists(key) == 1
    
    async def set_key_with_ttl(self, key: str, value: str, ttl_seconds: int) -> bool:
        result = await self.client.setex(
            name=key,
            time=ttl_seconds,
            value=value
        )
        return bool(result)
    
    async def get_key(self, key: str) -> str:
        return await self.client.get(key)
    
    async def delete_key(self, key: str) -> bool:
        result = await self.client.delete(key)
        return result > 0
    
    async def cache_user_permissions(self, user_id: int, permissions: List[str], ttl: int = 600) -> bool:
        key = f"user:{user_id}:permissions"
        value = json.dumps(permissions)
        return await self.set_key_with_ttl(key, value, ttl)

    async def get_cached_user_permissions(self, user_id: int) -> Optional[List[str]]:
        key = f"user:{user_id}:permissions"
        data = await self.get_key(key)
        if data:
            return json.loads(data)
        return None

    async def invalidate_user_permissions(self, user_id: int) -> bool:
        key = f"user:{user_id}:permissions"
        return await self.delete_key(key)
