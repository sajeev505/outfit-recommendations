"""
Shared Test Configuration and Fixtures

Provides common fixtures and utilities for all test modules.
"""

import pytest
import json
from pathlib import Path
from typing import Generator
from unittest.mock import MagicMock, patch

# Import application modules
from app.models.product import Product, ProductAttributes, ProductColor
from app.models.outfit import Outfit, OutfitComponents, ScoreBreakdown, OutfitScores
from app.models.enums import (
    ProductCategory, ColorFamily, StyleType, Season, Occasion, PriceRange
)
from app.services.color_service import ColorService, HSL, RGB
from app.services.style_service import StyleService
from app.services.recommendation_service import RecommendationEngine, FilterConfig


# =============================================================================
# PATH FIXTURES
# =============================================================================

@pytest.fixture
def data_dir() -> Path:
    """Path to the data directory."""
    return Path(__file__).parent.parent.parent / "data"


@pytest.fixture
def products_json_path(data_dir: Path) -> Path:
    """Path to products_clean.json."""
    return data_dir / "products_clean.json"


# =============================================================================
# SAMPLE COLOR DATA
# =============================================================================

@pytest.fixture
def sample_colors() -> dict:
    """Sample color test data."""
    return {
        "neutrals": ["black", "white", "gray", "beige", "cream"],
        "warm": ["red", "orange", "yellow", "coral", "gold"],
        "cool": ["blue", "green", "purple", "navy", "teal"],
        "unknown": ["nonexistent_color", "xyz123"],
    }


@pytest.fixture
def sample_hex_codes() -> dict:
    """Sample hex codes for testing."""
    return {
        "red": "#FF0000",
        "green": "#00FF00",
        "blue": "#0000FF",
        "black": "#000000",
        "white": "#FFFFFF",
        "invalid": ["#GGGGGG", "not-a-hex", "#12345"],
        "shorthand": "#F00",
    }


# =============================================================================
# PRODUCT FIXTURES
# =============================================================================

@pytest.fixture
def sample_product_data() -> dict:
    """Raw sample product data matching the actual product schema."""
    return {
        "sku_id": "TEST-TOP-001",
        "title": "Cool Streetwear Hoodie",
        "brand": "TestBrand",
        "sub_category": "hoodie",
        "price": 2500.0,
        "description": "A trendy streetwear hoodie for casual wear",
        "images": ["https://example.com/image.jpg"],
        "url": "https://example.com/product",
        "tags": ["streetwear", "casual", "winter"],
        "attributes": {
            "colors": {
                "primary": "navy",
                "hex_code": "#000080",
                "family": "cool"
            },
            "styles": ["streetwear", "casual"],
            "seasons": ["winter", "fall"],
            "occasions": ["casual"],
            "price_range": "mid"
        }
    }


@pytest.fixture
def sample_product(sample_product_data: dict) -> Product:
    """Create a sample Product instance."""
    return Product(**sample_product_data)


@pytest.fixture
def sample_top_product() -> Product:
    """Sample TOP category product."""
    return Product(
        sku_id="TEST-TOP-001",
        title="Navy Casual Hoodie",
        brand="TestBrand",
        sub_category="hoodie",
        price=2500.0,
        description="A casual navy hoodie",
        images=["https://example.com/top.jpg"],
        url="https://example.com/top",
        tags=["casual", "winter"],
        attributes=ProductAttributes(
            colors=ProductColor(primary="navy", hex_code="#000080", family=ColorFamily.COOL),
            styles=[StyleType.CASUAL, StyleType.STREETWEAR],
            seasons=[Season.WINTER],
            occasions=[Occasion.CASUAL],
            price_range=PriceRange.MID
        )
    )


@pytest.fixture
def sample_bottom_product() -> Product:
    """Sample BOTTOM category product."""
    return Product(
        sku_id="TEST-BTM-001",
        title="Dark Blue Jeans",
        brand="TestBrand",
        sub_category="jeans",
        price=3000.0,
        description="Classic dark blue jeans",
        images=["https://example.com/jeans.jpg"],
        url="https://example.com/jeans",
        tags=["casual", "denim"],
        attributes=ProductAttributes(
            colors=ProductColor(primary="blue", hex_code="#0000FF", family=ColorFamily.COOL),
            styles=[StyleType.CASUAL],
            seasons=[Season.ALL_SEASON],
            occasions=[Occasion.CASUAL],
            price_range=PriceRange.MID
        )
    )


