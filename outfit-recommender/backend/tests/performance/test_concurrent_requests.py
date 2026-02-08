"""
Test: Concurrent Requests

Validates system behavior under concurrent load:
- 50 concurrent users
- 10 requests each
- Response time tracking
- Race condition detection
"""

import pytest
import asyncio
import httpx
import time
from collections import Counter
from conftest import (
    BASE_URL, API_PREFIX, SAMPLE_PRODUCT_SKUS,
    MAX_RESPONSE_TIME_MS,
    PerformanceResult, async_timed_request, print_performance_report
)


class TestConcurrentRequests:
    """Test suite for concurrent request handling."""
    
    CONCURRENT_USERS = 50
    REQUESTS_PER_USER = 10
    
    @pytest.fixture(autouse=True)
    def setup(self):
        self.endpoint = f"{BASE_URL}{API_PREFIX}/recommendations"
        self.products_endpoint = f"{BASE_URL}{API_PREFIX}/products"
    
    @pytest.mark.asyncio
    async def test_50_concurrent_users(self, sample_skus):
        """
        Simulate 50 concurrent users, each making 10 requests.
        Track response times and success rates under load.
        """
        async with httpx.AsyncClient(timeout=30.0) as client:
            tasks = []
            
            # Create tasks for each "user"
            for user_id in range(self.CONCURRENT_USERS):
                for req_id in range(self.REQUESTS_PER_USER):
                    sku = sample_skus[(user_id + req_id) % len(sample_skus)]
                    url = f"{self.endpoint}/{sku}"
                    task = self._make_request(client, url, user_id, req_id)
                    tasks.append(task)
            
            # Execute all requests concurrently
            start_time = time.perf_counter()
            results = await asyncio.gather(*tasks, return_exceptions=True)
            total_duration = (time.perf_counter() - start_time) * 1000
            
            # Process results
            successful = []
            failed = []
            response_times = []
            
            for result in results:
                if isinstance(result, Exception):
                    failed.append(str(result))
                elif result["success"]:
                    successful.append(result)
                    response_times.append(result["elapsed_ms"])
                else:
                    failed.append(result)
            
            # Generate report
            perf_result = PerformanceResult(
                endpoint=self.endpoint,
                total_requests=len(results),
                successful_requests=len(successful),
                failed_requests=len(failed),
                response_times=response_times
            )
            
            print("\n" + "=" * 60)
            print("CONCURRENT LOAD TEST RESULTS")
            print("=" * 60)
            print(f"  Concurrent Users:      {self.CONCURRENT_USERS}")
            print(f"  Requests per User:     {self.REQUESTS_PER_USER}")
            print(f"  Total Requests:        {len(results)}")
            print(f"  Total Duration:        {total_duration:.2f}ms")
            print(f"  Requests/Second:       {len(results) / (total_duration / 1000):.2f}")
            print_performance_report(perf_result)
            
            if failed:
                print(f"\nFailed Requests ({len(failed)}):")
                for f in failed[:5]:
                    print(f"  - {f}")
            
            # Assertions
            success_rate = len(successful) / len(results)
            assert success_rate >= 0.95, (
                f"Success rate {success_rate:.1%} below 95% threshold"
            )
            
            assert perf_result.p95 < MAX_RESPONSE_TIME_MS * 1.5, (
                f"P95 under load ({perf_result.p95:.2f}ms) exceeds threshold"
            )
    
    async def _make_request(self, client: httpx.AsyncClient, url: str, user_id: int, req_id: int) -> dict:
        """Make a single request and return result details."""
        try:
            response, elapsed = await async_timed_request(client, "GET", url)
            return {
                "success": response.status_code == 200,
                "user_id": user_id,
                "req_id": req_id,
                "status_code": response.status_code,
                "elapsed_ms": elapsed,
                "url": url
            }
        except Exception as e:
            return {
                "success": False,
                "user_id": user_id,
                "req_id": req_id,
                "error": str(e),
                "elapsed_ms": 0,
                "url": url
            }
    
    @pytest.mark.asyncio
    async def test_race_condition_detection(self, sample_skus):
        """
        Check for race conditions by making identical concurrent requests.
        All responses should return consistent data.
        """
        sku = sample_skus[0]
        url = f"{self.endpoint}/{sku}"
        num_concurrent = 20
        
        async with httpx.AsyncClient(timeout=30.0) as client:
            tasks = [client.get(url) for _ in range(num_concurrent)]
            responses = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Filter successful responses
            successful_responses = [
                r for r in responses 
                if not isinstance(r, Exception) and r.status_code == 200
            ]
            
            # Check consistency
            outfit_counts = Counter()
            score_variations = []
            
            for response in successful_responses:
                data = response.json()
                
                # Track number of outfits returned
                num_outfits = len(data.get("outfits", []))
                outfit_counts[num_outfits] += 1
                
                # Track first outfit score (if present)
                if data.get("outfits"):
                    first_score = data["outfits"][0].get("score", {}).get("overall", 0)
                    score_variations.append(first_score)
            
            print("\n" + "=" * 60)
            print("RACE CONDITION CHECK")
            print("=" * 60)
            print(f"  Concurrent Requests:   {num_concurrent}")
            print(f"  Successful Responses:  {len(successful_responses)}")
            print(f"  Outfit Count Distribution: {dict(outfit_counts)}")
            
            if score_variations:
                score_variance = max(score_variations) - min(score_variations)
                print(f"  Score Min/Max:         {min(score_variations)}/{max(score_variations)}")
                print(f"  Score Variance:        {score_variance}")
            print("=" * 60 + "\n")
            
            # Assertions
            assert len(successful_responses) == num_concurrent, (
                f"Expected all {num_concurrent} requests to succeed"
            )
            
            # All responses should return same number of outfits
            assert len(outfit_counts) == 1, (
                f"Inconsistent outfit counts detected: {dict(outfit_counts)}"
            )
    
    @pytest.mark.asyncio
    async def test_mixed_endpoint_load(self, sample_skus):
        """
        Simulate realistic mixed traffic pattern:
        - 60% product browsing
        - 40% outfit generation
        """
        async with httpx.AsyncClient(timeout=30.0) as client:
            tasks = []
            
            for i in range(100):
                if i % 5 < 3:  # 60% product requests
                    url = self.products_endpoint
                else:  # 40% recommendation requests
                    sku = sample_skus[i % len(sample_skus)]
                    url = f"{self.endpoint}/{sku}"
                
                task = async_timed_request(client, "GET", url)
                tasks.append(task)
            
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            product_times = []
            rec_times = []
            
            for result in results:
                if isinstance(result, Exception):
                    continue
                response, elapsed = result
                if "/products" in str(response.url):
                    product_times.append(elapsed)
                else:
                    rec_times.append(elapsed)
            
            print("\n" + "=" * 60)
            print("MIXED ENDPOINT LOAD TEST")
            print("=" * 60)
            print(f"  Product Requests:      {len(product_times)}")
            print(f"  Recommendation Reqs:   {len(rec_times)}")
            if product_times:
                print(f"  Product Avg Time:      {sum(product_times)/len(product_times):.2f}ms")
            if rec_times:
                print(f"  Recommendation Avg:    {sum(rec_times)/len(rec_times):.2f}ms")
            print("=" * 60 + "\n")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
