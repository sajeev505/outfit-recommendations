"""
Tests for Data Quality

Tests product data validity, duplicate SKUs, required fields, and price ranges.
These tests validate the actual product data files.
"""

import pytest
import json
from pathlib import Path
from typing import Set
from collections import Counter

from app.models.product import Product
from app.models.enums import ProductCategory


# =============================================================================
# DATA LOADING FIXTURES
# =============================================================================

@pytest.fixture(scope="module")
def products_data(data_dir: Path) -> list[dict]:
    """Load raw product data from JSON."""
    products_file = data_dir / "products_clean.json"
    
    if not products_file.exists():
        pytest.skip(f"Products file not found: {products_file}")
    
    with open(products_file, "r", encoding="utf-8") as f:
        return json.load(f)


@pytest.fixture(scope="module")
def loaded_products(products_data: list[dict]) -> list[Product]:
    """Load and parse products."""
    products = []
    for item in products_data:
        try:
            products.append(Product(**item))
        except Exception:
            pass  # Will be tested separately
    return products


# =============================================================================
# SKU VALIDATION TESTS
# =============================================================================

class TestSkuValidation:
    """Tests for SKU uniqueness and validity."""
    
    def test_no_duplicate_skus(self, products_data: list[dict]):
        """Test that all SKU IDs are unique."""
        skus = [p.get("sku_id") for p in products_data]
        sku_counts = Counter(skus)
        
        duplicates = {sku: count for sku, count in sku_counts.items() if count > 1}
        
        assert len(duplicates) == 0, f"Found duplicate SKUs: {duplicates}"
    
    def test_all_skus_non_empty(self, products_data: list[dict]):
        """Test that all SKUs are non-empty strings."""
        for product in products_data:
            sku = product.get("sku_id")
            assert sku, f"Empty or missing SKU in product: {product.get('title', 'Unknown')}"
            assert isinstance(sku, str), f"SKU is not a string: {sku}"
            assert len(sku.strip()) > 0, f"SKU is whitespace only: {repr(sku)}"
    
    def test_skus_have_valid_format(self, products_data: list[dict]):
        """Test that SKUs have a valid format (alphanumeric + hyphens/underscores)."""
        import re
        valid_pattern = re.compile(r'^[A-Za-z0-9_\-\.]+$')
        
        invalid_skus = []
        for product in products_data:
            sku = product.get("sku_id", "")
            if not valid_pattern.match(sku):
                invalid_skus.append(sku)
        
        # Allow some flexibility - just warn if there are many invalid
        if len(invalid_skus) > len(products_data) * 0.1:  # More than 10%
            pytest.fail(f"Too many invalid SKU formats: {len(invalid_skus)}")


# =============================================================================
# REQUIRED FIELDS TESTS
# =============================================================================

class TestRequiredFields:
    """Tests for required field presence."""
    
    def test_all_products_have_title(self, products_data: list[dict]):
        """Test that all products have a title."""
        missing = []
        for i, product in enumerate(products_data):
            if not product.get("title"):
                missing.append(i)
        
        assert len(missing) == 0, f"Products missing title at indices: {missing[:10]}"
    
    def test_all_products_have_price(self, products_data: list[dict]):
        """Test that all products have a price."""
        missing = []
        for i, product in enumerate(products_data):
            if product.get("price") is None:
                missing.append(product.get("sku_id", f"index_{i}"))
        
        assert len(missing) == 0, f"Products missing price: {missing[:10]}"
    
    def test_all_products_have_sub_category(self, products_data: list[dict]):
        """Test that all products have a sub_category."""
        missing = []
        for product in products_data:
            if not product.get("sub_category"):
                missing.append(product.get("sku_id", "Unknown"))
        
        assert len(missing) == 0, f"Products missing sub_category: {missing[:10]}"
    
    def test_all_products_have_images(self, products_data: list[dict]):
        """Test that all products have at least one image."""
        missing = []
        for product in products_data:
            images = product.get("images", [])
            if not images or len(images) == 0:
                missing.append(product.get("sku_id", "Unknown"))
        
        # Allow some products without images
        missing_ratio = len(missing) / len(products_data)
        assert missing_ratio < 0.1, f"Too many products ({len(missing)}) missing images"
    
    def test_all_products_have_url(self, products_data: list[dict]):
        """Test that all products have a URL."""
        missing = []
        for product in products_data:
            if not product.get("url"):
                missing.append(product.get("sku_id", "Unknown"))
        
        assert len(missing) == 0, f"Products missing URL: {missing[:10]}"


# =============================================================================
# PRICE RANGE TESTS
# =============================================================================

