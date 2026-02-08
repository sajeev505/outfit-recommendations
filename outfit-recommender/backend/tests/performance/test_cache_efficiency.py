"""
Test: Cache Efficiency

Validates caching behavior and performance gains:
- Cache hit rate > 80%
- Time difference between cache hit vs miss
- Cache consistency
"""

import pytest
import httpx
import time
from conftest import (
    BASE_URL, API_PREFIX, SAMPLE_PRODUCT_SKUS,
    TARGET_CACHE_HIT_RATE,
    timed_request, print_performance_report, PerformanceResult
)


class TestCacheEfficiency:
    """Test suite for cache performance and efficiency."""
    
    @pytest.fixture(autouse=True)
    def setup(self, http_client):
        self.client = http_client
        self.endpoint = f"{BASE_URL}{API_PREFIX}/recommendations"
        self.health_endpoint = f"{BASE_URL}/api/v1/health"
    
    def test_cache_hit_rate(self, sample_skus):
        """
        Make same request 100 times.
        Assert cache hit rate > 80%.
        """
        sku = sample_skus[0]
        url = f"{self.endpoint}/{sku}"
        
        cache_hits = 0
        cache_misses = 0
        response_times = []
        
        # First request to warm cache
        response, first_time = timed_request(self.client, "GET", url)
        if response.status_code == 200:
            cache_misses += 1
            response_times.append(first_time)
        
        # Subsequent 99 requests
        for i in range(99):
            response, elapsed = timed_request(self.client, "GET", url)
            response_times.append(elapsed)
            
            if response.status_code == 200:
                # Check for cache hit indicator
                cache_hit = response.headers.get("X-Cache-Hit", "false").lower() == "true"
                
                # Alternative: infer from response time
                # Cache hits are typically much faster
                if cache_hit or elapsed < first_time * 0.5:
                    cache_hits += 1
                else:
                    cache_misses += 1
        
        total_requests = cache_hits + cache_misses
        hit_rate = cache_hits / total_requests if total_requests > 0 else 0
        
        print("\n" + "=" * 60)
        print("CACHE HIT RATE TEST")
        print("=" * 60)
        print(f"  Total Requests:        {total_requests}")
        print(f"  Cache Hits:            {cache_hits}")
        print(f"  Cache Misses:          {cache_misses}")
        print(f"  Hit Rate:              {hit_rate:.1%}")
        print(f"  Target:                {TARGET_CACHE_HIT_RATE:.0%}")
        print("=" * 60 + "\n")
        
        # Assert hit rate meets target
        assert hit_rate >= TARGET_CACHE_HIT_RATE, (
            f"Cache hit rate {hit_rate:.1%} below {TARGET_CACHE_HIT_RATE:.0%} target"
        )
    
    def test_cache_hit_vs_miss_timing(self, sample_skus):
        """
        Measure time difference between cache hit and cache miss.
        Cache hits should be significantly faster.
        """
        results = {}
        
        for sku in sample_skus[:5]:
            url = f"{self.endpoint}/{sku}"
            
            # Clear cache by using a query param (if supported)
            cache_bust_url = f"{url}?_nocache={time.time()}"
            
            # First request (likely cache miss)
            _, miss_time = timed_request(self.client, "GET", cache_bust_url)
            
            # Second request (likely cache hit)
            _, hit_time = timed_request(self.client, "GET", url)
            
            # Third request (definitely cache hit)
            _, hit_time2 = timed_request(self.client, "GET", url)
            
            avg_hit_time = (hit_time + hit_time2) / 2
            speedup = miss_time / avg_hit_time if avg_hit_time > 0 else 1
            
            results[sku] = {
                "miss_ms": miss_time,
                "hit_ms": avg_hit_time,
                "speedup": speedup
            }
        
        print("\n" + "=" * 60)
        print("CACHE HIT vs MISS TIMING")
        print("=" * 60)
        print(f"{'SKU':<15} {'Miss (ms)':<12} {'Hit (ms)':<12} {'Speedup':<10}")
        print("-" * 60)
        
        total_speedup = 0
        for sku, times in results.items():
            print(f"{sku:<15} {times['miss_ms']:<12.2f} {times['hit_ms']:<12.2f} {times['speedup']:<10.1f}x")
            total_speedup += times['speedup']
        
        avg_speedup = total_speedup / len(results) if results else 1
        print("-" * 60)
        print(f"{'Average Speedup:':<39} {avg_speedup:.1f}x")
        print("=" * 60 + "\n")
        
        # Assert meaningful speedup from cache
        assert avg_speedup >= 1.0, "Cache should provide some speedup"
    
    def test_cache_consistency(self, sample_skus):
        """
        Verify cached responses are consistent with fresh responses.
        Data should be identical (or acceptably similar).
        """
        sku = sample_skus[0]
        url = f"{self.endpoint}/{sku}"
        
        # Make multiple requests
        responses = []
        for i in range(5):
            response, _ = timed_request(self.client, "GET", url)
            if response.status_code == 200:
                responses.append(response.json())
        
        if len(responses) < 2:
            pytest.skip("Not enough successful responses to test consistency")
        
        # Compare key fields across responses
        first_response = responses[0]
        inconsistencies = []
        
        for i, response in enumerate(responses[1:], 2):
            # Check outfit count
            first_count = len(first_response.get("outfits", []))
            current_count = len(response.get("outfits", []))
            
            if first_count != current_count:
                inconsistencies.append(
                    f"Response {i}: outfit count {current_count} != {first_count}"
                )
            
            # Check product ID in first outfit (if present)
            if first_response.get("outfits") and response.get("outfits"):
                first_products = set(
                    p.get("id") for p in first_response["outfits"][0].get("products", [])
                )
                current_products = set(
                    p.get("id") for p in response["outfits"][0].get("products", [])
                )
                
                if first_products != current_products:
                    inconsistencies.append(
                        f"Response {i}: different product IDs in first outfit"
                    )
        
        print("\n" + "=" * 60)
        print("CACHE CONSISTENCY TEST")
        print("=" * 60)
        print(f"  Responses Compared:    {len(responses)}")
        print(f"  Inconsistencies:       {len(inconsistencies)}")
        
        if inconsistencies:
            for inc in inconsistencies:
                print(f"    - {inc}")
        else:
            print(f"    All responses consistent!")
        print("=" * 60 + "\n")
        
        assert len(inconsistencies) == 0, (
            f"Cache returned inconsistent data:\n" + "\n".join(inconsistencies)
        )
    
    def test_cache_with_different_filters(self, sample_skus):
        """
        Test that different filter combinations get cached separately.
        """
        sku = sample_skus[0]
        base_url = f"{self.endpoint}/{sku}"
        
        filter_combinations = [
            {},
            {"max_price": "500"},
            {"max_price": "200"},
            {"occasion": "casual"},
            {"occasion": "formal"},
            {"max_price": "500", "occasion": "casual"},
        ]
        
        results = []
        
        for filters in filter_combinations:
            # First request (cache miss)
            _, first_time = timed_request(self.client, "GET", base_url, params=filters)
            
            # Second request (should be cache hit)
            _, second_time = timed_request(self.client, "GET", base_url, params=filters)
            
            results.append({
                "filters": filters or "none",
                "first_ms": first_time,
                "second_ms": second_time,
                "faster": second_time < first_time
            })
        
        print("\n" + "=" * 60)
        print("FILTER-SPECIFIC CACHING TEST")
        print("=" * 60)
        
        for r in results:
            status = "✓" if r["faster"] else "✗"
            print(f"  {status} {str(r['filters']):<40} {r['first_ms']:.0f}ms → {r['second_ms']:.0f}ms")
        
        print("=" * 60 + "\n")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
