"""
Redis-backed async shared memory.
All 11 agents read/write through this — it is the single source of truth
for the pipeline state within a session.
"""
import json
import logging
from typing import Any, Optional

logger = logging.getLogger(__name__)

try:
    import redis.asyncio as aioredis
    REDIS_AVAILABLE = True
except ImportError:
    REDIS_AVAILABLE = False
    logger.warning("redis not installed — using in-memory fallback")


class InMemoryFallback:
    """Simple dict fallback when Redis is unavailable (dev/test only)."""
    def __init__(self):
        self._store: dict = {}

    async def set(self, key, value, ex=None):
        self._store[key] = value

    async def get(self, key):
        return self._store.get(key)

    async def delete(self, *keys):
        for k in keys:
            self._store.pop(k, None)

    async def keys(self, pattern):
        import fnmatch
        return [k for k in self._store if fnmatch.fnmatch(k, pattern.replace("*", "**"))]

    async def rpush(self, key, *values):
        if key not in self._store:
            self._store[key] = []
        self._store[key].extend(values)

    async def lrange(self, key, start, end):
        lst = self._store.get(key, [])
        return lst[start:None if end == -1 else end + 1]

    async def expire(self, key, seconds):
        pass  # no-op in fallback

    async def exists(self, key):
        return key in self._store

    async def aclose(self):
        pass


class SharedMemory:
    """
    Async key-value store scoped to a session_id.
    Uses Redis when available; falls back to in-memory dict for local dev.
    """

    def __init__(self, session_id: str):
        self.session_id = session_id
        self._redis = None

    async def connect(self):
        from config.settings import settings
        if REDIS_AVAILABLE:
            try:
                self._redis = await aioredis.from_url(
                    settings.redis_url,
                    encoding="utf-8",
                    decode_responses=True,
                )
                await self._redis.ping()
                logger.info(f"SharedMemory: Redis connected (session={self.session_id})")
            except Exception as e:
                logger.warning(f"Redis unavailable ({e}) — using in-memory fallback")
                self._redis = InMemoryFallback()
        else:
            self._redis = InMemoryFallback()

    async def disconnect(self):
        if self._redis:
            await self._redis.aclose()

    def _key(self, name: str) -> str:
        return f"ideaforge:{self.session_id}:{name}"

    async def write(self, key: str, value: Any) -> None:
        from config.settings import settings
        await self._redis.set(
            self._key(key),
            json.dumps(value, default=str),
            ex=settings.session_ttl,
        )

    async def read(self, key: str) -> Optional[Any]:
        raw = await self._redis.get(self._key(key))
        if raw is None:
            return None
        return json.loads(raw)

    async def append(self, key: str, item: Any) -> None:
        from config.settings import settings
        await self._redis.rpush(self._key(key), json.dumps(item, default=str))
        await self._redis.expire(self._key(key), settings.session_ttl)

    async def read_list(self, key: str) -> list:
        items = await self._redis.lrange(self._key(key), 0, -1)
        return [json.loads(i) for i in items]

    async def exists(self, key: str) -> bool:
        return bool(await self._redis.exists(self._key(key)))

    async def clear_session(self) -> None:
        pattern = self._key("*")
        keys = await self._redis.keys(pattern)
        if keys:
            await self._redis.delete(*keys)
        logger.info(f"Session cleared: {self.session_id}")
