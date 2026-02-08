"""
Background Cache Warmer for Outfit Recommendation Engine.

Continuously pre-generates AI reasoning and outfits for popular products
to ensure fast response times for users.

Features:
- Priority-based product selection
- Hourly warming for top 50 products
- Daily warming for full catalog
- Rate limiting to respect API limits
- Graceful shutdown support

Reference: AI_INTEGRATION.md Pattern 1 (Pre-warming Cache)
"""

import time
import asyncio
import logging
import threading
from typing import Optional
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum

logger = logging.getLogger(__name__)


# =============================================================================
# CONFIGURATION
# =============================================================================

class WarmingStrategy(str, Enum):
    HOURLY = "hourly"      # Top 50 products every hour
    DAILY = "daily"        # All products once per day
    ON_DEMAND = "on_demand"  # Triggered manually


@dataclass
class WarmingConfig:
    """Configuration for cache warming."""
    hourly_limit: int = 50
    daily_limit: int = 500
    outfits_per_product: int = 3
    rate_limit_delay: float = 0.5  # seconds between AI calls
    hourly_interval: int = 3600    # 1 hour
    daily_interval: int = 86400    # 24 hours
    enabled: bool = True


# =============================================================================
# PRODUCT ANALYTICS (Simple In-Memory Tracker)
# =============================================================================

class ProductAnalytics:
    """
    Track product request analytics for prioritization.
    
    In production, this would connect to a proper analytics system.
    """
    
    def __init__(self):
        self._request_counts: dict[str, int] = {}
        self._last_request_time: dict[str, float] = {}
        self._last_cache_time: dict[str, float] = {}
    
    def record_request(self, sku: str):
        """Record a product request."""
        self._request_counts[sku] = self._request_counts.get(sku, 0) + 1
        self._last_request_time[sku] = time.time()
    
    def record_cache_update(self, sku: str):
        """Record when a product's cache was updated."""
        self._last_cache_time[sku] = time.time()
    
    def get_priority_score(self, sku: str) -> float:
        """
        Calculate priority score for a product.
        
        Formula: request_count × (1 / time_since_last_cache)
        Higher score = higher priority for cache warming
        """
        request_count = self._request_counts.get(sku, 0)
        last_cache = self._last_cache_time.get(sku, 0)
        
        # Time since last cache (minimum 1 hour to avoid division issues)
        time_since_cache = max(time.time() - last_cache, 3600)
        
        # Score: more requests + longer since cache = higher priority
        return request_count * (3600 / time_since_cache)
    
    def get_top_products(self, limit: int = 50) -> list[str]:
        """Get top products by request count."""
        sorted_skus = sorted(
            self._request_counts.keys(),
            key=lambda s: self._request_counts.get(s, 0),
            reverse=True
        )
        return sorted_skus[:limit]
    
    def get_priority_sorted(self, skus: list[str]) -> list[str]:
        """Sort SKUs by priority score."""
        return sorted(skus, key=lambda s: self.get_priority_score(s), reverse=True)


# =============================================================================
# WARMING STATS
# =============================================================================

@dataclass
class WarmingStats:
    """Track cache warming statistics."""
    total_warmed: int = 0
    total_errors: int = 0
    last_hourly_run: Optional[datetime] = None
    last_daily_run: Optional[datetime] = None
    current_batch_progress: int = 0
    current_batch_total: int = 0
    is_running: bool = False
    
    def to_dict(self) -> dict:
        return {
            "total_warmed": self.total_warmed,
            "total_errors": self.total_errors,
            "last_hourly_run": self.last_hourly_run.isoformat() if self.last_hourly_run else None,
            "last_daily_run": self.last_daily_run.isoformat() if self.last_daily_run else None,
            "current_progress": f"{self.current_batch_progress}/{self.current_batch_total}",
            "is_running": self.is_running
        }


# =============================================================================
# CACHE WARMER
# =============================================================================

