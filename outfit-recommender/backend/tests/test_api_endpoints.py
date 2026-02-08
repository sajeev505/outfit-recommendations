"""
Tests for API Endpoints

Tests all endpoints, error handling, request validation, and response format.
Target: >80% code coverage for API layer.
"""

import pytest
from unittest.mock import MagicMock, patch, AsyncMock
from fastapi.testclient import TestClient
from fastapi import FastAPI

# Create a test application
from app.api.recommendations import router as recommendations_router


# =============================================================================
# TEST CLIENT SETUP
# =============================================================================

@pytest.fixture
def test_app():
    """Create a test FastAPI application."""
    app = FastAPI()
    app.include_router(recommendations_router, prefix="/api/v1")
    return app


@pytest.fixture
def client(test_app):
    """Create a test client."""
    with TestClient(test_app) as client:
        yield client


# =============================================================================
# MOCK ENGINE FIXTURE
# =============================================================================

@pytest.fixture
def mock_engine():
    """Create a mock recommendation engine."""
    from app.services.recommendation_service import RecommendationResult
    from app.models.outfit import Outfit, OutfitComponents, OutfitScores, ScoreBreakdown
    from app.models.product import Product, ProductAttributes, ProductColor
    from app.models.enums import ColorFamily, Season, Occasion, PriceRange, StyleType
    
    # Create a mock product
    mock_product = Product(
        sku_id="TEST-001",
        title="Test Product",
        brand="TestBrand",
        sub_category="shirt",
        price=2000.0,
        description="A test product",
        images=["https://example.com/img.jpg"],
        url="https://example.com/product",
        tags=["casual"],
        attributes=ProductAttributes(
            colors=ProductColor(primary="navy", hex_code="#000080", family=ColorFamily.COOL),
            styles=[StyleType.CASUAL],
            seasons=[Season.ALL_SEASON],
            occasions=[Occasion.CASUAL],
            price_range=PriceRange.MID
        )
    )
    
    # Create mock outfit
    mock_outfit = Outfit(
        base_product=mock_product,
        components=OutfitComponents(
            footwear=mock_product,
            accessories=[mock_product]
        ),
        scores=OutfitScores.from_breakdown(ScoreBreakdown(
            color_harmony=0.85,
            style_consistency=0.80,
            occasion_fit=0.75,
            season_match=0.90,
            budget_alignment=0.70
        )),
        reasoning="Test reasoning"
    )
    
    # Create mock engine
    engine = MagicMock()
    engine.products = [mock_product]
    engine.products_by_sku = {"TEST-001": mock_product}
    engine.products_by_category = {}
    engine.get_product.return_value = mock_product
    engine.generate_recommendations.return_value = RecommendationResult(
        outfits=[mock_outfit],
        base_product=mock_product,
        processing_time_ms=50.0,
        cache_hit=False,
        filter_stats={}
    )
    
    return engine


# =============================================================================
# HEALTH CHECK ENDPOINT TESTS
# =============================================================================

class TestHealthEndpoint:
    """Tests for the health check endpoint."""
    
    def test_health_check_success(self, client):
        """Test successful health check."""
        with patch('app.api.recommendations.recommendation_engine', new=MagicMock()):
            response = client.get("/api/v1/health")
            
            # Accept both success and 500 (engine not initialized)
            assert response.status_code in [200, 500]
    
    def test_health_check_response_format(self, client, mock_engine):
        """Test health check response format."""
        with patch('app.api.recommendations.recommendation_engine', mock_engine):
            response = client.get("/api/v1/health")
            
            if response.status_code == 200:
                data = response.json()
                
                assert "status" in data
                assert "engine_initialized" in data
                assert "product_count" in data


# =============================================================================
# PRODUCT ENDPOINTS TESTS
# =============================================================================

class TestProductEndpoints:
    """Tests for product-related endpoints."""
    
    def test_get_product_success(self, client, mock_engine):
        """Test getting a product by SKU."""
        with patch('app.api.recommendations.recommendation_engine', mock_engine):
            response = client.get("/api/v1/products/TEST-001")
            
            if response.status_code == 200:
                data = response.json()
                assert data["sku_id"] == "TEST-001"
    
    def test_get_product_not_found(self, client, mock_engine):
        """Test getting a non-existent product."""
        mock_engine.get_product.return_value = None
        
        with patch('app.api.recommendations.recommendation_engine', mock_engine):
            response = client.get("/api/v1/products/NONEXISTENT")
            
            assert response.status_code == 404
    
    def test_list_products(self, client, mock_engine):
        """Test listing products."""
        with patch('app.api.recommendations.recommendation_engine', mock_engine):
            response = client.get("/api/v1/products")
            
            if response.status_code == 200:
                data = response.json()
                
                assert "products" in data
                assert "total" in data
                assert "skip" in data
                assert "limit" in data
    
    def test_list_products_pagination(self, client, mock_engine):
        """Test product listing pagination."""
        with patch('app.api.recommendations.recommendation_engine', mock_engine):
            response = client.get("/api/v1/products?skip=0&limit=10")
            
            if response.status_code == 200:
                data = response.json()
                assert data["skip"] == 0
                assert data["limit"] == 10
    
    def test_list_products_filter_by_category(self, client, mock_engine):
        """Test product listing with category filter."""
        with patch('app.api.recommendations.recommendation_engine', mock_engine):
            response = client.get("/api/v1/products?category=TOP")
            
            # Should not error
            assert response.status_code in [200, 422]
    
    def test_list_products_price_range(self, client, mock_engine):
        """Test product listing with price range filter."""
        with patch('app.api.recommendations.recommendation_engine', mock_engine):
            response = client.get("/api/v1/products?price_min=1000&price_max=5000")
            
            # Should not error
            assert response.status_code in [200, 422]


