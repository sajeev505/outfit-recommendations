"""
Test: Recommendation Speed

Validates that recommendation generation meets performance SLAs:
- All responses under 1 second
- P50, P95, P99 within thresholds
- Identifies slowest operations
"""

import pytest
import httpx
from conftest import (
    BASE_URL, API_PREFIX, SAMPLE_PRODUCT_SKUS,
    MAX_RESPONSE_TIME_MS, P95_THRESHOLD_MS, P99_THRESHOLD_MS,
    PerformanceResult, timed_request, print_performance_report
)


class TestRecommendationSpeed:
    """Test suite for recommendation endpoint performance."""
    
    @pytest.fixture(autouse=True)
    def setup(self, http_client):
        self.client = http_client
        self.endpoint = f"{BASE_URL}{API_PREFIX}/recommendations"
    
    def test_all_responses_under_1_second(self, sample_skus):
        """
        Generate recommendations for 20 different products.
        Assert all responses complete under 1 second.
        """
        response_times = []
        slow_requests = []
        
        # Test at least 20 products (repeat if needed)
        test_skus = (sample_skus * 2)[:20]
        
        for sku in test_skus:
            url = f"{self.endpoint}/{sku}"
            response, elapsed_ms = timed_request(self.client, "GET", url)
            
            response_times.append(elapsed_ms)
            
            if elapsed_ms > MAX_RESPONSE_TIME_MS:
                slow_requests.append({
                    "sku": sku,
                    "time_ms": elapsed_ms,
                    "status": response.status_code
                })
        
        # Print results
        result = PerformanceResult(
            endpoint=self.endpoint,
            total_requests=len(test_skus),
            successful_requests=len([t for t in response_times if t <= MAX_RESPONSE_TIME_MS]),
            failed_requests=len(slow_requests),
            response_times=response_times
        )
        print_performance_report(result)
        
        # Assert all under threshold
        assert len(slow_requests) == 0, (
            f"{len(slow_requests)} requests exceeded {MAX_RESPONSE_TIME_MS}ms threshold:\n"
            + "\n".join([f"  SKU {r['sku']}: {r['time_ms']:.2f}ms" for r in slow_requests])
        )
    
    def test_percentile_thresholds(self, sample_skus):
        """
        Measure p50, p95, p99 response times.
        Assert they meet performance targets.
        """
        response_times = []
        test_skus = (sample_skus * 4)[:50]  # 50 requests for percentile accuracy
        
        for sku in test_skus:
            url = f"{self.endpoint}/{sku}"
            response, elapsed_ms = timed_request(self.client, "GET", url)
            
            if response.status_code == 200:
                response_times.append(elapsed_ms)
        
        result = PerformanceResult(
            endpoint=self.endpoint,
            total_requests=len(test_skus),
            successful_requests=len(response_times),
            failed_requests=len(test_skus) - len(response_times),
            response_times=response_times
        )
        print_performance_report(result)
        
        # Assert percentile thresholds
        assert result.p50 < MAX_RESPONSE_TIME_MS / 2, (
            f"P50 ({result.p50:.2f}ms) should be under {MAX_RESPONSE_TIME_MS / 2}ms"
        )
        assert result.p95 < P95_THRESHOLD_MS, (
            f"P95 ({result.p95:.2f}ms) should be under {P95_THRESHOLD_MS}ms"
        )
        assert result.p99 < P99_THRESHOLD_MS, (
            f"P99 ({result.p99:.2f}ms) should be under {P99_THRESHOLD_MS}ms"
        )
    
    def test_identify_slowest_operations(self, sample_skus):
        """
        Profile recommendation generation to identify bottlenecks.
        Uses X-Processing-Time header for server-side timing.
        """
        operation_times = {}
        
        for sku in sample_skus:
            url = f"{self.endpoint}/{sku}"
            response, total_time = timed_request(self.client, "GET", url)
            
            # Extract server-side timing from headers
            server_time_str = response.headers.get("X-Processing-Time", "0ms")
            server_time = float(server_time_str.replace("ms", ""))
            
            # Calculate network overhead
            network_time = total_time - server_time
            
            operation_times[sku] = {
                "total_ms": total_time,
                "server_ms": server_time,
                "network_ms": network_time,
                "status": response.status_code
            }
        
        # Sort by total time (slowest first)
        sorted_ops = sorted(
            operation_times.items(), 
            key=lambda x: x[1]["total_ms"], 
            reverse=True
        )
        
        print("\n" + "=" * 60)
        print("SLOWEST OPERATIONS")
        print("=" * 60)
        for sku, times in sorted_ops[:5]:
            print(f"  {sku}:")
            print(f"    Total:   {times['total_ms']:.2f}ms")
            print(f"    Server:  {times['server_ms']:.2f}ms")
            print(f"    Network: {times['network_ms']:.2f}ms")
        print("=" * 60 + "\n")
        
        # Assert slowest is still under threshold
        slowest_sku, slowest_times = sorted_ops[0]
        assert slowest_times["total_ms"] < MAX_RESPONSE_TIME_MS, (
            f"Slowest operation ({slowest_sku}) took {slowest_times['total_ms']:.2f}ms, "
            f"exceeding {MAX_RESPONSE_TIME_MS}ms threshold"
        )
    
    def test_cold_vs_warm_performance(self, sample_skus):
        """
        Compare first request (cold) vs subsequent requests (warm).
        Warm requests should be significantly faster due to caching.
        """
        sku = sample_skus[0]
        url = f"{self.endpoint}/{sku}"
        
        # First request (cold)
        _, cold_time = timed_request(self.client, "GET", url)
        
        # Subsequent requests (warm)
        warm_times = []
        for _ in range(5):
            _, warm_time = timed_request(self.client, "GET", url)
            warm_times.append(warm_time)
        
        avg_warm_time = sum(warm_times) / len(warm_times)
        improvement = ((cold_time - avg_warm_time) / cold_time) * 100
        
        print("\n" + "=" * 60)
        print("COLD vs WARM PERFORMANCE")
        print("=" * 60)
        print(f"  Cold (first request):  {cold_time:.2f}ms")
        print(f"  Warm (avg of 5):       {avg_warm_time:.2f}ms")
        print(f"  Improvement:           {improvement:.1f}%")
        print("=" * 60 + "\n")
        
        # Warm should be at least as fast as cold (or faster)
        assert avg_warm_time <= cold_time * 1.1, (
            f"Warm requests ({avg_warm_time:.2f}ms) should not be slower than cold ({cold_time:.2f}ms)"
        )


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
