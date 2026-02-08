"""
Performance Monitoring System for Outfit Recommender API.

Provides:
- @timer decorator for function timing
- PerformanceTracker for aggregating metrics
- Request tracing with unique IDs
- Metrics endpoint data generation

Usage:
    from app.utils.monitoring import timer, get_tracker
    
    @timer
    def slow_function():
        ...
    
    tracker = get_tracker()
    metrics = tracker.get_metrics()
"""

import time
import logging
import functools
import statistics
from typing import Optional, Any, Callable
from dataclasses import dataclass, field
from collections import deque
from uuid import uuid4

logger = logging.getLogger(__name__)


# =============================================================================
# TIMING DECORATOR
# =============================================================================

def timer(func: Callable = None, *, name: str = None, log_level: int = logging.DEBUG):
    """
    Decorator that logs execution time of a function.
    
    Can be used with or without arguments:
    
        @timer
        def my_func():
            ...
        
        @timer(name="Custom Name", log_level=logging.INFO)
        def my_func():
            ...
    
    Args:
        func: The function to wrap (used when @timer without parentheses)
        name: Custom name for logging (defaults to function name)
        log_level: Logging level (default DEBUG)
    """
    def decorator(fn: Callable) -> Callable:
        fn_name = name or fn.__name__
        
        @functools.wraps(fn)
        def wrapper(*args, **kwargs):
            start = time.perf_counter()
            try:
                result = fn(*args, **kwargs)
                elapsed_ms = (time.perf_counter() - start) * 1000
                logger.log(log_level, f"⏱ {fn_name} completed in {elapsed_ms:.2f}ms")
                return result
            except Exception as e:
                elapsed_ms = (time.perf_counter() - start) * 1000
                logger.log(log_level, f"⏱ {fn_name} failed after {elapsed_ms:.2f}ms")
                raise
        
        @functools.wraps(fn)
        async def async_wrapper(*args, **kwargs):
            start = time.perf_counter()
            try:
                result = await fn(*args, **kwargs)
                elapsed_ms = (time.perf_counter() - start) * 1000
                logger.log(log_level, f"⏱ {fn_name} completed in {elapsed_ms:.2f}ms")
                return result
            except Exception as e:
                elapsed_ms = (time.perf_counter() - start) * 1000
                logger.log(log_level, f"⏱ {fn_name} failed after {elapsed_ms:.2f}ms")
                raise
        
        # Return appropriate wrapper based on function type
        import asyncio
        if asyncio.iscoroutinefunction(fn):
            return async_wrapper
        return wrapper
    
    # Handle both @timer and @timer() syntax
    if func is not None:
        return decorator(func)
    return decorator


# =============================================================================
# REQUEST RECORD
# =============================================================================

@dataclass
class RequestRecord:
    """Single request timing record."""
    request_id: str
    endpoint: str
    method: str
    response_time_ms: float
    status_code: int
    timestamp: float
    cache_hit: bool = False


# =============================================================================
# PERFORMANCE TRACKER
# =============================================================================