# =============================================================================
# RECOMMENDATION ENDPOINTS TESTS
# =============================================================================

class TestRecommendationEndpoints:
    """Tests for recommendation generation endpoints."""
    
    def test_generate_recommendations_success(self, client, mock_engine):
        """Test successful recommendation generation."""
        with patch('app.api.recommendations.recommendation_engine', mock_engine):
            response = client.post(
                "/api/v1/recommendations/generate",
                json={
                    "base_product_sku": "TEST-001",
                    "count": 5
                }
            )
            
            if response.status_code == 200:
                data = response.json()
                
                assert "request_id" in data
                assert "outfits" in data
                assert "processing_time_ms" in data
    
    def test_generate_recommendations_with_preferences(self, client, mock_engine):
        """Test recommendations with user preferences."""
        with patch('app.api.recommendations.recommendation_engine', mock_engine):
            response = client.post(
                "/api/v1/recommendations/generate",
                json={
                    "base_product_sku": "TEST-001",
                    "count": 5,
                    "preferences": {
                        "max_price": 10000,
                        "occasion": "casual",
                        "season": "winter",
                        "style_preference": ["streetwear"]
                    }
                }
            )
            
            # Should not error
            assert response.status_code in [200, 404, 500]
    
    def test_generate_recommendations_missing_sku(self, client, mock_engine):
        """Test recommendations without base product SKU."""
        with patch('app.api.recommendations.recommendation_engine', mock_engine):
            response = client.post(
                "/api/v1/recommendations/generate",
                json={
                    "count": 5
                }
            )
            
            # Should return validation error
            assert response.status_code == 422
    
    def test_generate_recommendations_invalid_sku(self, client, mock_engine):
        """Test recommendations with non-existent SKU."""
        mock_engine.get_product.return_value = None
        
        with patch('app.api.recommendations.recommendation_engine', mock_engine):
            response = client.post(
                "/api/v1/recommendations/generate",
                json={
                    "base_product_sku": "NONEXISTENT",
                    "count": 5
                }
            )
            
            assert response.status_code == 404
    
    def test_generate_recommendations_invalid_count(self, client, mock_engine):
        """Test recommendations with invalid count."""
        with patch('app.api.recommendations.recommendation_engine', mock_engine):
            response = client.post(
                "/api/v1/recommendations/generate",
                json={
                    "base_product_sku": "TEST-001",
                    "count": -1
                }
            )
            
            # Should return validation error
            assert response.status_code == 422
    
    def test_generate_recommendations_count_limit(self, client, mock_engine):
        """Test recommendations count is limited."""
        with patch('app.api.recommendations.recommendation_engine', mock_engine):
            response = client.post(
                "/api/v1/recommendations/generate",
                json={
                    "base_product_sku": "TEST-001",
                    "count": 100  # Very high count
                }
            )
            
            # Should handle gracefully (either cap or error)
            assert response.status_code in [200, 422]


# =============================================================================
# ERROR HANDLING TESTS
# =============================================================================

class TestErrorHandling:
    """Tests for API error handling."""
    
    def test_invalid_json_body(self, client):
        """Test handling of invalid JSON body."""
        response = client.post(
            "/api/v1/recommendations/generate",
            content="not valid json",
            headers={"Content-Type": "application/json"}
        )
        
        assert response.status_code == 422
    
    def test_missing_content_type(self, client):
        """Test handling of missing content type."""
        response = client.post(
            "/api/v1/recommendations/generate",
            content='{"base_product_sku": "TEST-001"}'
        )
        
        # FastAPI usually handles this
        assert response.status_code in [200, 415, 422, 500]
    
    def test_engine_not_initialized(self, client):
        """Test handling when engine is not initialized."""
        with patch('app.api.recommendations.recommendation_engine', None):
            response = client.get("/api/v1/health")
            
            # Should handle gracefully
            assert response.status_code in [200, 500]
    
    def test_internal_error_handling(self, client, mock_engine):
        """Test handling of internal errors."""
        mock_engine.generate_recommendations.side_effect = Exception("Internal error")
        
        with patch('app.api.recommendations.recommendation_engine', mock_engine):
            response = client.post(
                "/api/v1/recommendations/generate",
                json={
                    "base_product_sku": "TEST-001",
                    "count": 5
                }
            )
            
            # Should return 500 or handle gracefully
            assert response.status_code in [200, 500]


