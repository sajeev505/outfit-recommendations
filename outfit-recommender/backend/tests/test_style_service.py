"""
Tests for StyleService

Tests style compatibility scoring, multi-style products, and outfit consistency calculation.
Target: >80% code coverage for style_service.py
"""

import pytest
from app.models.enums import StyleType
from app.models.product import Product, ProductAttributes, ProductColor
from app.models.outfit import Outfit, OutfitComponents, ScoreBreakdown, OutfitScores
from app.models.enums import ColorFamily, Season, Occasion, PriceRange
from app.services.style_service import (
    StyleService,
    StyleWeight,
    get_style_compatibility,
    get_style_weight,
    extract_styles_from_text,
    extract_styles_from_product,
    calculate_style_consistency,
    calculate_style_consistency_simple,
)


# =============================================================================
# STYLE COMPATIBILITY TESTS
# =============================================================================

class TestGetStyleCompatibility:
    """Tests for the get_style_compatibility function."""
    
    def test_identical_styles_high_compatibility(self):
        """Test that identical styles have high compatibility."""
        score = get_style_compatibility("casual", "casual")
        assert score >= 0.9
        
        score = get_style_compatibility(StyleType.CASUAL, StyleType.CASUAL)
        assert score >= 0.9
    
    def test_complementary_styles(self):
        """Test compatible style pairings."""
        # Streetwear and casual are compatible
        score = get_style_compatibility("streetwear", "casual")
        assert score >= 0.7
        
        # Athletic and streetwear are compatible
        score = get_style_compatibility("athletic", "casual")
        assert score >= 0.7
    
    def test_clashing_styles_low_compatibility(self):
        """Test that clashing styles have low compatibility."""
        # Formal and grunge should clash
        score = get_style_compatibility("formal", "grunge")
        assert score <= 0.5
        
        # Luxury and grunge should clash
        score = get_style_compatibility("luxury", "grunge")
        assert score <= 0.5
    
    def test_minimalist_is_versatile(self):
        """Test that minimalist style is versatile."""
        styles = ["casual", "formal", "streetwear", "luxury"]
        for style in styles:
            score = get_style_compatibility("minimalist", style)
            assert score >= 0.6, f"Minimalist should be compatible with {style}"
    
    def test_mixed_input_types(self):
        """Test that both string and enum inputs work."""
        score_str = get_style_compatibility("casual", "streetwear")
        score_enum = get_style_compatibility(StyleType.CASUAL, StyleType.STREETWEAR)
        score_mixed = get_style_compatibility("casual", StyleType.STREETWEAR)
        
        assert score_str == score_enum == score_mixed
    
    def test_unknown_style_handling(self):
        """Test handling of unknown style names."""
        # Should not crash, should return a reasonable default
        score = get_style_compatibility("nonexistent_style", "casual")
        assert 0.0 <= score <= 1.0


class TestGetStyleWeight:
    """Tests for the get_style_weight function."""
    
    def test_dominant_styles_have_high_weight(self):
        """Test that dominant styles have higher weights."""
        # Formal and luxury are typically dominant
        formal_weight = get_style_weight("formal")
        luxury_weight = get_style_weight("luxury")
        
        assert formal_weight >= 0.7
        assert luxury_weight >= 0.7
    
    def test_flexible_styles_have_moderate_weight(self):
        """Test that flexible styles have moderate weights."""
        casual_weight = get_style_weight("casual")
        minimalist_weight = get_style_weight("minimalist")
        
        assert 0.3 <= casual_weight <= 0.7
        assert 0.3 <= minimalist_weight <= 0.7
    
    def test_weight_in_valid_range(self):
        """Test that all weights are in valid range."""
        for style in StyleType:
            weight = get_style_weight(style)
            assert 0.0 <= weight <= 1.0, f"Invalid weight for {style.value}"


# =============================================================================
# STYLE EXTRACTION TESTS
# =============================================================================

