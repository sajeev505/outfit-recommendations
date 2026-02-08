"""
API Endpoints for the Outfit Recommendation System.

Provides REST API endpoints for:
- POST /recommendations/generate - Generate outfit recommendations
- GET /products/{sku} - Get single product details
- GET /products - List products with pagination and filters
- GET /health - System health check with stats
"""

import time
import logging
from typing import Optional
from uuid import uuid4

from fastapi import APIRouter, HTTPException, Query, Request
from pydantic import BaseModel, Field

from app.models import (
    Product,
    ProductSummary,
    OutfitResponse,
)
from app.services.recommendation_service import (
    get_recommendation_engine,
    RecommendationResult,
)

logger = logging.getLogger(__name__)

# Router for recommendations API
router = APIRouter(tags=["recommendations"])


# =============================================================================
# REQUEST/RESPONSE MODELS
# =============================================================================

class UserPreferences(BaseModel):
    """User preferences for outfit recommendations."""
    max_price: Optional[float] = Field(
        default=None,
        description="Maximum total outfit price in INR"
    )
    occasion: Optional[str] = Field(
        default=None,
        description="Target occasion (casual, formal, party, etc.)"
    )
    season: Optional[str] = Field(
        default=None,
        description="Target season (winter, summer, spring, fall)"
    )
    style_preference: list[str] = Field(
        default_factory=list,
        description="Preferred style tags (streetwear, casual, formal, etc.)"
    )


class RecommendationRequest(BaseModel):
    """Request body for recommendation generation."""
    base_product_sku: str = Field(
        ...,
        description="SKU of the base product to build outfit around"
    )
    preferences: Optional[UserPreferences] = Field(
        default=None,
        description="Optional user preferences for filtering"
    )
    count: int = Field(
        default=5,
        ge=1,
        le=10,
        description="Number of outfit recommendations to generate"
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "base_product_sku": "PMUMYUKET945",
                    "preferences": {
                        "max_price": 15000,
                        "occasion": "casual",
                        "season": "winter",
                        "style_preference": ["streetwear"]
                    },
                    "count": 5
                }
            ]
        }
    }


class RecommendationResponse(BaseModel):
    """Response for recommendation generation."""
    request_id: str = Field(description="Unique request identifier")
    base_product: Optional[ProductSummary] = Field(
        default=None,
        description="Base product details"
    )
    outfits: list[OutfitResponse] = Field(
        default_factory=list,
        description="Generated outfit recommendations"
    )
    processing_time_ms: float = Field(
        description="Total processing time in milliseconds"
    )
    cache_hit: bool = Field(
        default=False,
        description="Whether results came from cache"
    )


class ProductListResponse(BaseModel):
    """Response for product list endpoint."""
    products: list[ProductSummary]
    total: int
    skip: int
    limit: int


class HealthResponse(BaseModel):
    """Response for health check endpoint."""
    status: str
    engine_initialized: bool
    product_count: int
    cache_stats: dict
    response_time_ms: float


# =============================================================================
# ENDPOINTS
# =============================================================================

@router.post("/recommendations/generate", response_model=RecommendationResponse)
async def generate_recommendations(
    request: RecommendationRequest,
    req: Request
) -> RecommendationResponse:
    """
    Generate outfit recommendations based on a base product.
    
    Takes a base product SKU and optional preferences, returns up to 10
    outfit combinations with match scores and reasoning.
    
    Response time target: < 1 second
    """
    start_time = time.perf_counter()
    request_id = f"req_{uuid4().hex[:12]}"
    
    logger.info(f"[{request_id}] Generating recommendations for SKU: {request.base_product_sku}")
    
    # Get recommendation engine
    engine = get_recommendation_engine()
    if not engine:
        raise HTTPException(
            status_code=503,
            detail="Recommendation engine not initialized. Server is starting up."
        )
    
    # Convert preferences to dict for engine
    preferences_dict = None
    if request.preferences:
        preferences_dict = {
            "max_price": request.preferences.max_price,
            "occasion": request.preferences.occasion,
            "season": request.preferences.season,
            "style_preference": request.preferences.style_preference,
        }
    
    try:
        # Generate recommendations
        result: RecommendationResult = engine.recommend(
            base_product_sku=request.base_product_sku,
            count=request.count,
            preferences=preferences_dict
        )
    except ValueError as e:
        # Product not found
        raise HTTPException(
            status_code=404,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"[{request_id}] Error generating recommendations: {e}")
        raise HTTPException(
            status_code=500,
            detail="Internal error generating recommendations"
        )
    
    # Convert outfits to response format
    outfit_responses = [OutfitResponse.from_outfit(outfit) for outfit in result.outfits]
    
    # Build response
    processing_time = (time.perf_counter() - start_time) * 1000
    
    response = RecommendationResponse(
        request_id=request_id,
        base_product=ProductSummary.from_product(result.base_product) if result.base_product else None,
        outfits=outfit_responses,
        processing_time_ms=processing_time,
        cache_hit=result.cache_hit
    )
    
    logger.info(f"[{request_id}] Generated {len(outfit_responses)} outfits in {processing_time:.2f}ms")
    
    return response


