"""
Cache Warming Service for the Outfit Recommendation Engine.

Provides functions to pre-generate and cache recommendations for
frequently requested products, improving response times for popular items.

Usage:
    from app.core.cache_warming import warm_cache
    
    # During startup
    await warm_cache(engine, cache, top_n=20)
"""

import time
import logging
from typing import Optional

logger = logging.getLogger(__name__)


async def warm_cache(
    engine,
    cache,
    top_n: int = 20,
    ttl: int = 1800  # 30 minutes
) -> dict:
    """
    Pre-generate outfit recommendations for top products.
    
    Identifies the most popular/relevant products and pre-caches
    their recommendations for faster responses.
    
    Args:
        engine: RecommendationEngine instance
        cache: CacheManager instance
        top_n: Number of products to pre-cache (default 20)
        ttl: Cache TTL in seconds (default 30 min)
        
    Returns:
        dict with warming statistics
    """
    from app.core.cache import make_outfit_cache_key
    
    logger.info(f"Starting cache warming for top {top_n} products...")
    start_time = time.perf_counter()
    
    stats = {
        "products_warmed": 0,
        "outfits_cached": 0,
        "errors": 0,
        "elapsed_ms": 0
    }
    
    # Get products to warm
    products_to_warm = get_hot_products(engine.products, top_n)
    
    for product in products_to_warm:
        try:
            # Generate recommendations
            result = engine.recommend(
                base_product_sku=product.sku_id,
                count=5,
                preferences=None
            )
            
            # Cache the result
            cache_key = make_outfit_cache_key(product.sku_id, None)
            
            # Convert outfits to serializable format
            cached_data = {
                "outfits": [outfit_to_dict(o) for o in result.outfits],
                "base_product_sku": product.sku_id,
                "cached_at": time.time()
            }
            
            cache.set(cache_key, cached_data, ttl=ttl)
            
            stats["products_warmed"] += 1
            stats["outfits_cached"] += len(result.outfits)
            
        except Exception as e:
            logger.warning(f"Failed to warm cache for {product.sku_id}: {e}")
            stats["errors"] += 1
    
    elapsed = (time.perf_counter() - start_time) * 1000
    stats["elapsed_ms"] = round(elapsed, 2)
    
    logger.info(
        f"Cache warming complete: {stats['products_warmed']} products, "
        f"{stats['outfits_cached']} outfits cached in {elapsed:.0f}ms"
    )
    
    # Also cache the hot products list
    hot_skus = [p.sku_id for p in products_to_warm]
    cache.set("hot_products", hot_skus, ttl=ttl)
    
    return stats


def get_hot_products(products: list, top_n: int = 20) -> list:
    """
    Select the most relevant products for cache warming.
    
    Selection criteria:
    1. Products with prices (likely more popular)
    2. Products across different categories (variety)
    3. Products with complete data (images, descriptions)
    
    Args:
        products: Full product list
        top_n: Number to select
        
    Returns:
        List of top products to cache
    """
    from app.models import ProductCategory
    
    # Score products by completeness and value
    scored = []
    for p in products:
        score = 0
        
        # Has price = +3
        if p.price and p.price > 0:
            score += 3
        
        # Has image = +2
        if p.image_url:
            score += 2
        
        # Has description = +1
        if p.description:
            score += 1
        
        # Has tags = +1
        if p.tags:
            score += 1
        
        scored.append((p, score))
    
    # Sort by score descending
    scored.sort(key=lambda x: x[1], reverse=True)
    
    # Take top products, ensuring category diversity
    selected = []
    category_counts: dict[ProductCategory, int] = {}
    max_per_category = top_n // 3  # Roughly equal distribution
    
    for product, score in scored:
        if len(selected) >= top_n:
            break
        
        category = product.computed_category
        current_count = category_counts.get(category, 0)
        
        # Limit per category to ensure diversity
        if current_count < max_per_category or len(selected) < top_n - 5:
            selected.append(product)
            category_counts[category] = current_count + 1
    
    return selected


def outfit_to_dict(outfit) -> dict:
    """
    Convert Outfit to a dictionary for caching.
    
    Includes only essential fields to minimize cache size.
    """
    from app.models import ProductSummary
    
    def product_to_dict(p) -> dict:
        if p is None:
            return None
        return {
            "sku_id": p.sku_id,
            "title": p.title,
            "price": p.price,
            "image_url": p.image_url,
            "category": p.computed_category.value,
            "brand": p.brand
        }
    
    return {
        "outfit_id": outfit.outfit_id,
        "base_product_sku": outfit.base_product_sku,
        "match_score": outfit.scores.match_score,
        "score_breakdown": {
            "color_harmony": outfit.scores.breakdown.color_harmony,
            "style_consistency": outfit.scores.breakdown.style_consistency,
            "occasion_fit": outfit.scores.breakdown.occasion_fit,
            "season_match": outfit.scores.breakdown.season_match,
            "budget_alignment": outfit.scores.breakdown.budget_alignment
        },
        "components": {
            "top": product_to_dict(outfit.components.top),
            "bottom": product_to_dict(outfit.components.bottom),
            "footwear": product_to_dict(outfit.components.footwear),
            "accessories": [product_to_dict(a) for a in outfit.components.accessories]
        },
        "reasoning": outfit.reasoning,
        "total_price": outfit.total_price
    }