class TestExtractStylesFromText:
    """Tests for extracting styles from text."""
    
    def test_extract_single_style(self):
        """Test extracting a single style from text."""
        styles = extract_styles_from_text("This is a casual t-shirt")
        assert StyleType.CASUAL in styles
    
    def test_extract_multiple_styles(self):
        """Test extracting multiple styles from text."""
        text = "A trendy streetwear hoodie perfect for casual occasions"
        styles = extract_styles_from_text(text)
        
        assert StyleType.STREETWEAR in styles
        assert StyleType.CASUAL in styles
    
    def test_case_insensitive(self):
        """Test that extraction is case-insensitive."""
        styles = extract_styles_from_text("FORMAL business attire")
        assert StyleType.FORMAL in styles
    
    def test_no_styles_found(self):
        """Test behavior when no styles are found."""
        styles = extract_styles_from_text("A simple item")
        assert isinstance(styles, list)
    
    def test_empty_text(self):
        """Test handling of empty text."""
        styles = extract_styles_from_text("")
        assert styles == []


class TestExtractStylesFromProduct:
    """Tests for extracting styles from products."""
    
    def test_extract_from_product_attributes(self, sample_top_product):
        """Test extraction from product.attributes.styles."""
        styles = extract_styles_from_product(sample_top_product)
        
        # Should contain the styles defined in attributes
        assert StyleType.CASUAL in styles or StyleType.STREETWEAR in styles
    
    def test_extract_from_tags(self):
        """Test extraction from product tags."""
        product = Product(
            sku_id="TEST-001",
            title="Simple Shirt",
            brand="Test",
            sub_category="shirt",
            price=1000,
            description="A shirt",
            images=["https://example.com/img.jpg"],
            url="https://example.com",
            tags=["streetwear", "urban"],
            attributes=ProductAttributes(
                colors=ProductColor.from_color_name("blue"),
                styles=[],  # Empty styles
                seasons=[Season.ALL_SEASON],
                occasions=[],
                price_range=PriceRange.BUDGET
            )
        )
        
        styles = extract_styles_from_product(product)
        assert StyleType.STREETWEAR in styles
    
    def test_extract_from_description(self):
        """Test extraction from product description."""
        product = Product(
            sku_id="TEST-002",
            title="Simple Item",
            brand="Test",
            sub_category="shirt",
            price=1000,
            description="A luxurious premium formal shirt",
            images=["https://example.com/img.jpg"],
            url="https://example.com",
            tags=[],
            attributes=ProductAttributes(
                colors=ProductColor.from_color_name("white"),
                styles=[],
                seasons=[Season.ALL_SEASON],
                occasions=[],
                price_range=PriceRange.LUXURY
            )
        )
        
        styles = extract_styles_from_product(product)
        assert StyleType.FORMAL in styles or StyleType.LUXURY in styles


# =============================================================================
# STYLE CONSISTENCY TESTS
# =============================================================================

class TestCalculateStyleConsistencySimple:
    """Tests for calculate_style_consistency_simple function."""
    
    def test_identical_styles_perfect_consistency(self):
        """Test that identical styles give perfect consistency."""
        styles_list = [
            [StyleType.CASUAL],
            [StyleType.CASUAL],
            [StyleType.CASUAL],
        ]
        
        score = calculate_style_consistency_simple(styles_list)
        assert score >= 0.9
    
    def test_compatible_styles_high_consistency(self):
        """Test that compatible styles give high consistency."""
        styles_list = [
            [StyleType.CASUAL],
            [StyleType.STREETWEAR],
            [StyleType.CASUAL, StyleType.STREETWEAR],
        ]
        
        score = calculate_style_consistency_simple(styles_list)
        assert score >= 0.7
    
    def test_clashing_styles_low_consistency(self):
        """Test that clashing styles give low consistency."""
        styles_list = [
            [StyleType.FORMAL],
            [StyleType.GRUNGE],
            [StyleType.ATHLETIC],
        ]
        
        score = calculate_style_consistency_simple(styles_list)
        assert score <= 0.7
    
    def test_empty_styles_list(self):
        """Test handling of empty styles list."""
        score = calculate_style_consistency_simple([])
        assert 0.0 <= score <= 1.0
    
    def test_single_item(self):
        """Test handling of single item."""
        score = calculate_style_consistency_simple([[StyleType.CASUAL]])
        assert 0.0 <= score <= 1.0
    
    def test_multi_style_products(self):
        """Test products with multiple styles each."""
        styles_list = [
            [StyleType.CASUAL, StyleType.STREETWEAR],
            [StyleType.STREETWEAR, StyleType.ATHLETIC],
            [StyleType.CASUAL, StyleType.MINIMALIST],
        ]
        
        score = calculate_style_consistency_simple(styles_list)
        assert 0.0 <= score <= 1.0