@pytest.fixture
def sample_footwear_product() -> Product:
    """Sample FOOTWEAR category product."""
    return Product(
        sku_id="TEST-SHOE-001",
        title="White Sneakers",
        brand="TestBrand",
        sub_category="sneakers",
        price=4500.0,
        description="Classic white sneakers",
        images=["https://example.com/sneakers.jpg"],
        url="https://example.com/sneakers",
        tags=["casual", "streetwear"],
        attributes=ProductAttributes(
            colors=ProductColor(primary="white", hex_code="#FFFFFF", family=ColorFamily.NEUTRAL),
            styles=[StyleType.CASUAL, StyleType.STREETWEAR],
            seasons=[Season.ALL_SEASON],
            occasions=[Occasion.CASUAL],
            price_range=PriceRange.MID
        )
    )


@pytest.fixture
def sample_accessory_product() -> Product:
    """Sample ACCESSORY category product."""
    return Product(
        sku_id="TEST-ACC-001",
        title="Black Watch",
        brand="TestBrand",
        sub_category="watch",
        price=5000.0,
        description="Sleek black watch",
        images=["https://example.com/watch.jpg"],
        url="https://example.com/watch",
        tags=["formal", "minimalist"],
        attributes=ProductAttributes(
            colors=ProductColor(primary="black", hex_code="#000000", family=ColorFamily.NEUTRAL),
            styles=[StyleType.MINIMALIST],
            seasons=[Season.ALL_SEASON],
            occasions=[Occasion.CASUAL, Occasion.FORMAL],
            price_range=PriceRange.MID
        )
    )


@pytest.fixture
def sample_products(
    sample_top_product: Product,
    sample_bottom_product: Product,
    sample_footwear_product: Product,
    sample_accessory_product: Product
) -> list[Product]:
    """List of sample products covering all categories."""
    return [
        sample_top_product,
        sample_bottom_product,
        sample_footwear_product,
        sample_accessory_product,
    ]


@pytest.fixture
def diverse_product_catalog() -> list[Product]:
    """A diverse catalog with multiple products per category."""
    products = []
    
    # Multiple TOPs
    for i, (color, style) in enumerate([
        ("red", StyleType.CASUAL),
        ("navy", StyleType.STREETWEAR),
        ("white", StyleType.FORMAL),
        ("black", StyleType.MINIMALIST),
    ]):
        products.append(Product(
            sku_id=f"TOP-{i+1:03d}",
            title=f"{color.capitalize()} {style.value.capitalize()} Top",
            brand="TestBrand",
            sub_category="shirt",
            price=1500.0 + i * 500,
            description=f"A {style.value} top in {color}",
            images=[f"https://example.com/top-{i}.jpg"],
            url=f"https://example.com/top-{i}",
            tags=[style.value],
            attributes=ProductAttributes(
                colors=ProductColor.from_color_name(color),
                styles=[style],
                seasons=[Season.ALL_SEASON],
                occasions=[Occasion.CASUAL],
                price_range=PriceRange.MID
            )
        ))
    
    # Multiple BOTTOMs
    for i, (color, style) in enumerate([
        ("blue", StyleType.CASUAL),
        ("black", StyleType.FORMAL),
        ("khaki", StyleType.CASUAL),
    ]):
        products.append(Product(
            sku_id=f"BTM-{i+1:03d}",
            title=f"{color.capitalize()} {style.value.capitalize()} Bottom",
            brand="TestBrand",
            sub_category="jeans",
            price=2000.0 + i * 500,
            description=f"A {style.value} bottom in {color}",
            images=[f"https://example.com/btm-{i}.jpg"],
            url=f"https://example.com/btm-{i}",
            tags=[style.value],
            attributes=ProductAttributes(
                colors=ProductColor.from_color_name(color),
                styles=[style],
                seasons=[Season.ALL_SEASON],
                occasions=[Occasion.CASUAL],
                price_range=PriceRange.MID
            )
        ))
    
    # Multiple FOOTWEARs
    for i, (color, style) in enumerate([
        ("white", StyleType.CASUAL),
        ("black", StyleType.FORMAL),
        ("brown", StyleType.CASUAL),
    ]):
        products.append(Product(
            sku_id=f"SHOE-{i+1:03d}",
            title=f"{color.capitalize()} {style.value.capitalize()} Shoes",
            brand="TestBrand",
            sub_category="sneakers",
            price=3000.0 + i * 1000,
            description=f"{style.value.capitalize()} shoes in {color}",
            images=[f"https://example.com/shoe-{i}.jpg"],
            url=f"https://example.com/shoe-{i}",
            tags=[style.value],
            attributes=ProductAttributes(
                colors=ProductColor.from_color_name(color),
                styles=[style],
                seasons=[Season.ALL_SEASON],
                occasions=[Occasion.CASUAL],
                price_range=PriceRange.MID
            )
        ))
    
    # Multiple ACCESSORYs
    for i, (color, style) in enumerate([
        ("black", StyleType.MINIMALIST),
        ("gold", StyleType.LUXURY),
        ("silver", StyleType.CASUAL),
    ]):
        products.append(Product(
            sku_id=f"ACC-{i+1:03d}",
            title=f"{color.capitalize()} {style.value.capitalize()} Accessory",
            brand="TestBrand",
            sub_category="watch",
            price=4000.0 + i * 2000,
            description=f"A {style.value} accessory in {color}",
            images=[f"https://example.com/acc-{i}.jpg"],
            url=f"https://example.com/acc-{i}",
            tags=[style.value],
            attributes=ProductAttributes(
                colors=ProductColor.from_color_name(color),
                styles=[style],
                seasons=[Season.ALL_SEASON],
                occasions=[Occasion.CASUAL, Occasion.FORMAL],
                price_range=PriceRange.PREMIUM
            )
        ))
    
    return products