@router.get("/products/{sku}", response_model=ProductSummary)
async def get_product(sku: str) -> ProductSummary:
    """
    Get details for a single product by SKU.
    
    Returns 404 if product is not found.
    """
    engine = get_recommendation_engine()
    if not engine:
        raise HTTPException(
            status_code=503,
            detail="Recommendation engine not initialized"
        )
    
    product = engine.get_product(sku)
    if not product:
        raise HTTPException(
            status_code=404,
            detail=f"Product not found: {sku}"
        )
    
    return ProductSummary.from_product(product)


@router.get("/products", response_model=ProductListResponse)
async def list_products(
    skip: int = Query(default=0, ge=0, description="Number of products to skip"),
    limit: int = Query(default=20, ge=1, le=100, description="Maximum products to return"),
    category: Optional[str] = Query(default=None, description="Filter by category"),
    price_min: Optional[float] = Query(default=None, ge=0, description="Minimum price filter"),
    price_max: Optional[float] = Query(default=None, ge=0, description="Maximum price filter"),
    search: Optional[str] = Query(default=None, description="Search in title/description")
) -> ProductListResponse:
    """
    List all products with optional filtering and pagination.
    
    Supports filtering by category, price range, and text search.
    """
    engine = get_recommendation_engine()
    if not engine:
        raise HTTPException(
            status_code=503,
            detail="Recommendation engine not initialized"
        )
    
    # Start with all products
    products = engine.products
    
    # Apply category filter
    if category:
        category_lower = category.lower()
        products = [
            p for p in products 
            if p.computed_category.value.lower() == category_lower
            or (p.category and p.category.lower() == category_lower)
            or (p.sub_category and p.sub_category.lower() == category_lower)
        ]
    
    # Apply price filters
    if price_min is not None:
        products = [p for p in products if p.price >= price_min]
    if price_max is not None:
        products = [p for p in products if p.price <= price_max]
    
    # Apply search filter
    if search:
        search_lower = search.lower()
        products = [
            p for p in products
            if search_lower in p.title.lower()
            or (p.description and search_lower in p.description.lower())
            or any(search_lower in tag.lower() for tag in p.tags)
        ]
    
    # Get total count before pagination
    total = len(products)
    
    # Apply pagination
    paginated = products[skip:skip + limit]
    
    # Convert to summaries
    summaries = [ProductSummary.from_product(p) for p in paginated]
    
    return ProductListResponse(
        products=summaries,
        total=total,
        skip=skip,
        limit=limit
    )


@router.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """
    System health check endpoint.
    
    Returns engine status, product count, and cache statistics.
    """
    from app.core.cache import get_cache
    
    start_time = time.perf_counter()
    
    engine = get_recommendation_engine()
    cache = get_cache()
    
    # Get cache stats
    cache_stats = cache.get_stats()
    
    if engine:
        response_time = (time.perf_counter() - start_time) * 1000
        
        return HealthResponse(
            status="healthy",
            engine_initialized=True,
            product_count=len(engine.products),
            cache_stats=cache_stats,
            response_time_ms=response_time
        )
    else:
        response_time = (time.perf_counter() - start_time) * 1000
        
        return HealthResponse(
            status="starting",
            engine_initialized=False,
            product_count=0,
            cache_stats=cache_stats,
            response_time_ms=response_time
        )


@router.get("/metrics")
async def get_metrics() -> dict:
    """
    Performance metrics dashboard endpoint.
    
    Returns aggregate statistics including:
    - Response time percentiles (avg, p50, p95, p99)
    - Total and tracked request counts
    - Cache hit rates
    - Per-endpoint statistics
    - Slowest endpoint identification
    """
    from app.utils.monitoring import get_tracker
    
    tracker = get_tracker()
    metrics = tracker.get_metrics()
    
    # Format for dashboard display
    return {
        "response_times": {
            "avg_ms": metrics["avg_response_time_ms"],
            "p50_ms": metrics["p50_response_time_ms"],
            "p95_ms": metrics["p95_response_time_ms"],
            "p99_ms": metrics["p99_response_time_ms"],
            "min_ms": metrics["min_response_time_ms"],
            "max_ms": metrics["max_response_time_ms"]
        },
        "requests": {
            "total": metrics["total_requests"],
            "tracked": metrics["tracked_requests"],
            "errors": metrics["error_count"],
            "error_rate": metrics["error_rate"]
        },
        "cache": {
            "hit_rate": metrics["cache_hit_rate"],
            "hits": metrics["cache_hits"],
            "misses": metrics["cache_misses"]
        },
        "bottlenecks": {
            "slowest_endpoint": metrics["slowest_endpoint"],
            "slowest_avg_ms": metrics["slowest_avg_ms"]
        },
        "endpoint_stats": metrics["endpoint_stats"]
    }


@router.get("/metrics/recent")
async def get_recent_requests(n: int = Query(default=10, le=100)) -> dict:
    """Get the N most recent requests for debugging."""
    from app.utils.monitoring import get_tracker
    
    tracker = get_tracker()
    return {
        "recent_requests": tracker.get_recent_requests(n)
    }


@router.get("/warmer/health")
async def get_warmer_health() -> dict:
    """Get cache warmer health status."""
    from app.workers.cache_warmer import get_cache_warmer
    
    warmer = get_cache_warmer()
    if warmer:
        return warmer.get_health()
    else:
        return {
            "status": "not_initialized",
            "enabled": False
        }