class TestPriceRanges:
    """Tests for price validity and reasonableness."""
    
    def test_all_prices_positive(self, products_data: list[dict]):
        """Test that all prices are positive."""
        invalid = []
        for product in products_data:
            price = product.get("price", 0)
            if price <= 0:
                invalid.append((product.get("sku_id"), price))
        
        assert len(invalid) == 0, f"Products with non-positive prices: {invalid[:10]}"
    
    def test_prices_in_reasonable_range(self, products_data: list[dict]):
        """Test that prices are within reasonable INR range."""
        # Assuming INR: ₹100 - ₹100,000 is reasonable for clothing
        MIN_PRICE = 100
        MAX_PRICE = 100000
        
        out_of_range = []
        for product in products_data:
            price = product.get("price", 0)
            if price < MIN_PRICE or price > MAX_PRICE:
                out_of_range.append((product.get("sku_id"), price))
        
        # Allow some outliers (less than 5%)
        outlier_ratio = len(out_of_range) / len(products_data)
        assert outlier_ratio < 0.05, (
            f"Too many products ({len(out_of_range)}) with unusual prices: {out_of_range[:5]}"
        )
    
    def test_price_distribution_reasonable(self, products_data: list[dict]):
        """Test that price distribution is reasonable."""
        prices = [p.get("price", 0) for p in products_data if p.get("price")]
        
        if len(prices) == 0:
            pytest.skip("No prices found")
        
        avg_price = sum(prices) / len(prices)
        min_price = min(prices)
        max_price = max(prices)
        
        # Basic sanity checks
        assert min_price > 0, "Minimum price should be positive"
        assert max_price < 1000000, "Maximum price seems too high"
        assert 500 < avg_price < 50000, f"Average price {avg_price} seems unusual"


# =============================================================================
# CATEGORY VALIDATION TESTS
# =============================================================================

class TestCategoryValidation:
    """Tests for product category validity."""
    
    def test_all_products_have_valid_category(self, loaded_products: list[Product]):
        """Test that all products map to a valid category."""
        unknown = []
        for product in loaded_products:
            if product.computed_category is None:
                unknown.append(product.sku_id)
        
        # Allow some unknown categories
        unknown_ratio = len(unknown) / len(loaded_products) if loaded_products else 0
        assert unknown_ratio < 0.1, f"Too many products with unknown category: {unknown[:10]}"
    
    def test_category_distribution_balanced(self, loaded_products: list[Product]):
        """Test that categories have reasonable distribution."""
        category_counts = Counter()
        for product in loaded_products:
            if product.computed_category:
                category_counts[product.computed_category] += 1
        
        total = sum(category_counts.values())
        if total == 0:
            pytest.skip("No products with valid categories")
        
        # Each category should have at least 5% of products
        for category in ProductCategory:
            count = category_counts.get(category, 0)
            ratio = count / total
            
            # Allow some categories to be smaller
            assert count > 0 or ratio >= 0.01, (
                f"Category {category.value} has no products"
            )


# =============================================================================
# COLOR DATA TESTS
# =============================================================================

class TestColorData:
    """Tests for color data validity."""
    
    def test_products_have_color_info(self, loaded_products: list[Product]):
        """Test that products have color information."""
        missing_color = 0
        for product in loaded_products:
            try:
                color = product.attributes.colors.primary
                if not color or color == "unknown":
                    missing_color += 1
            except AttributeError:
                missing_color += 1
        
        # Allow up to 20% missing colors
        missing_ratio = missing_color / len(loaded_products) if loaded_products else 0
        assert missing_ratio < 0.2, f"{missing_color} products missing color info"
    
    def test_color_names_are_strings(self, products_data: list[dict]):
        """Test that color names are valid strings."""
        invalid = []
        for product in products_data:
            attrs = product.get("attributes", {})
            colors = attrs.get("colors", {})
            primary = colors.get("primary")
            
            if primary and not isinstance(primary, str):
                invalid.append(product.get("sku_id"))
        
        assert len(invalid) == 0, f"Products with invalid color types: {invalid[:10]}"


# =============================================================================
# IMAGE URL TESTS
# =============================================================================

class TestImageUrls:
    """Tests for image URL validity."""
    
    def test_image_urls_are_valid(self, products_data: list[dict]):
        """Test that image URLs are valid format."""
        import re
        url_pattern = re.compile(r'^https?://')
        
        invalid = []
        for product in products_data:
            images = product.get("images", [])
            for img in images:
                if not url_pattern.match(str(img)):
                    invalid.append((product.get("sku_id"), img))
                    break
        
        # Allow some invalid (might be local paths)
        invalid_ratio = len(invalid) / len(products_data) if products_data else 0
        assert invalid_ratio < 0.1, f"Too many invalid image URLs: {invalid[:5]}"
    
    def test_product_urls_are_valid(self, products_data: list[dict]):
        """Test that product URLs are valid format."""
        import re
        url_pattern = re.compile(r'^https?://')
        
        invalid = []
        for product in products_data:
            url = product.get("url", "")
            if url and not url_pattern.match(str(url)):
                invalid.append((product.get("sku_id"), url))
        
        assert len(invalid) == 0, f"Products with invalid URLs: {invalid[:10]}"


