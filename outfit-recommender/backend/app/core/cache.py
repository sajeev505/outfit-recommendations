"""
Caching System for the Outfit Recommendation Engine.

Provides a CacheManager class with Redis as primary storage and
in-memory dict as fallback when Redis is unavailable.

Features:
- Automatic Redis connection with fallback
- TTL-based expiration
- Pattern-based key deletion
- Hit/miss rate monitoring
- JSON serialization for complex objects
"""

import json
import time
import fnmatch
import logging
import hashlib
from typing import Optional, Any
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


# =============================================================================
# CACHE STATISTICS
# =============================================================================

@dataclass
class CacheStats:
    """Track cache hit/miss statistics."""
    hits: int = 0
    misses: int = 0
    sets: int = 0
    deletes: int = 0
    _last_log_count: int = field(default=0, repr=False)
    
    @property
    def total_requests(self) -> int:
        return self.hits + self.misses
    
    @property
    def hit_rate(self) -> float:
        if self.total_requests == 0:
            return 0.0
        return self.hits / self.total_requests
    
    def log_if_needed(self, interval: int = 100):
        """Log stats every `interval` requests."""
        if self.total_requests - self._last_log_count >= interval:
            logger.info(
                f"Cache stats: {self.hits} hits, {self.misses} misses, "
                f"{self.hit_rate:.1%} hit rate"
            )
            self._last_log_count = self.total_requests
    
    def to_dict(self) -> dict:
        return {
            "hits": self.hits,
            "misses": self.misses,
            "sets": self.sets,
            "deletes": self.deletes,
            "hit_rate": round(self.hit_rate, 4),
            "total_requests": self.total_requests
        }


# =============================================================================
# IN-MEMORY CACHE BACKEND
# =============================================================================

class InMemoryCache:
    """
    Simple in-memory cache with TTL support.
    
    Used as fallback when Redis is unavailable.
    """
    
    def __init__(self):
        self._store: dict[str, tuple[Any, float]] = {}  # key -> (value, expire_time)
        logger.info("InMemoryCache initialized")
    
    def get(self, key: str) -> Optional[Any]:
        """Get value by key, returns None if expired or not found."""
        if key not in self._store:
            return None
        
        value, expire_time = self._store[key]
        
        if expire_time and time.time() > expire_time:
            # Expired - remove and return None
            del self._store[key]
            return None
        
        return value
    
    def set(self, key: str, value: Any, ttl: int = 3600) -> bool:
        """Set value with TTL (seconds). TTL=0 means no expiration."""
        expire_time = time.time() + ttl if ttl > 0 else 0
        self._store[key] = (value, expire_time)
        return True
    
    def delete(self, key: str) -> bool:
        """Delete a key. Returns True if key existed."""
        if key in self._store:
            del self._store[key]
            return True
        return False
    
    def exists(self, key: str) -> bool:
        """Check if key exists and is not expired."""
        return self.get(key) is not None
    
    def clear_pattern(self, pattern: str) -> int:
        """Delete all keys matching pattern. Returns count of deleted keys."""
        keys_to_delete = [
            k for k in self._store.keys()
            if fnmatch.fnmatch(k, pattern)
        ]
        for key in keys_to_delete:
            del self._store[key]
        return len(keys_to_delete)
    
    def clear_all(self) -> int:
        """Clear all keys. Returns count of deleted keys."""
        count = len(self._store)
        self._store.clear()
        return count
    
    def keys(self, pattern: str = "*") -> list[str]:
        """Get all keys matching pattern."""
        # Clean expired keys first
        current_time = time.time()
        expired = [
            k for k, (_, exp) in self._store.items()
            if exp and current_time > exp
        ]
        for k in expired:
            del self._store[k]
        
        return [k for k in self._store.keys() if fnmatch.fnmatch(k, pattern)]


# =============================================================================
# REDIS CACHE BACKEND
# =============================================================================