class CacheWarmer:
    """
    Background worker that pre-generates cache entries.
    
    Runs in a background thread to avoid blocking the main application.
    Uses asyncio internally for AI calls.
    
    Usage:
        warmer = CacheWarmer(engine, cache, ai_service)
        warmer.start()
        
        # On shutdown
        warmer.stop()
    """
    
    def __init__(
        self,
        engine,             # RecommendationEngine
        cache,              # CacheManager
        ai_service,         # AIService
        config: Optional[WarmingConfig] = None
    ):
        self._engine = engine
        self._cache = cache
        self._ai_service = ai_service
        self._config = config or WarmingConfig()
        
        self._analytics = ProductAnalytics()
        self._stats = WarmingStats()
        
        self._running = False
        self._thread: Optional[threading.Thread] = None
        self._stop_event = threading.Event()
        
        logger.info("CacheWarmer initialized")
    
    @property
    def stats(self) -> WarmingStats:
        return self._stats
    
    @property
    def analytics(self) -> ProductAnalytics:
        return self._analytics
    
    def start(self):
        """Start the background warming thread."""
        if self._running:
            logger.warning("CacheWarmer already running")
            return
        
        if not self._config.enabled:
            logger.info("CacheWarmer is disabled by configuration")
            return
        
        self._running = True
        self._stop_event.clear()
        self._thread = threading.Thread(target=self._run_loop, daemon=True)
        self._thread.start()
        logger.info("CacheWarmer started")
    
    def stop(self, timeout: float = 10.0):
        """Stop the background warming thread gracefully."""
        if not self._running:
            return
        
        logger.info("Stopping CacheWarmer...")
        self._running = False
        self._stop_event.set()
        
        if self._thread:
            self._thread.join(timeout=timeout)
            if self._thread.is_alive():
                logger.warning("CacheWarmer did not stop gracefully")
        
        logger.info("CacheWarmer stopped")
    
    def _run_loop(self):
        """Main loop running in background thread."""
        # Create event loop for this thread
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        try:
            loop.run_until_complete(self._async_main_loop())
        except Exception as e:
            logger.error(f"CacheWarmer loop error: {e}")
        finally:
            loop.close()
    
    async def _async_main_loop(self):
        """Async main loop for warming operations."""
        last_hourly = datetime.min
        last_daily = datetime.min
        
        while self._running and not self._stop_event.is_set():
            now = datetime.now()
            
            try:
                # Check if hourly warming is due
                if (now - last_hourly).total_seconds() >= self._config.hourly_interval:
                    await self._run_hourly_warming()
                    last_hourly = now
                    self._stats.last_hourly_run = now
                
                # Check if daily warming is due
                if (now - last_daily).total_seconds() >= self._config.daily_interval:
                    await self._run_daily_warming()
                    last_daily = now
                    self._stats.last_daily_run = now
                
            except Exception as e:
                logger.error(f"Warming cycle error: {e}")
                self._stats.total_errors += 1
            
            # Sleep for 60 seconds between checks
            for _ in range(60):
                if self._stop_event.is_set():
                    break
                await asyncio.sleep(1)
    
    async def _run_hourly_warming(self):
        """Run hourly warming for top products."""
        logger.info(f"Starting hourly warming (top {self._config.hourly_limit} products)")
        self._stats.is_running = True
        
        try:
            # Get top products by analytics or fall back to all products
            if self._analytics._request_counts:
                skus = self._analytics.get_top_products(self._config.hourly_limit)
            else:
                # No analytics yet, use first N products
                skus = [p.sku_id for p in self._engine.products[:self._config.hourly_limit]]
            
            await self._warm_products(skus, WarmingStrategy.HOURLY)
            
        finally:
            self._stats.is_running = False
        
        logger.info("Hourly warming complete")
    
    async def _run_daily_warming(self):
        """Run daily warming for all products."""
        logger.info(f"Starting daily warming (up to {self._config.daily_limit} products)")
        self._stats.is_running = True
        
        try:
            # Get all products, prioritized
            all_skus = [p.sku_id for p in self._engine.products[:self._config.daily_limit]]
            prioritized = self._analytics.get_priority_sorted(all_skus)
            
            await self._warm_products(prioritized, WarmingStrategy.DAILY)
            
        finally:
            self._stats.is_running = False
        
        logger.info("Daily warming complete")
    
    async def _warm_products(self, skus: list[str], strategy: WarmingStrategy):
        """Warm cache for a list of products."""
        self._stats.current_batch_total = len(skus)
        self._stats.current_batch_progress = 0
        
        for sku in skus:
            if self._stop_event.is_set():
                logger.info("Warming interrupted by stop signal")
                break
            
            try:
                await self._warm_product(sku)
                self._stats.total_warmed += 1
                self._analytics.record_cache_update(sku)
                
            except Exception as e:
                logger.warning(f"Failed to warm product {sku}: {e}")
                self._stats.total_errors += 1
            
            self._stats.current_batch_progress += 1
            
            # Log progress every 10 products
            if self._stats.current_batch_progress % 10 == 0:
                logger.info(
                    f"Warming progress: {self._stats.current_batch_progress}/"
                    f"{self._stats.current_batch_total}"
                )
            
            # Rate limiting
            await asyncio.sleep(self._config.rate_limit_delay)
    
    async def _warm_product(self, sku: str):
        """Warm cache for a single product."""
        # Check if already cached recently
        cache_key = f"warmed:{sku}"
        if self._cache.exists(cache_key):
            return  # Skip, already warmed
        
        # Generate recommendations
        try:
            result = self._engine.recommend(sku, count=self._config.outfits_per_product)
        except ValueError:
            return  # Product not found
        
        # Generate AI reasoning for each outfit
        for outfit in result.outfits:
            reasoning_key = f"ai_reasoning:{outfit.outfit_id}"
            
            if not self._cache.exists(reasoning_key):
                # Build outfit dict for AI service
                outfit_dict = self._build_outfit_dict(result.base_product, outfit)
                
                # Generate reasoning
                reasoning = await self._ai_service.generate_outfit_reasoning(outfit_dict)
                
                # Cache reasoning (1 hour TTL)
                self._cache.set(reasoning_key, reasoning, ttl=3600)
        
        # Mark product as warmed (30 min TTL to allow re-warming)
        self._cache.set(cache_key, True, ttl=1800)
    
    def _build_outfit_dict(self, base_product, outfit) -> dict:
        """Build outfit dictionary for AI service."""
        def get_color(product):
            if hasattr(product, 'attributes') and product.attributes:
                return product.attributes.colors.primary if product.attributes.colors else "unknown"
            return "unknown"
        
        return {
            "base_product": {
                "title": base_product.title if base_product else "Unknown",
                "color": get_color(base_product) if base_product else "unknown",
                "category": base_product.computed_category.value if base_product else "unknown",
                "style": list(base_product.attributes.style_tags)[:2] if hasattr(base_product, 'attributes') and base_product.attributes.style_tags else ["casual"]
            },
            "components": {
                "top": {
                    "title": outfit.components.top.title if outfit.components.top else None,
                    "color": get_color(outfit.components.top) if outfit.components.top else None
                },
                "bottom": {
                    "title": outfit.components.bottom.title if outfit.components.bottom else None,
                    "color": get_color(outfit.components.bottom) if outfit.components.bottom else None
                },
                "footwear": {
                    "title": outfit.components.footwear.title if outfit.components.footwear else None,
                    "color": get_color(outfit.components.footwear) if outfit.components.footwear else None
                }
            },
            "occasion": "casual"
        }
    
    async def warm_on_demand(self, skus: list[str]) -> dict:
        """Manually trigger warming for specific products."""
        if self._stats.is_running:
            return {"error": "Warming already in progress"}
        
        self._stats.is_running = True
        try:
            await self._warm_products(skus, WarmingStrategy.ON_DEMAND)
            return {
                "success": True,
                "warmed": len(skus),
                "stats": self._stats.to_dict()
            }
        finally:
            self._stats.is_running = False
    
    def get_health(self) -> dict:
        """Get health status for monitoring."""
        return {
            "status": "healthy" if self._running else "stopped",
            "enabled": self._config.enabled,
            "thread_alive": self._thread.is_alive() if self._thread else False,
            "stats": self._stats.to_dict(),
            "config": {
                "hourly_limit": self._config.hourly_limit,
                "daily_limit": self._config.daily_limit,
                "rate_limit_delay": self._config.rate_limit_delay
            }
        }


# =============================================================================
# SINGLETON INSTANCE
# =============================================================================

_warmer_instance: Optional[CacheWarmer] = None


def get_cache_warmer() -> Optional[CacheWarmer]:
    """Get the global CacheWarmer instance."""
    return _warmer_instance


def initialize_cache_warmer(
    engine,
    cache,
    ai_service,
    config: Optional[WarmingConfig] = None,
    auto_start: bool = True
) -> CacheWarmer:
    """Initialize and optionally start the global CacheWarmer."""
    global _warmer_instance
    
    _warmer_instance = CacheWarmer(engine, cache, ai_service, config)
    
    if auto_start:
        _warmer_instance.start()
    
    return _warmer_instance


def shutdown_cache_warmer(timeout: float = 10.0):
    """Shutdown the global CacheWarmer."""
    global _warmer_instance
    if _warmer_instance:
        _warmer_instance.stop(timeout)
        _warmer_instance = None
