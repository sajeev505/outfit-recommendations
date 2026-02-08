"""
Tests for ColorService

Tests color harmony calculations, edge cases, and compatibility matrix generation.
Target: >80% code coverage for color_service.py
"""

import pytest
from app.services.color_service import (
    ColorService,
    HSL,
    RGB,
    hex_to_rgb,
    rgb_to_hsl,
    hex_to_hsl,
    color_name_to_hex,
    is_neutral_color,
    is_neutral_hsl,
    compute_hue_difference,
    compute_color_harmony_from_hsl,
    compute_color_harmony,
    COLOR_NAME_TO_HEX,
    NEUTRAL_COLORS,
)


# =============================================================================
# HSL AND RGB DATA STRUCTURE TESTS
# =============================================================================

class TestHSLDataclass:
    """Tests for the HSL dataclass."""
    
    def test_hsl_creation(self):
        """Test basic HSL creation."""
        hsl = HSL(hue=180, saturation=0.5, lightness=0.5)
        assert hsl.hue == 180
        assert hsl.saturation == 0.5
        assert hsl.lightness == 0.5
    
    def test_hsl_hue_normalization(self):
        """Test that hue values are normalized to 0-360 range."""
        # Negative hue
        hsl = HSL(hue=-30, saturation=1.0, lightness=0.5)
        assert hsl.hue == 330  # -30 + 360 = 330
        
        # Hue > 360
        hsl = HSL(hue=420, saturation=1.0, lightness=0.5)
        assert hsl.hue == 60  # 420 % 360 = 60
        
        # Exact 360 should become 0
        hsl = HSL(hue=360, saturation=1.0, lightness=0.5)
        assert hsl.hue == 0


class TestRGBDataclass:
    """Tests for the RGB dataclass."""
    
    def test_rgb_creation(self):
        """Test basic RGB creation."""
        rgb = RGB(r=255, g=128, b=64)
        assert rgb.r == 255
        assert rgb.g == 128
        assert rgb.b == 64


# =============================================================================
# COLOR CONVERSION TESTS
# =============================================================================

class TestHexToRgb:
    """Tests for hex_to_rgb function."""
    
    def test_valid_hex_with_hash(self):
        """Test conversion of valid hex codes with # prefix."""
        rgb = hex_to_rgb("#FF0000")
        assert rgb.r == 255
        assert rgb.g == 0
        assert rgb.b == 0
    
    def test_valid_hex_without_hash(self):
        """Test conversion of valid hex codes without # prefix."""
        rgb = hex_to_rgb("00FF00")
        assert rgb.r == 0
        assert rgb.g == 255
        assert rgb.b == 0
    
    def test_shorthand_hex(self):
        """Test conversion of shorthand hex codes (e.g., #F00)."""
        rgb = hex_to_rgb("#F00")
        assert rgb.r == 255
        assert rgb.g == 0
        assert rgb.b == 0
    
    def test_lowercase_hex(self):
        """Test conversion of lowercase hex codes."""
        rgb = hex_to_rgb("#ff5733")
        assert rgb.r == 255
        assert rgb.g == 87
        assert rgb.b == 51
    
    def test_invalid_hex_length(self):
        """Test that invalid hex length raises ValueError."""
        with pytest.raises(ValueError, match="Invalid hex color"):
            hex_to_rgb("#12345")
    
    def test_invalid_hex_characters(self):
        """Test that invalid hex characters raise ValueError."""
        with pytest.raises(ValueError, match="Invalid hex color"):
            hex_to_rgb("#GGGGGG")
    
    def test_empty_string(self):
        """Test that empty string raises ValueError."""
        with pytest.raises(ValueError, match="Invalid hex color"):
            hex_to_rgb("")