class RedisCache:
    """
    Redis-based cache backend.
    
    Handles JSON serialization/deserialization automatically.
    """
    
    def __init__(self, host: str = "localhost", port: int = 6379, db: int = 0):
        self._client = None
        self._host = host
        self._port = port
        self._db = db
        self._connect()
    
    def _connect(self):
        """Attempt to connect to Redis."""
        try:
            import redis
            self._client = redis.Redis(
                host=self._host,
                port=self._port,
                db=self._db,
                decode_responses=True,
                socket_connect_timeout=2
            )
            # Test connection
            self._client.ping()
            logger.info(f"Connected to Redis at {self._host}:{self._port}")
        except Exception as e:
            logger.warning(f"Redis connection failed: {e}")
            self._client = None
    
    @property
    def is_connected(self) -> bool:
        if self._client is None:
            return False
        try:
            self._client.ping()
            return True
        except Exception:
            return False
    
    def get(self, key: str) -> Optional[Any]:
        """Get value by key."""
        if not self._client:
            return None
        try:
            value = self._client.get(key)
            if value is None:
                return None
            return json.loads(value)
        except Exception as e:
            logger.error(f"Redis GET error: {e}")
            return None
    
    def set(self, key: str, value: Any, ttl: int = 3600) -> bool:
        """Set value with TTL."""
        if not self._client:
            return False
        try:
            serialized = json.dumps(value)
            if ttl > 0:
                self._client.setex(key, ttl, serialized)
            else:
                self._client.set(key, serialized)
            return True
        except Exception as e:
            logger.error(f"Redis SET error: {e}")
            return False
    
    def delete(self, key: str) -> bool:
        """Delete a key."""
        if not self._client:
            return False
        try:
            return self._client.delete(key) > 0
        except Exception as e:
            logger.error(f"Redis DELETE error: {e}")
            return False
    
    def exists(self, key: str) -> bool:
        """Check if key exists."""
        if not self._client:
            return False
        try:
            return self._client.exists(key) > 0
        except Exception as e:
            logger.error(f"Redis EXISTS error: {e}")
            return False
    
    def clear_pattern(self, pattern: str) -> int:
        """Delete all keys matching pattern."""
        if not self._client:
            return 0
        try:
            keys = self._client.keys(pattern)
            if keys:
                return self._client.delete(*keys)
            return 0
        except Exception as e:
            logger.error(f"Redis CLEAR_PATTERN error: {e}")
            return 0
    
    def keys(self, pattern: str = "*") -> list[str]:
        """Get all keys matching pattern."""
        if not self._client:
            return []
        try:
            return self._client.keys(pattern)
        except Exception as e:
            logger.error(f"Redis KEYS error: {e}")
            return []


# =============================================================================
# CACHE MANAGER
# =============================================================================