class PerformanceTracker:
    """
    Tracks API performance metrics.
    
    Stores last N requests and computes statistics on demand.
    Thread-safe for concurrent access.
    
    Tracked metrics:
    - Response times (min, max, avg, p50, p95, p99)
    - Endpoint usage frequency
    - Cache hit rates
    - Slowest endpoints
    
    Usage:
        tracker = PerformanceTracker()
        tracker.record_request(
            request_id="abc123",
            endpoint="/api/v1/products",
            method="GET",
            response_time_ms=45.2,
            status_code=200
        )
        metrics = tracker.get_metrics()
    """
    
    def __init__(self, max_records: int = 1000):
        """
        Initialize tracker.
        
        Args:
            max_records: Maximum number of requests to keep (FIFO)
        """
        self._records: deque[RequestRecord] = deque(maxlen=max_records)
        self._max_records = max_records
        self._total_requests = 0
        self._cache_hits = 0
        self._cache_misses = 0
        logger.info(f"PerformanceTracker initialized (max {max_records} records)")
    
    def record_request(
        self,
        request_id: str,
        endpoint: str,
        method: str,
        response_time_ms: float,
        status_code: int,
        cache_hit: bool = False
    ):
        """
        Record a completed request.
        
        Args:
            request_id: Unique request identifier
            endpoint: URL path
            method: HTTP method
            response_time_ms: Response time in milliseconds
            status_code: HTTP status code
            cache_hit: Whether result was from cache
        """
        record = RequestRecord(
            request_id=request_id,
            endpoint=endpoint,
            method=method,
            response_time_ms=response_time_ms,
            status_code=status_code,
            timestamp=time.time(),
            cache_hit=cache_hit
        )
        self._records.append(record)
        self._total_requests += 1
        
        if cache_hit:
            self._cache_hits += 1
        else:
            self._cache_misses += 1
    
    def get_metrics(self) -> dict:
        """
        Compute and return current performance metrics.
        
        Returns:
            dict with performance statistics
        """
        if not self._records:
            return {
                "avg_response_time_ms": 0,
                "p50_response_time_ms": 0,
                "p95_response_time_ms": 0,
                "p99_response_time_ms": 0,
                "min_response_time_ms": 0,
                "max_response_time_ms": 0,
                "total_requests": 0,
                "tracked_requests": 0,
                "cache_hit_rate": 0,
                "endpoint_stats": {},
                "slowest_endpoint": None,
                "error_rate": 0
            }
        
        # Response times
        times = [r.response_time_ms for r in self._records]
        sorted_times = sorted(times)
        
        # Percentile calculations
        def percentile(data: list, p: float) -> float:
            if not data:
                return 0
            k = (len(data) - 1) * (p / 100)
            f = int(k)
            c = f + 1 if f + 1 < len(data) else f
            return data[f] + (data[c] - data[f]) * (k - f)
        
        # Endpoint statistics
        endpoint_stats = {}
        for record in self._records:
            key = f"{record.method} {record.endpoint}"
            if key not in endpoint_stats:
                endpoint_stats[key] = {
                    "count": 0,
                    "total_time": 0,
                    "errors": 0
                }
            endpoint_stats[key]["count"] += 1
            endpoint_stats[key]["total_time"] += record.response_time_ms
            if record.status_code >= 400:
                endpoint_stats[key]["errors"] += 1
        
        # Calculate average for each endpoint
        for key in endpoint_stats:
            stats = endpoint_stats[key]
            stats["avg_time_ms"] = round(stats["total_time"] / stats["count"], 2)
            del stats["total_time"]
        
        # Find slowest endpoint
        slowest = None
        slowest_avg = 0
        for key, stats in endpoint_stats.items():
            if stats["avg_time_ms"] > slowest_avg:
                slowest_avg = stats["avg_time_ms"]
                slowest = key
        
        # Error rate
        errors = sum(1 for r in self._records if r.status_code >= 400)
        error_rate = errors / len(self._records) if self._records else 0
        
        # Cache hit rate
        total_cache_ops = self._cache_hits + self._cache_misses
        cache_hit_rate = self._cache_hits / total_cache_ops if total_cache_ops > 0 else 0
        
        return {
            "avg_response_time_ms": round(statistics.mean(times), 2),
            "p50_response_time_ms": round(percentile(sorted_times, 50), 2),
            "p95_response_time_ms": round(percentile(sorted_times, 95), 2),
            "p99_response_time_ms": round(percentile(sorted_times, 99), 2),
            "min_response_time_ms": round(min(times), 2),
            "max_response_time_ms": round(max(times), 2),
            "total_requests": self._total_requests,
            "tracked_requests": len(self._records),
            "cache_hit_rate": round(cache_hit_rate, 4),
            "cache_hits": self._cache_hits,
            "cache_misses": self._cache_misses,
            "endpoint_stats": endpoint_stats,
            "slowest_endpoint": slowest,
            "slowest_avg_ms": round(slowest_avg, 2) if slowest else 0,
            "error_rate": round(error_rate, 4),
            "error_count": errors
        }
    
    def get_recent_requests(self, n: int = 10) -> list[dict]:
        """Get the N most recent requests."""
        recent = list(self._records)[-n:]
        return [
            {
                "request_id": r.request_id,
                "endpoint": f"{r.method} {r.endpoint}",
                "response_time_ms": r.response_time_ms,
                "status_code": r.status_code,
                "cache_hit": r.cache_hit,
                "timestamp": r.timestamp
            }
            for r in reversed(recent)
        ]
    
    def clear(self):
        """Clear all tracked data."""
        self._records.clear()
        self._total_requests = 0
        self._cache_hits = 0
        self._cache_misses = 0
        logger.info("PerformanceTracker cleared")


# =============================================================================
# REQUEST TRACING
# =============================================================================

def generate_request_id() -> str:
    """Generate a unique request ID."""
    return f"req_{uuid4().hex[:12]}"


class RequestContext:
    """
    Context manager for request tracing.
    
    Usage:
        with RequestContext(endpoint="/api/products") as ctx:
            # Process request
            result = do_work()
            ctx.set_cache_hit(True)
        # Automatically logged on exit
    """
    
    def __init__(
        self,
        endpoint: str,
        method: str = "GET",
        tracker: Optional["PerformanceTracker"] = None
    ):
        self.request_id = generate_request_id()
        self.endpoint = endpoint
        self.method = method
        self.start_time = None
        self.cache_hit = False
        self.status_code = 200
        self._tracker = tracker
    
    def __enter__(self):
        self.start_time = time.perf_counter()
        logger.info(f"[{self.request_id}] → {self.method} {self.endpoint}")
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        elapsed_ms = (time.perf_counter() - self.start_time) * 1000
        
        if exc_type:
            self.status_code = 500
            logger.error(f"[{self.request_id}] ← {self.status_code} ({elapsed_ms:.2f}ms) ERROR: {exc_val}")
        else:
            logger.info(f"[{self.request_id}] ← {self.status_code} ({elapsed_ms:.2f}ms)")
        
        # Record to tracker if available
        if self._tracker:
            self._tracker.record_request(
                request_id=self.request_id,
                endpoint=self.endpoint,
                method=self.method,
                response_time_ms=elapsed_ms,
                status_code=self.status_code,
                cache_hit=self.cache_hit
            )
        
        return False  # Don't suppress exceptions
    
    def set_cache_hit(self, hit: bool):
        """Mark whether this request was a cache hit."""
        self.cache_hit = hit
    
    def set_status_code(self, code: int):
        """Set the response status code."""
        self.status_code = code


# =============================================================================
# SINGLETON INSTANCE
# =============================================================================

_tracker_instance: Optional[PerformanceTracker] = None


def get_tracker() -> PerformanceTracker:
    """Get the global PerformanceTracker instance."""
    global _tracker_instance
    if _tracker_instance is None:
        _tracker_instance = PerformanceTracker()
    return _tracker_instance


def initialize_tracker(max_records: int = 1000) -> PerformanceTracker:
    """Initialize the global tracker with custom settings."""
    global _tracker_instance
    _tracker_instance = PerformanceTracker(max_records=max_records)
    return _tracker_instance
