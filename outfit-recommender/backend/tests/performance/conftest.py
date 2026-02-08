"""
Performance Test Configuration

Shared fixtures and utilities for performance testing.
"""

import pytest
import asyncio
import time
import statistics
import httpx
from typing import List, Dict, Any
from dataclasses import dataclass
from functools import wraps


# =============================================================================
# CONFIGURATION
# =============================================================================

BASE_URL = "http://localhost:8000"
API_PREFIX = "/api/v1"

# Sample product SKUs for testing (adjust based on actual data)
SAMPLE_PRODUCT_SKUS = [
    "top-1", "top-2", "top-3", "top-4",
    "bottom-1", "bottom-2", "bottom-3",
    "shoe-1", "shoe-2", "shoe-3",
    "acc-1", "acc-2", "acc-3"
]

# Performance thresholds
MAX_RESPONSE_TIME_MS = 1000  # 1 second
TARGET_CACHE_HIT_RATE = 0.80  # 80%
P95_THRESHOLD_MS = 800
P99_THRESHOLD_MS = 950


# =============================================================================
# DATA CLASSES
# =============================================================================

@dataclass
class PerformanceResult:
    """Container for performance test results."""
    endpoint: str
    total_requests: int
    successful_requests: int
    failed_requests: int
    response_times: List[float]
    
    @property
    def success_rate(self) -> float:
        return self.successful_requests / self.total_requests if self.total_requests > 0 else 0
    
    @property
    def min_time(self) -> float:
        return min(self.response_times) if self.response_times else 0
    
    @property
    def max_time(self) -> float:
        return max(self.response_times) if self.response_times else 0
    
    @property
    def avg_time(self) -> float:
        return statistics.mean(self.response_times) if self.response_times else 0
    
    @property
    def p50(self) -> float:
        return statistics.median(self.response_times) if self.response_times else 0
    
    @property
    def p95(self) -> float:
        if not self.response_times:
            return 0
        sorted_times = sorted(self.response_times)
        idx = int(len(sorted_times) * 0.95)
        return sorted_times[min(idx, len(sorted_times) - 1)]
    
    @property
    def p99(self) -> float:
        if not self.response_times:
            return 0
        sorted_times = sorted(self.response_times)
        idx = int(len(sorted_times) * 0.99)
        return sorted_times[min(idx, len(sorted_times) - 1)]
    
    def summary(self) -> Dict[str, Any]:
        return {
            "endpoint": self.endpoint,
            "total_requests": self.total_requests,
            "success_rate": f"{self.success_rate:.1%}",
            "min_ms": f"{self.min_time:.2f}",
            "max_ms": f"{self.max_time:.2f}",
            "avg_ms": f"{self.avg_time:.2f}",
            "p50_ms": f"{self.p50:.2f}",
            "p95_ms": f"{self.p95:.2f}",
            "p99_ms": f"{self.p99:.2f}",
        }


# =============================================================================
# FIXTURES
# =============================================================================

@pytest.fixture
def base_url() -> str:
    """Base URL for API requests."""
    return BASE_URL


@pytest.fixture
def api_url() -> str:
    """Full API URL with prefix."""
    return f"{BASE_URL}{API_PREFIX}"


@pytest.fixture
def sample_skus() -> List[str]:
    """Sample product SKUs for testing."""
    return SAMPLE_PRODUCT_SKUS.copy()


@pytest.fixture
def http_client():
    """Synchronous HTTP client for performance tests."""
    with httpx.Client(timeout=30.0) as client:
        yield client


@pytest.fixture
async def async_client():
    """Async HTTP client for concurrent tests."""
    async with httpx.AsyncClient(timeout=30.0) as client:
        yield client


# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def timed_request(client: httpx.Client, method: str, url: str, **kwargs) -> tuple:
    """Make a request and return (response, elapsed_ms)."""
    start = time.perf_counter()
    response = client.request(method, url, **kwargs)
    elapsed = (time.perf_counter() - start) * 1000
    return response, elapsed


async def async_timed_request(client: httpx.AsyncClient, method: str, url: str, **kwargs) -> tuple:
    """Make an async request and return (response, elapsed_ms)."""
    start = time.perf_counter()
    response = await client.request(method, url, **kwargs)
    elapsed = (time.perf_counter() - start) * 1000
    return response, elapsed


def print_performance_report(result: PerformanceResult):
    """Print formatted performance report."""
    print("\n" + "=" * 60)
    print(f"PERFORMANCE REPORT: {result.endpoint}")
    print("=" * 60)
    print(f"  Total Requests:    {result.total_requests}")
    print(f"  Success Rate:      {result.success_rate:.1%}")
    print(f"  Min Time:          {result.min_time:.2f} ms")
    print(f"  Max Time:          {result.max_time:.2f} ms")
    print(f"  Average Time:      {result.avg_time:.2f} ms")
    print(f"  P50 (Median):      {result.p50:.2f} ms")
    print(f"  P95:               {result.p95:.2f} ms")
    print(f"  P99:               {result.p99:.2f} ms")
    print("=" * 60 + "\n")