class TestRgbToHsl:
    """Tests for rgb_to_hsl function."""
    
    def test_pure_red(self):
        """Test conversion of pure red."""
        hsl = rgb_to_hsl(RGB(r=255, g=0, b=0))
        assert hsl.hue == pytest.approx(0.0, abs=1)
        assert hsl.saturation == pytest.approx(1.0, abs=0.01)
        assert hsl.lightness == pytest.approx(0.5, abs=0.01)
    
    def test_pure_green(self):
        """Test conversion of pure green."""
        hsl = rgb_to_hsl(RGB(r=0, g=255, b=0))
        assert hsl.hue == pytest.approx(120.0, abs=1)
        assert hsl.saturation == pytest.approx(1.0, abs=0.01)
    
    def test_pure_blue(self):
        """Test conversion of pure blue."""
        hsl = rgb_to_hsl(RGB(r=0, g=0, b=255))
        assert hsl.hue == pytest.approx(240.0, abs=1)
        assert hsl.saturation == pytest.approx(1.0, abs=0.01)
    
    def test_black(self):
        """Test conversion of black."""
        hsl = rgb_to_hsl(RGB(r=0, g=0, b=0))
        assert hsl.saturation == 0.0
        assert hsl.lightness == 0.0
    
    def test_white(self):
        """Test conversion of white."""
        hsl = rgb_to_hsl(RGB(r=255, g=255, b=255))
        assert hsl.saturation == 0.0
        assert hsl.lightness == pytest.approx(1.0, abs=0.01)
    
    def test_gray(self):
        """Test conversion of gray (no saturation)."""
        hsl = rgb_to_hsl(RGB(r=128, g=128, b=128))
        assert hsl.saturation == 0.0
        assert hsl.lightness == pytest.approx(0.5, abs=0.01)


class TestHexToHsl:
    """Tests for hex_to_hsl function."""
    
    def test_hex_to_hsl_conversion(self):
        """Test direct hex to HSL conversion."""
        hsl = hex_to_hsl("#FF0000")  # Red
        assert hsl.hue == pytest.approx(0.0, abs=1)
        assert hsl.saturation == pytest.approx(1.0, abs=0.01)


class TestColorNameToHex:
    """Tests for color_name_to_hex function."""
    
    def test_known_color(self):
        """Test lookup of known color names."""
        assert color_name_to_hex("red") == "#FF0000"
        assert color_name_to_hex("navy") == "#000080"
        assert color_name_to_hex("black") == "#000000"
    
    def test_case_insensitive(self):
        """Test that lookup is case-insensitive."""
        assert color_name_to_hex("RED") == "#FF0000"
        assert color_name_to_hex("Navy") == "#000080"
        assert color_name_to_hex("BLACK") == "#000000"
    
    def test_strip_whitespace(self):
        """Test that whitespace is stripped."""
        assert color_name_to_hex("  red  ") == "#FF0000"
    
    def test_unknown_color_returns_none(self):
        """Test that unknown colors return None."""
        assert color_name_to_hex("nonexistent_color") is None
        assert color_name_to_hex("xyz123") is None


# =============================================================================
# NEUTRAL COLOR DETECTION TESTS
# =============================================================================

class TestIsNeutralColor:
    """Tests for is_neutral_color function."""
    
    def test_neutral_colors(self):
        """Test that neutral colors are correctly identified."""
        for color in ["black", "white", "gray", "grey", "beige", "cream", "ivory"]:
            assert is_neutral_color(color) is True, f"{color} should be neutral"
    
    def test_non_neutral_colors(self):
        """Test that non-neutral colors are not flagged as neutral."""
        for color in ["red", "blue", "green", "purple", "orange"]:
            assert is_neutral_color(color) is False, f"{color} should not be neutral"
    
    def test_case_insensitive(self):
        """Test that neutral detection is case-insensitive."""
        assert is_neutral_color("BLACK") is True
        assert is_neutral_color("Beige") is True


class TestIsNeutralHsl:
    """Tests for is_neutral_hsl function."""
    
    def test_low_saturation_is_neutral(self):
        """Test that low saturation colors are neutral."""
        hsl = HSL(hue=180, saturation=0.10, lightness=0.5)
        assert is_neutral_hsl(hsl) is True
    
    def test_near_black_is_neutral(self):
        """Test that very dark colors are neutral."""
        hsl = HSL(hue=180, saturation=0.5, lightness=0.10)
        assert is_neutral_hsl(hsl) is True
    
    def test_near_white_is_neutral(self):
        """Test that very light colors are neutral."""
        hsl = HSL(hue=180, saturation=0.5, lightness=0.90)
        assert is_neutral_hsl(hsl) is True
    
    def test_saturated_mid_lightness_not_neutral(self):
        """Test that saturated colors with mid lightness are not neutral."""
        hsl = HSL(hue=180, saturation=0.8, lightness=0.5)
        assert is_neutral_hsl(hsl) is False


# =============================================================================
# HUE DIFFERENCE CALCULATION TESTS
# =============================================================================

