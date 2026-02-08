"""
Locust Load Testing Script

Simulates realistic user behavior for load testing:
- Mix of product browsing and outfit generation
- Target: 100 concurrent users
- Duration: 5 minutes

Usage:
    locust -f locustfile.py --host=http://localhost:8000
    
    Or headless:
    locust -f locustfile.py --host=http://localhost:8000 --headless -u 100 -r 10 -t 5m
"""

from locust import HttpUser, task, between, events
import random
import time
import json
from datetime import datetime


# =============================================================================
# CONFIGURATION
# =============================================================================

SAMPLE_SKUS = [
    "top-1", "top-2", "top-3", "top-4", "top-5",
    "bottom-1", "bottom-2", "bottom-3",
    "shoe-1", "shoe-2", "shoe-3",
    "acc-1", "acc-2", "acc-3", "acc-4"
]

OCCASIONS = ["casual", "formal", "business", "party", "outdoor"]
SEASONS = ["spring", "summer", "fall", "winter"]
STYLES = ["minimal", "classic", "trendy", "sporty", "elegant"]


# =============================================================================
# METRICS COLLECTION
# =============================================================================

class MetricsCollector:
    """Collect and report custom metrics."""
    
    def __init__(self):
        self.recommendations_generated = 0
        self.products_viewed = 0
        self.cache_hits = 0
        self.cache_misses = 0
        self.errors = []
        self.response_times = {
            "recommendations": [],
            "products": [],
            "health": []
        }
    
    def record(self, endpoint_type: str, response_time: float, cache_hit: bool = False):
        self.response_times[endpoint_type].append(response_time)
        if cache_hit:
            self.cache_hits += 1
        else:
            self.cache_misses += 1
    
    def report(self):
        print("\n" + "=" * 70)
        print("LOAD TEST SUMMARY")
        print("=" * 70)
        
        for endpoint, times in self.response_times.items():
            if times:
                avg = sum(times) / len(times)
                p95 = sorted(times)[int(len(times) * 0.95)] if len(times) > 20 else max(times)
                print(f"  {endpoint.capitalize()}:")
                print(f"    Requests: {len(times)}")
                print(f"    Avg: {avg:.2f}ms, P95: {p95:.2f}ms")
        
        total = self.cache_hits + self.cache_misses
        if total > 0:
            print(f"  Cache Hit Rate: {self.cache_hits/total:.1%}")
        
        print("=" * 70)


metrics = MetricsCollector()


@events.test_stop.add_listener
def on_test_stop(environment, **kwargs):
    """Print metrics report when test ends."""
    metrics.report()


# =============================================================================
# USER BEHAVIOR
# =============================================================================

class OutfitRecommenderUser(HttpUser):
    """
    Simulates realistic user behavior on the outfit recommender.
    
    User Flow:
    1. Check health (on start)
    2. Browse products (60% of actions)
    3. Generate outfits (30% of actions)
    4. View with filters (10% of actions)
    """
    
    # Wait 1-3 seconds between requests (realistic browsing)
    wait_time = between(1, 3)
    
    def on_start(self):
        """Called when user starts - check API health."""
        self.client.get("/api/v1/health", name="/health")
        self.viewed_products = []
    
    @task(6)
    def browse_products(self):
        """Browse product catalog (60% weight)."""
        start = time.perf_counter()
        
        with self.client.get(
            "/api/v1/products",
            name="/products",
            catch_response=True
        ) as response:
            elapsed = (time.perf_counter() - start) * 1000
            
            if response.status_code == 200:
                metrics.record("products", elapsed)
                metrics.products_viewed += 1
                
                # Track products for later recommendation requests
                data = response.json()
                if data.get("products"):
                    product_ids = [p.get("id") for p in data["products"][:10]]
                    self.viewed_products = product_ids
            else:
                response.failure(f"Status {response.status_code}")
    
    @task(3)
    def generate_outfit(self):
        """Generate outfit recommendations (30% weight)."""
        # Use a viewed product if available, else random
        if self.viewed_products:
            sku = random.choice(self.viewed_products)
        else:
            sku = random.choice(SAMPLE_SKUS)
        
        start = time.perf_counter()
        
        with self.client.get(
            f"/api/v1/recommendations/{sku}",
            name="/recommendations/[sku]",
            catch_response=True
        ) as response:
            elapsed = (time.perf_counter() - start) * 1000
            
            if response.status_code == 200:
                cache_hit = response.headers.get("X-Cache-Hit", "").lower() == "true"
                metrics.record("recommendations", elapsed, cache_hit)
                metrics.recommendations_generated += 1
            elif response.status_code == 404:
                # Product not found is acceptable
                response.success()
            else:
                response.failure(f"Status {response.status_code}")
    
    @task(1)
    def generate_outfit_with_filters(self):
        """Generate outfit with filters (10% weight)."""
        sku = random.choice(SAMPLE_SKUS)
        
        # Random filter combination
        params = {}
        if random.random() > 0.5:
            params["max_price"] = random.choice([200, 300, 500, 800])
        if random.random() > 0.5:
            params["occasion"] = random.choice(OCCASIONS)
        if random.random() > 0.7:
            params["season"] = random.choice(SEASONS)
        if random.random() > 0.7:
            params["style"] = random.choice(STYLES)
        
        start = time.perf_counter()
        
        with self.client.get(
            f"/api/v1/recommendations/{sku}",
            params=params,
            name="/recommendations/[sku] (filtered)",
            catch_response=True
        ) as response:
            elapsed = (time.perf_counter() - start) * 1000
            
            if response.status_code == 200:
                metrics.record("recommendations", elapsed)
            elif response.status_code == 404:
                response.success()
            else:
                response.failure(f"Status {response.status_code}")


class PowerUser(HttpUser):
    """
    Simulates power users who make rapid requests.
    Represents ~10% of traffic with higher frequency.
    """
    
    weight = 1  # 1/10 ratio to regular users
    wait_time = between(0.5, 1.5)
    
    @task
    def rapid_recommendations(self):
        """Rapidly generate recommendations for different products."""
        for sku in random.sample(SAMPLE_SKUS, min(3, len(SAMPLE_SKUS))):
            self.client.get(
                f"/api/v1/recommendations/{sku}",
                name="/recommendations/[sku] (power user)"
            )


# =============================================================================
# SPIKE TEST USER
# =============================================================================

class SpikeUser(HttpUser):
    """
    User for spike testing - minimal wait time.
    Use with: locust -f locustfile.py -u 200 -r 50 -t 1m
    """
    
    weight = 0  # Disabled by default, set to 1 for spike tests
    wait_time = between(0.1, 0.3)
    
    @task
    def spike_recommendations(self):
        """Hammer the recommendations endpoint."""
        sku = random.choice(SAMPLE_SKUS)
        self.client.get(f"/api/v1/recommendations/{sku}")
