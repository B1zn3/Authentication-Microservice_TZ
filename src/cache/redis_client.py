import redis.asyncio as redis


class RedisClient:

    def __init__(self, redis_url: str):
        self.client = redis.from_url(redis_url, decode_responses=True)
        
    async def ping_redis(self):
        return self.client.ping()