class TestComputeHueDifference:
    """Tests for compute_hue_difference function."""
    
    def test_same_hue(self):
        """Test difference between same hues."""
        assert compute_hue_difference(0, 0) == 0
        assert compute_hue_difference(180, 180) == 0
    
    def test_opposite_hues(self):
        """Test difference between opposite hues."""
        assert compute_hue_difference(0, 180) == 180
        assert compute_hue_difference(90, 270) == 180
    
    def test_adjacent_hues(self):
        """Test difference between adjacent hues."""
        assert compute_hue_difference(0, 30) == 30
        assert compute_hue_difference(30, 0) == 30
    
    def test_wrap_around(self):
        """Test difference that wraps around the color wheel."""
        # 350° to 10° = 20° (not 340°)
        assert compute_hue_difference(350, 10) == 20
        assert compute_hue_difference(10, 350) == 20


# =============================================================================
# COLOR HARMONY CALCULATION TESTS
# =============================================================================

class TestComputeColorHarmonyFromHsl:
    """Tests for compute_color_harmony_from_hsl function."""
    
    def test_neutral_harmony(self):
        """Test that neutral colors get high harmony score."""
        neutral = HSL(hue=0, saturation=0.05, lightness=0.5)  # Very desaturated
        chromatic = HSL(hue=180, saturation=1.0, lightness=0.5)
        
        score = compute_color_harmony_from_hsl(neutral, chromatic)
        assert score == 0.95
    
    def test_complementary_harmony(self):
        """Test complementary colors (180° apart)."""
        red = HSL(hue=0, saturation=1.0, lightness=0.5)
        cyan = HSL(hue=180, saturation=1.0, lightness=0.5)
        
        score = compute_color_harmony_from_hsl(red, cyan)
        assert score >= 0.85  # Should be high (complementary)
    
    def test_analogous_harmony(self):
        """Test analogous colors (within 60°)."""
        red = HSL(hue=0, saturation=1.0, lightness=0.5)
        orange = HSL(hue=30, saturation=1.0, lightness=0.5)
        
        score = compute_color_harmony_from_hsl(red, orange)
        assert score >= 0.80  # Analogous or monochromatic
    
    def test_monochromatic_harmony(self):
        """Test monochromatic colors (same hue, different sat/light)."""
        light_blue = HSL(hue=200, saturation=0.8, lightness=0.7)
        dark_blue = HSL(hue=205, saturation=1.0, lightness=0.3)
        
        score = compute_color_harmony_from_hsl(light_blue, dark_blue)
        assert score >= 0.80
    
    def test_clashing_colors_get_lower_score(self):
        """Test that clashing colors get lower harmony scores."""
        color1 = HSL(hue=0, saturation=1.0, lightness=0.5)
        color2 = HSL(hue=70, saturation=1.0, lightness=0.5)  # Not complementary/analogous
        
        score = compute_color_harmony_from_hsl(color1, color2)
        assert score <= 0.85  # Should be lower than complementary


class TestComputeColorHarmony:
    """Tests for the main compute_color_harmony function."""
    
    def test_color_names(self):
        """Test harmony calculation using color names."""
        score = compute_color_harmony("red", "green")
        assert 0.0 <= score <= 1.0
    
    def test_hex_codes(self):
        """Test harmony calculation using hex codes."""
        score = compute_color_harmony("#FF0000", "#00FF00", 
                                       color1_is_hex=True, color2_is_hex=True)
        assert 0.0 <= score <= 1.0
    
    def test_neutral_with_any_color(self):
        """Test that neutral colors pair well with everything."""
        score_black = compute_color_harmony("black", "red")
        score_white = compute_color_harmony("white", "blue")
        score_gray = compute_color_harmony("gray", "purple")
        
        assert score_black == 0.95
        assert score_white == 0.95
        assert score_gray == 0.95
    
    def test_unknown_color_returns_default(self):
        """Test that unknown colors return default score."""
        score = compute_color_harmony("nonexistent", "red")
        assert score == 0.50
        
        score = compute_color_harmony("blue", "unknown_xyz")
        assert score == 0.50
    
    def test_multicolor_handling(self):
        """Test handling of multicolor/rainbow items."""
        score = compute_color_harmony("multi", "red")
        assert score == 0.60
        
        score = compute_color_harmony("blue", "rainbow")
        assert score == 0.60
    
    def test_mixed_input_types(self):
        """Test mixing color names and hex codes."""
        score = compute_color_harmony("red", "#00FF00", 
                                       color1_is_hex=False, color2_is_hex=True)
        assert 0.0 <= score <= 1.0


