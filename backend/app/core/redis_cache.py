import json
import redis
from app.core.config import settings

class RedisCache:
    def __init__(self):
        self.client = redis.from_url(settings.redis_url, decode_responses=True)

    def get_json(self, key: str):
        value = self.client.get(key)
        return json.loads(value) if value else None

    def set_json(self, key: str, value, ttl_seconds: int = 300):
        self.client.setex(key, ttl_seconds, json.dumps(value))
