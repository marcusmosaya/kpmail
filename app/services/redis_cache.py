import uuid
from datetime import datetime
from typing import Optional
from app.config import settings


async def get_cache(key: str) -> Optional[str]:
    import redis.asyncio as redis
    r = redis.from_url(settings.redis_url)
    try:
        value = await r.get(key)
        return value.decode("utf-8") if value else None
    finally:
        await r.close()


async def set_cache(key: str, value: str, ttl: int = 300) -> None:
    import redis.asyncio as redis
    r = redis.from_url(settings.redis_url)
    try:
        await r.set(key, value, ex=ttl)
    finally:
        await r.close()


async def delete_cache(key: str) -> None:
    import redis.asyncio as redis
    r = redis.from_url(settings.redis_url)
    try:
        await r.delete(key)
    finally:
        await r.close()


async def increment_cache(key: str) -> int:
    import redis.asyncio as redis
    r = redis.from_url(settings.redis_url)
    try:
        return await r.incr(key)
    finally:
        await r.close()


async def rate_limit(key: str, max_requests: int = 100, window_seconds: int = 60) -> bool:
    import redis.asyncio as redis
    r = redis.from_url(settings.redis_url)
    try:
        current = await r.incr(key)
        if current == 1:
            await r.expire(key, window_seconds)
        return current <= max_requests
    finally:
        await r.close()


async def acquire_lock(key: str, ttl: int = 30) -> bool:
    import redis.asyncio as redis
    r = redis.from_url(settings.redis_url)
    try:
        result = await r.set(key, "1", nx=True, ex=ttl)
        return result is not None
    finally:
        await r.close()


async def release_lock(key: str) -> None:
    import redis.asyncio as redis
    r = redis.from_url(settings.redis_url)
    try:
        await r.delete(key)
    finally:
        await r.close()