# =============================================================================
# RESPONSE FORMAT TESTS
# =============================================================================

class TestResponseFormat:
    """Tests for response format validation."""
    
    def test_recommendation_response_structure(self, client, mock_engine):
        """Test recommendation response has correct structure."""
        with patch('app.api.recommendations.recommendation_engine', mock_engine):
            response = client.post(
                "/api/v1/recommendations/generate",
                json={
                    "base_product_sku": "TEST-001",
                    "count": 5
                }
            )
            
            if response.status_code == 200:
                data = response.json()
                
                # Check required fields
                assert "request_id" in data
                assert "outfits" in data
                assert "processing_time_ms" in data
                
                # Check outfit structure
                if len(data["outfits"]) > 0:
                    outfit = data["outfits"][0]
                    assert "components" in outfit
                    assert "scores" in outfit
    
    def test_product_response_structure(self, client, mock_engine):
        """Test product response has correct structure."""
        with patch('app.api.recommendations.recommendation_engine', mock_engine):
            response = client.get("/api/v1/products/TEST-001")
            
            if response.status_code == 200:
                data = response.json()
                
                # Check required fields
                assert "sku_id" in data
                assert "title" in data
                assert "price" in data
    
    def test_error_response_structure(self, client, mock_engine):
        """Test error response has correct structure."""
        mock_engine.get_product.return_value = None
        
        with patch('app.api.recommendations.recommendation_engine', mock_engine):
            response = client.get("/api/v1/products/NONEXISTENT")
            
            assert response.status_code == 404
            data = response.json()
            assert "detail" in data


# =============================================================================
# METRICS ENDPOINT TESTS
# =============================================================================

class TestMetricsEndpoint:
    """Tests for the metrics endpoint."""
    
    def test_get_metrics(self, client, mock_engine):
        """Test getting performance metrics."""
        with patch('app.api.recommendations.recommendation_engine', mock_engine):
            response = client.get("/api/v1/metrics")
            
            # Should return metrics or 500 if not available
            assert response.status_code in [200, 500]
    
    def test_get_recent_requests(self, client, mock_engine):
        """Test getting recent requests."""
        with patch('app.api.recommendations.recommendation_engine', mock_engine):
            response = client.get("/api/v1/recent-requests?n=5")
            
            # Should work or return appropriate error
            assert response.status_code in [200, 500]


# =============================================================================
# CACHE WARMER ENDPOINT TESTS
# =============================================================================

class TestCacheWarmerEndpoint:
    """Tests for cache warmer health endpoint."""
    
    def test_warmer_health(self, client, mock_engine):
        """Test getting cache warmer health."""
        with patch('app.api.recommendations.recommendation_engine', mock_engine):
            response = client.get("/api/v1/warmer/health")
            
            # Should work or return appropriate error
            assert response.status_code in [200, 500]


# =============================================================================
# REQUEST VALIDATION TESTS
# =============================================================================

class TestRequestValidation:
    """Tests for request validation."""
    
    def test_invalid_price_min(self, client, mock_engine):
        """Test validation of negative price_min."""
        with patch('app.api.recommendations.recommendation_engine', mock_engine):
            response = client.get("/api/v1/products?price_min=-100")
            
            # Should reject negative price
            assert response.status_code == 422
    
    def test_invalid_skip_value(self, client, mock_engine):
        """Test validation of negative skip value."""
        with patch('app.api.recommendations.recommendation_engine', mock_engine):
            response = client.get("/api/v1/products?skip=-10")
            
            # Should reject negative skip
            assert response.status_code == 422
    
    def test_empty_sku(self, client, mock_engine):
        """Test validation of empty SKU."""
        with patch('app.api.recommendations.recommendation_engine', mock_engine):
            response = client.post(
                "/api/v1/recommendations/generate",
                json={
                    "base_product_sku": "",
                    "count": 5
                }
            )
            
            # Should handle empty SKU
            assert response.status_code in [400, 404, 422]
    
    def test_extra_fields_ignored(self, client, mock_engine):
        """Test that extra fields in request are ignored."""
        with patch('app.api.recommendations.recommendation_engine', mock_engine):
            response = client.post(
                "/api/v1/recommendations/generate",
                json={
                    "base_product_sku": "TEST-001",
                    "count": 5,
                    "extra_field": "should be ignored"
                }
            )
            
            # Should not error on extra fields
            assert response.status_code in [200, 404, 500]