# =============================================================================
# COLOR SERVICE CLASS TESTS
# =============================================================================

class TestColorService:
    """Tests for the ColorService class."""
    
    def test_initialization(self, color_service: ColorService):
        """Test that ColorService initializes correctly."""
        assert color_service is not None
        assert color_service._color_matrix == {}
        assert color_service._initialized is False
    
    def test_compute_harmony(self, color_service: ColorService):
        """Test compute_harmony method."""
        score = color_service.compute_harmony("navy", "beige")
        assert score == 0.95  # Neutral harmony
    
    def test_build_color_compatibility_matrix(
        self, 
        color_service: ColorService, 
        diverse_product_catalog: list
    ):
        """Test building a color compatibility matrix."""
        matrix = color_service.build_color_compatibility_matrix(diverse_product_catalog)
        
        # Check matrix structure
        assert isinstance(matrix, dict)
        assert len(matrix) == len(diverse_product_catalog)
        
        # Check that all products are in the matrix
        for product in diverse_product_catalog:
            assert product.sku_id in matrix
            assert len(matrix[product.sku_id]) == len(diverse_product_catalog)
        
        # Check diagonal (same product = 1.0)
        for sku in matrix:
            assert matrix[sku][sku] == 1.0
    
    def test_matrix_symmetry(
        self, 
        color_service: ColorService,
        diverse_product_catalog: list
    ):
        """Test that the color matrix is symmetric."""
        matrix = color_service.build_color_compatibility_matrix(diverse_product_catalog)
        
        skus = list(matrix.keys())
        for i, sku_a in enumerate(skus):
            for sku_b in skus[i+1:]:
                assert matrix[sku_a][sku_b] == pytest.approx(matrix[sku_b][sku_a], abs=0.01)
    
    def test_matrix_values_in_range(
        self,
        color_service: ColorService,
        diverse_product_catalog: list
    ):
        """Test that all matrix values are in valid range."""
        matrix = color_service.build_color_compatibility_matrix(diverse_product_catalog)
        
        for sku_a in matrix:
            for sku_b in matrix[sku_a]:
                score = matrix[sku_a][sku_b]
                assert 0.0 <= score <= 1.0, f"Invalid score {score} for {sku_a}-{sku_b}"
    
    def test_get_product_color(self, color_service: ColorService, sample_top_product):
        """Test extracting color from a product."""
        color, is_hex = color_service.get_product_color(sample_top_product)
        
        # Should prefer hex code if available
        assert color == "#000080"  # Navy hex
        assert is_hex is True


# =============================================================================
# EDGE CASES AND ERROR HANDLING
# =============================================================================

class TestEdgeCases:
    """Tests for edge cases and error handling."""
    
    def test_empty_product_list(self, color_service: ColorService):
        """Test building matrix with empty product list."""
        matrix = color_service.build_color_compatibility_matrix([])
        assert matrix == {}
    
    def test_single_product(self, color_service: ColorService, sample_top_product):
        """Test building matrix with single product."""
        matrix = color_service.build_color_compatibility_matrix([sample_top_product])
        
        assert len(matrix) == 1
        assert matrix[sample_top_product.sku_id][sample_top_product.sku_id] == 1.0
    
    def test_invalid_hex_in_harmony_calculation(self):
        """Test that invalid hex codes are handled gracefully."""
        score = compute_color_harmony("#ZZZZZZ", "#FF0000", 
                                       color1_is_hex=True, color2_is_hex=True)
        # Should return default score instead of crashing
        assert score == 0.50
    
    def test_all_neutral_colors_have_hex(self):
        """Verify all neutral color names have hex mappings."""
        for color in NEUTRAL_COLORS:
            hex_code = color_name_to_hex(color)
            assert hex_code is not None, f"Neutral color '{color}' missing hex mapping"
    
    def test_color_dictionary_consistency(self):
        """Test that color dictionary entries are valid."""
        for name, hex_code in COLOR_NAME_TO_HEX.items():
            if hex_code == "#RAINBOW":
                continue  # Skip special cases
            
            # All hex codes should be valid
            try:
                rgb = hex_to_rgb(hex_code)
                assert 0 <= rgb.r <= 255
                assert 0 <= rgb.g <= 255
                assert 0 <= rgb.b <= 255
            except ValueError:
                pytest.fail(f"Invalid hex code for '{name}': {hex_code}")