class TestCalculateStyleConsistency:
    """Tests for calculate_style_consistency function with outfits."""
    
    def test_outfit_consistency(self, sample_outfit: Outfit):
        """Test style consistency calculation for an outfit."""
        score = calculate_style_consistency(sample_outfit)
        assert 0.0 <= score <= 1.0


# =============================================================================
# STYLE SERVICE CLASS TESTS
# =============================================================================

class TestStyleService:
    """Tests for the StyleService class."""
    
    def test_initialization(self):
        """Test that StyleService initializes correctly."""
        service = StyleService()
        assert service is not None
    
    def test_get_compatibility(self, style_service: StyleService):
        """Test get_compatibility method."""
        score = style_service.get_compatibility("casual", "streetwear")
        assert 0.0 <= score <= 1.0
    
    def test_get_weight(self, style_service: StyleService):
        """Test get_weight method."""
        weight = style_service.get_weight("formal")
        assert 0.0 <= weight <= 1.0
    
    def test_extract_styles(self, style_service: StyleService, sample_top_product):
        """Test extract_styles method."""
        styles = style_service.extract_styles(sample_top_product)
        assert isinstance(styles, list)
    
    def test_calculate_outfit_consistency(
        self, 
        style_service: StyleService, 
        sample_outfit: Outfit
    ):
        """Test calculate_outfit_consistency method."""
        score = style_service.calculate_outfit_consistency(sample_outfit)
        assert 0.0 <= score <= 1.0
    
    def test_get_compatible_styles(self, style_service: StyleService):
        """Test getting compatible styles for a given style."""
        compatible = style_service.get_compatible_styles("casual")
        
        assert isinstance(compatible, list)
        # Casual should have some compatible styles
        assert len(compatible) > 0
    
    def test_get_incompatible_styles(self, style_service: StyleService):
        """Test getting incompatible styles for a given style."""
        incompatible = style_service.get_incompatible_styles("formal")
        
        assert isinstance(incompatible, list)


# =============================================================================
# EDGE CASES
# =============================================================================

class TestStyleEdgeCases:
    """Tests for edge cases in style service."""
    
    def test_all_style_types_have_compatibility(self):
        """Verify all style types have compatibility mappings."""
        for style_a in StyleType:
            for style_b in StyleType:
                score = get_style_compatibility(style_a, style_b)
                assert 0.0 <= score <= 1.0, (
                    f"Invalid compatibility for {style_a.value}-{style_b.value}"
                )
    
    def test_compatibility_matrix_symmetry(self):
        """Test that style compatibility is symmetric."""
        for style_a in StyleType:
            for style_b in StyleType:
                score_ab = get_style_compatibility(style_a, style_b)
                score_ba = get_style_compatibility(style_b, style_a)
                
                assert score_ab == pytest.approx(score_ba, abs=0.01), (
                    f"Asymmetric compatibility: {style_a.value}-{style_b.value}"
                )
    
    def test_self_compatibility_is_maximum(self):
        """Test that each style is most compatible with itself."""
        for style in StyleType:
            self_score = get_style_compatibility(style, style)
            
            # Self-compatibility should be high
            assert self_score >= 0.9, f"{style.value} should have high self-compatibility"
    
    def test_style_weight_sum_is_reasonable(self):
        """Test that total style weights are reasonable."""
        total_weight = sum(get_style_weight(style) for style in StyleType)
        
        # Average weight should be around 0.5
        avg_weight = total_weight / len(StyleType)
        assert 0.3 <= avg_weight <= 0.8
