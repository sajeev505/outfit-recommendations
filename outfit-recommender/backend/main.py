"""
Outfit Recommender API - Main Application Entry Point

This module configures the FastAPI application with:
- CORS middleware for frontend access
- Request logging and timing middleware
- Global error handlers (400, 404, 500)
- Startup event to initialize recommendation engine
- API routers for recommendations and products
"""

import time
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.routes import router as api_router
from app.api.recommendations import router as recommendations_router

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


# =============================================================================
# STARTUP / SHUTDOWN EVENTS
# =============================================================================

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager.
    
    Handles startup (engine, cache warmer) and shutdown cleanup.
    """
    # Startup
    logger.info("Starting Outfit Recommender API...")
    
    engine = None
    try:
        engine = await initialize_recommendation_engine()
        logger.info("Recommendation engine initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize recommendation engine: {e}")
        # Don't crash - API will return 503 for recommendation endpoints
    
    # Start cache warmer (if engine is available)
    if engine:
        try:
            from app.core.cache import get_cache
            from app.services.ai_service import get_ai_service
            from app.workers.cache_warmer import initialize_cache_warmer
            
            cache = get_cache()
            ai_service = get_ai_service()
            initialize_cache_warmer(engine, cache, ai_service, auto_start=True)
            logger.info("Cache warmer started")
        except Exception as e:
            logger.warning(f"Failed to start cache warmer: {e}")
    
    yield
    
    # Shutdown
    logger.info("Shutting down Outfit Recommender API...")
    
    # Stop cache warmer
    try:
        from app.workers.cache_warmer import shutdown_cache_warmer
        shutdown_cache_warmer(timeout=5.0)
        logger.info("Cache warmer stopped")
    except Exception as e:
        logger.warning(f"Error stopping cache warmer: {e}")


async def initialize_recommendation_engine():
    """
    Initialize the recommendation engine with product data.
    
    Loads product catalog from JSON, builds color matrix, initializes cache,
    and warms cache with top products.
    """
    import json
    from pathlib import Path
    from app.models import Product
    from app.services.recommendation_service import initialize_engine
    from app.services.color_service import build_color_matrix
    from app.core.cache import get_cache, CACHE_KEY_COLOR_MATRIX
    from app.core.cache_warming import warm_cache
    
    # Initialize cache
    cache = get_cache()
    logger.info(f"Cache initialized with {cache.backend_name} backend")
    
    # Path to product data
    data_path = Path(__file__).parent / "data" / "products_clean.json"
    
    if not data_path.exists():
        logger.warning(f"Product data not found at {data_path}")
        logger.warning("Recommendation engine will not be available")
        return
    
    # Load product data
    logger.info(f"Loading products from {data_path}")
    with open(data_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    products_data = data.get("products", [])
    logger.info(f"Loaded {len(products_data)} products from JSON")
    
    # Convert to Product objects
    products = []
    for p_data in products_data:
        try:
            product = Product(**p_data)
            products.append(product)
        except Exception as e:
            logger.warning(f"Failed to parse product {p_data.get('sku_id', 'unknown')}: {e}")
    
    logger.info(f"Parsed {len(products)} valid products")
    
    # Try to get color matrix from cache
    color_matrix = cache.get(CACHE_KEY_COLOR_MATRIX)
    
    if color_matrix:
        logger.info("Loaded color matrix from cache")
    else:
        # Build color compatibility matrix
        logger.info("Building color compatibility matrix...")
        color_matrix = build_color_matrix(products)
        logger.info(f"Color matrix built with {len(color_matrix)} entries")
        
        # Cache the color matrix (long TTL - 24 hours)
        cache.set(CACHE_KEY_COLOR_MATRIX, color_matrix, ttl=86400)
        logger.info("Color matrix cached")
    
    # Initialize the engine
    engine = initialize_engine(products=products, color_matrix=color_matrix)
    logger.info(f"Recommendation engine ready with {len(engine.products)} products")
    
    # Warm cache with top products
    try:
        logger.info("Warming cache with top 20 products...")
        warming_stats = await warm_cache(engine, cache, top_n=20, ttl=1800)
        logger.info(f"Cache warming complete: {warming_stats}")
    except Exception as e:
        logger.warning(f"Cache warming failed: {e}")
    
    return engine


# =============================================================================
# APPLICATION SETUP
# =============================================================================

app = FastAPI(
    title="Outfit Recommender API",
    description="AI-powered outfit recommendation system with sub-second response times",
    version="1.0.0",
    lifespan=lifespan
)


# =============================================================================
# MIDDLEWARE
# =============================================================================

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",  # Vite default
        "http://localhost:3000",  # Common React dev port
        "http://127.0.0.1:5173",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def logging_and_timing_middleware(request: Request, call_next):
    """
    Middleware for request logging, timing, and performance tracking.
    
    - Generates unique request ID
    - Logs each request with method, path, and response time
    - Records metrics to PerformanceTracker
    - Adds X-Processing-Time and X-Request-ID headers
    """
    from app.utils.monitoring import get_tracker, generate_request_id
    
    start_time = time.perf_counter()
    request_id = generate_request_id()
    
    # Add request ID to state for downstream access
    request.state.request_id = request_id
    
    # Log request start
    logger.info(f"[{request_id}] → {request.method} {request.url.path}")
    
    # Process request
    response = await call_next(request)
    
    # Calculate processing time
    process_time = (time.perf_counter() - start_time) * 1000
    
    # Add headers
    response.headers["X-Processing-Time"] = f"{process_time:.2f}ms"
    response.headers["X-Request-ID"] = request_id
    
    # Log response
    logger.info(f"[{request_id}] ← {response.status_code} ({process_time:.2f}ms)")
    
    # Record to performance tracker
    tracker = get_tracker()
    tracker.record_request(
        request_id=request_id,
        endpoint=request.url.path,
        method=request.method,
        response_time_ms=process_time,
        status_code=response.status_code,
        cache_hit=getattr(request.state, 'cache_hit', False)
    )
    
    return response


# =============================================================================
# ERROR HANDLERS
# =============================================================================

@app.exception_handler(400)
async def bad_request_handler(request: Request, exc: HTTPException):
    """Handle 400 Bad Request errors."""
    return JSONResponse(
        status_code=400,
        content={
            "error": "Bad Request",
            "detail": str(exc.detail) if hasattr(exc, 'detail') else "Invalid request",
            "path": request.url.path
        }
    )


@app.exception_handler(404)
async def not_found_handler(request: Request, exc: HTTPException):
    """Handle 404 Not Found errors."""
    return JSONResponse(
        status_code=404,
        content={
            "error": "Not Found",
            "detail": str(exc.detail) if hasattr(exc, 'detail') else "Resource not found",
            "path": request.url.path
        }
    )


@app.exception_handler(500)
async def internal_error_handler(request: Request, exc: Exception):
    """Handle 500 Internal Server errors."""
    logger.error(f"Internal error on {request.url.path}: {exc}")
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal Server Error",
            "detail": "An unexpected error occurred",
            "path": request.url.path
        }
    )


# =============================================================================
# ROUTES
# =============================================================================

@app.get("/")
def read_root():
    """Root endpoint - API welcome message."""
    return {
        "message": "Welcome to Outfit Recommender API",
        "version": "1.0.0",
        "docs": "/docs"
    }


# Include routers
app.include_router(api_router, prefix="/api/v1")
app.include_router(recommendations_router, prefix="/api/v1")