# =============================================================================
# SERVICE FIXTURES
# =============================================================================

@pytest.fixture
def color_service() -> ColorService:
    """Create a ColorService instance."""
    return ColorService()


@pytest.fixture
def style_service() -> StyleService:
    """Create a StyleService instance."""
    return StyleService()


@pytest.fixture
def sample_color_matrix(diverse_product_catalog: list[Product], color_service: ColorService) -> dict:
    """Pre-built color compatibility matrix for testing."""
    return color_service.build_color_compatibility_matrix(diverse_product_catalog)


@pytest.fixture
def recommendation_engine(
    diverse_product_catalog: list[Product],
    sample_color_matrix: dict,
    style_service: StyleService
) -> RecommendationEngine:
    """Create a RecommendationEngine with test data."""
    return RecommendationEngine(
        products=diverse_product_catalog,
        color_matrix=sample_color_matrix,
        style_service=style_service
    )


# =============================================================================
# OUTFIT FIXTURES
# =============================================================================

@pytest.fixture
def sample_outfit_components(
    sample_bottom_product: Product,
    sample_footwear_product: Product,
    sample_accessory_product: Product
) -> OutfitComponents:
    """Sample outfit components."""
    return OutfitComponents(
        bottom=sample_bottom_product,
        footwear=sample_footwear_product,
        accessories=[sample_accessory_product]
    )


@pytest.fixture
def sample_score_breakdown() -> ScoreBreakdown:
    """Sample score breakdown for testing."""
    return ScoreBreakdown(
        color_harmony=0.85,
        style_consistency=0.80,
        occasion_fit=0.75,
        season_match=0.90,
        budget_alignment=0.70
    )


@pytest.fixture
def sample_outfit(
    sample_top_product: Product,
    sample_outfit_components: OutfitComponents,
    sample_score_breakdown: ScoreBreakdown
) -> Outfit:
    """Create a sample complete outfit."""
    return Outfit(
        base_product=sample_top_product,
        components=sample_outfit_components,
        scores=OutfitScores.from_breakdown(sample_score_breakdown),
        reasoning="Test outfit reasoning"
    )


# =============================================================================
# MOCK FIXTURES
# =============================================================================

@pytest.fixture
def mock_recommendation_engine() -> MagicMock:
    """Mock RecommendationEngine for API testing."""
    mock = MagicMock(spec=RecommendationEngine)
    mock.get_product.return_value = None
    mock.products_by_sku = {}
    mock.products_by_category = {}
    return mock


# =============================================================================
# UTILITY FUNCTIONS
# =============================================================================

def load_real_products(json_path: Path) -> list[Product]:
    """Load real products from JSON file."""
    if not json_path.exists():
        return []
    
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    products = []
    for item in data:
        try:
            products.append(Product(**item))
        except Exception:
            continue  # Skip invalid products
    
    return products


@pytest.fixture
def real_products(products_json_path: Path) -> list[Product]:
    """Load real products from the data file."""
    return load_real_products(products_json_path)