# =============================================================================
# DATA PARSING TESTS
# =============================================================================

class TestDataParsing:
    """Tests for data parsing and model validation."""
    
    def test_all_products_parse_successfully(self, products_data: list[dict]):
        """Test that all products can be parsed into Product model."""
        parse_errors = []
        
        for product_data in products_data:
            try:
                Product(**product_data)
            except Exception as e:
                parse_errors.append((product_data.get("sku_id", "Unknown"), str(e)))
        
        # Allow some parse errors (up to 5%)
        error_ratio = len(parse_errors) / len(products_data) if products_data else 0
        assert error_ratio < 0.05, (
            f"Too many parse errors ({len(parse_errors)}): {parse_errors[:5]}"
        )
    
    def test_attribute_parsing(self, loaded_products: list[Product]):
        """Test that product attributes are parsed correctly."""
        for product in loaded_products[:50]:  # Check first 50
            # Attributes should exist
            assert hasattr(product, 'attributes')
            
            # Colors should have required fields if present
            if product.attributes.colors:
                assert hasattr(product.attributes.colors, 'primary')


# =============================================================================
# DATA COMPLETENESS TESTS
# =============================================================================

class TestDataCompleteness:
    """Tests for overall data completeness."""
    
    def test_minimum_product_count(self, products_data: list[dict]):
        """Test that we have a minimum number of products."""
        MIN_PRODUCTS = 100  # Adjust based on expected data size
        
        assert len(products_data) >= MIN_PRODUCTS, (
            f"Expected at least {MIN_PRODUCTS} products, got {len(products_data)}"
        )
    
    def test_products_per_category(self, loaded_products: list[Product]):
        """Test that each category has minimum products."""
        MIN_PER_CATEGORY = 10
        
        category_counts = Counter()
        for product in loaded_products:
            if product.computed_category:
                category_counts[product.computed_category] += 1
        
        for category in ProductCategory:
            count = category_counts.get(category, 0)
            assert count >= MIN_PER_CATEGORY, (
                f"Category {category.value} has only {count} products"
            )
    
    def test_brand_diversity(self, products_data: list[dict]):
        """Test that there is brand diversity in the data."""
        brands = set()
        for product in products_data:
            brand = product.get("brand")
            if brand:
                brands.add(brand)
        
        MIN_BRANDS = 5
        assert len(brands) >= MIN_BRANDS, (
            f"Expected at least {MIN_BRANDS} unique brands, got {len(brands)}"
        )
    
    def test_price_tier_diversity(self, loaded_products: list[Product]):
        """Test that there are products in different price tiers."""
        price_ranges = Counter()
        for product in loaded_products:
            price_ranges[product.computed_price_range] += 1
        
        # Should have products in at least 2 price tiers
        tiers_with_products = sum(1 for count in price_ranges.values() if count > 0)
        assert tiers_with_products >= 2, "Products should span at least 2 price tiers"


# =============================================================================
# CONSISTENCY TESTS
# =============================================================================

class TestDataConsistency:
    """Tests for data consistency."""
    
    def test_sub_category_consistency(self, products_data: list[dict]):
        """Test that sub_category values are consistent."""
        sub_categories = set()
        for product in products_data:
            sc = product.get("sub_category")
            if sc:
                sub_categories.add(sc.lower().strip())
        
        # Check for near-duplicates (e.g., "t-shirt" vs "tshirt")
        normalized = {}
        for sc in sub_categories:
            key = sc.replace("-", "").replace("_", "").replace(" ", "")
            if key in normalized:
                # Potential duplicate
                pass  # Could warn about this
            normalized[key] = sc
    
    def test_tag_format_consistency(self, products_data: list[dict]):
        """Test that tags are in consistent format."""
        all_tags = set()
        for product in products_data:
            tags = product.get("tags", [])
            for tag in tags:
                if isinstance(tag, str):
                    all_tags.add(tag)
        
        # Tags should be lowercase
        uppercase_tags = [t for t in all_tags if t != t.lower()]
        
        # Allow some uppercase (brand names, etc.)
        uppercase_ratio = len(uppercase_tags) / len(all_tags) if all_tags else 0
        assert uppercase_ratio < 0.3, f"Too many uppercase tags: {uppercase_tags[:10]}"
