import pickle
from functools import wraps
from typing import Callable
import logging

from config import settings

logger = logging.getLogger(__name__)

try:
    from redis import Redis
    from redis.exceptions import RedisError
except ImportError:
    Redis = None
    RedisError = Exception


_cache = None
_cache_backend = None

if settings.ENABLE_REDIS and Redis is not None:
    try:
        _cache_backend = Redis.from_url(settings.REDIS_URL)
        _cache = _cache_backend
        logger.info(f"Redis cache configured at {settings.REDIS_URL}")
    except RedisError as exc:
        logger.warning(f"Redis cache unavailable: {exc}")
        _cache = None
        _cache_backend = None

if _cache_backend is None:
    from cachetools import TTLCache
    _cache = TTLCache(maxsize=100, ttl=300)
    logger.info("In-memory TTL cache configured")


def _make_key(prefix: str, *args, **kwargs) -> str:
    parts = [prefix]
    if args:
        parts.extend(str(arg) for arg in args)
    if kwargs:
        sorted_items = sorted(kwargs.items())
        parts.extend(f"{k}={v}" for k, v in sorted_items)
    return ":".join(parts)


def cached(key_fn: Callable):
    def decorator(fn: Callable):
        @wraps(fn)
        async def wrapper(*args, **kwargs):
            key = key_fn(*args, **kwargs)
            if _cache_backend is not None:
                try:
                    cached_value = _cache.get(key)
                    if cached_value is not None:
                        return pickle.loads(cached_value)
                except RedisError as exc:
                    logger.warning(f"Redis cache read failure: {exc}")
            else:
                if key in _cache:
                    return _cache[key]

            result = await fn(*args, **kwargs)

            if _cache_backend is not None:
                try:
                    _cache.set(key, pickle.dumps(result), ex=300)
                except RedisError as exc:
                    logger.warning(f"Redis cache write failure: {exc}")
            else:
                _cache[key] = result

            return result
        return wrapper
    return decorator


def cache_invalidate(prefix: str = None):
    if _cache_backend is not None:
        try:
            if prefix is None:
                _cache.flushdb()
            else:
                # Redis doesn't support prefix delete natively without keys
                keys = _cache.keys(f"{prefix}*")
                if keys:
                    _cache.delete(*keys)
        except RedisError as exc:
            logger.warning(f"Redis cache invalidate failure: {exc}")
    else:
        if prefix is None:
            _cache.clear()
        else:
            for key in list(_cache.keys()):
                if key.startswith(prefix):
                    del _cache[key]