class CacheManager:
    """
    Unified cache manager with Redis primary and in-memory fallback.
    
    Automatically falls back to in-memory cache if Redis is unavailable.
    Tracks hit/miss statistics and logs every 100 requests.
    
    Usage:
        cache = CacheManager()
        
        # Basic operations
        cache.set("key", {"data": "value"}, ttl=3600)
        value = cache.get("key")
        cache.delete("key")
        
        # Pattern operations
        cache.clear_pattern("outfit:*")
        
        # Stats
        stats = cache.get_stats()
    """
    
    def __init__(
        self,
        redis_host: str = "localhost",
        redis_port: int = 6379,
        redis_db: int = 0,
        log_interval: int = 100
    ):
        """
        Initialize cache manager.
        
        Args:
            redis_host: Redis server host
            redis_port: Redis server port
            redis_db: Redis database number
            log_interval: Log stats every N requests
        """
        self._stats = CacheStats()
        self._log_interval = log_interval
        
        # Try Redis first
        self._redis = RedisCache(redis_host, redis_port, redis_db)
        
        # Always have in-memory as fallback
        self._memory = InMemoryCache()
        
        # Determine active backend
        self._use_redis = self._redis.is_connected
        
        backend = "Redis" if self._use_redis else "In-Memory"
        logger.info(f"CacheManager initialized with {backend} backend")
    
    @property
    def backend_name(self) -> str:
        """Get name of active backend."""
        return "redis" if self._use_redis else "memory"
    
    def _get_backend(self):
        """Get the active cache backend."""
        if self._use_redis and self._redis.is_connected:
            return self._redis
        return self._memory
    
    def get(self, key: str) -> Optional[Any]:
        """
        Get value by key.
        
        Args:
            key: Cache key
            
        Returns:
            Cached value or None if not found/expired
        """
        backend = self._get_backend()
        value = backend.get(key)
        
        if value is not None:
            self._stats.hits += 1
        else:
            self._stats.misses += 1
        
        self._stats.log_if_needed(self._log_interval)
        return value
    
    def set(self, key: str, value: Any, ttl: int = 3600) -> bool:
        """
        Set value with TTL.
        
        Args:
            key: Cache key
            value: Value to cache (must be JSON serializable)
            ttl: Time to live in seconds (default 1 hour)
            
        Returns:
            True if successful
        """
        backend = self._get_backend()
        result = backend.set(key, value, ttl)
        
        if result:
            self._stats.sets += 1
        
        return result
    
    def delete(self, key: str) -> bool:
        """
        Delete a key.
        
        Args:
            key: Cache key
            
        Returns:
            True if key existed and was deleted
        """
        backend = self._get_backend()
        result = backend.delete(key)
        
        if result:
            self._stats.deletes += 1
        
        return result
    
    def exists(self, key: str) -> bool:
        """
        Check if key exists.
        
        Args:
            key: Cache key
            
        Returns:
            True if key exists and is not expired
        """
        backend = self._get_backend()
        return backend.exists(key)
    
    def clear_pattern(self, pattern: str) -> int:
        """
        Delete all keys matching pattern.
        
        Args:
            pattern: Glob pattern (e.g., "outfit:*")
            
        Returns:
            Number of keys deleted
        """
        backend = self._get_backend()
        count = backend.clear_pattern(pattern)
        
        self._stats.deletes += count
        logger.info(f"Cleared {count} keys matching pattern: {pattern}")
        
        return count
    
    def get_stats(self) -> dict:
        """Get cache statistics."""
        return {
            **self._stats.to_dict(),
            "backend": self.backend_name
        }
    
    def keys(self, pattern: str = "*") -> list[str]:
        """Get all keys matching pattern."""
        backend = self._get_backend()
        return backend.keys(pattern)


# =============================================================================
# CACHE KEY HELPERS
# =============================================================================

def make_outfit_cache_key(base_sku: str, preferences: Optional[dict] = None) -> str:
    """
    Generate cache key for outfit recommendations.
    
    Args:
        base_sku: Base product SKU
        preferences: User preferences dict
        
    Returns:
        Cache key string
    """
    if preferences:
        # Create stable hash of preferences
        pref_str = json.dumps(preferences, sort_keys=True)
        pref_hash = hashlib.md5(pref_str.encode()).hexdigest()[:8]
        return f"outfit:{base_sku}:{pref_hash}"
    return f"outfit:{base_sku}:default"


def make_product_cache_key(sku: str) -> str:
    """Generate cache key for product data."""
    return f"product:{sku}"


# Cache key constants
CACHE_KEY_COLOR_MATRIX = "color_matrix"
CACHE_KEY_HOT_PRODUCTS = "hot_products"
CACHE_KEY_PRODUCT_LIST = "product_list"


# =============================================================================
# SINGLETON INSTANCE
# =============================================================================

_cache_instance: Optional[CacheManager] = None


def get_cache() -> CacheManager:
    """Get the global cache manager instance."""
    global _cache_instance
    if _cache_instance is None:
        _cache_instance = CacheManager()
    return _cache_instance


def initialize_cache(
    redis_host: str = "localhost",
    redis_port: int = 6379,
    redis_db: int = 0
) -> CacheManager:
    """Initialize the global cache manager with custom settings."""
    global _cache_instance
    _cache_instance = CacheManager(redis_host, redis_port, redis_db)
    return _cache_instance
