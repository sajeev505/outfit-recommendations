"""
Services for the Outfit Recommendation System.

This module exports all service classes and utility functions.

Exports:
    Color Service:
        - ColorService: Main class for color harmony calculations
        - get_color_service: Get singleton ColorService instance
        - hex_to_hsl: Convert hex color to HSL
        - hex_to_rgb: Convert hex color to RGB
        - rgb_to_hsl: Convert RGB to HSL
        - color_name_to_hex: Convert color name to hex code
        - is_neutral_color: Check if color is neutral
        - compute_color_harmony: Calculate harmony score between colors
        - HSL: HSL color dataclass
        - RGB: RGB color dataclass
    
    Style Service:
        - StyleService: Main class for style compatibility calculations
        - get_style_service: Get singleton StyleService instance
        - get_style_compatibility: Get compatibility between two styles
        - get_style_weight: Get dominance weight for a style
        - extract_styles_from_product: Extract styles from a product
        - calculate_style_consistency: Calculate outfit style consistency
    
    Recommendation Service:
        - RecommendationEngine: Core outfit recommendation engine
        - get_recommendation_engine: Get singleton engine instance
        - initialize_engine: Initialize the engine with product data
        - FilterConfig: Configuration for candidate filtering
        - RecommendationResult: Result container for recommendations
"""

from .color_service import (
    # Classes
    ColorService,
    HSL,
    RGB,
    # Functions
    get_color_service,
    hex_to_hsl,
    hex_to_rgb,
    rgb_to_hsl,
    color_name_to_hex,
    is_neutral_color,
    is_neutral_hsl,
    compute_color_harmony,
    compute_color_harmony_from_hsl,
    compute_hue_difference,
    # Constants
    COLOR_NAME_TO_HEX,
    NEUTRAL_COLORS,
)

from .style_service import (
    # Classes
    StyleService,
    StyleWeight,
    # Functions
    get_style_service,
    get_style_compatibility,
    get_style_weight,
    extract_styles_from_product,
    extract_styles_from_text,
    calculate_style_consistency,
    calculate_style_consistency_simple,
    # Constants
    STYLE_COMPATIBILITY,
    STYLE_WEIGHTS,
    STYLE_KEYWORDS,
    BRAND_STYLES,
)

from .recommendation_service import (
    # Classes
    RecommendationEngine,
    FilterConfig,
    RecommendationResult,
    # Functions
    get_recommendation_engine,
    initialize_engine,
    # Decorators
    timing_decorator,
    cached_recommendation,
)

__all__ = [
    # Color Service - Classes
    "ColorService",
    "HSL",
    "RGB",
    # Color Service - Functions
    "get_color_service",
    "hex_to_hsl",
    "hex_to_rgb",
    "rgb_to_hsl",
    "color_name_to_hex",
    "is_neutral_color",
    "is_neutral_hsl",
    "compute_color_harmony",
    "compute_color_harmony_from_hsl",
    "compute_hue_difference",
    # Color Service - Constants
    "COLOR_NAME_TO_HEX",
    "NEUTRAL_COLORS",
    # Style Service - Classes
    "StyleService",
    "StyleWeight",
    # Style Service - Functions
    "get_style_service",
    "get_style_compatibility",
    "get_style_weight",
    "extract_styles_from_product",
    "extract_styles_from_text",
    "calculate_style_consistency",
    "calculate_style_consistency_simple",
    # Style Service - Constants
    "STYLE_COMPATIBILITY",
    "STYLE_WEIGHTS",
    "STYLE_KEYWORDS",
    "BRAND_STYLES",
    # Recommendation Service - Classes
    "RecommendationEngine",
    "FilterConfig",
    "RecommendationResult",
    # Recommendation Service - Functions
    "get_recommendation_engine",
    "initialize_engine",
    # Recommendation Service - Decorators
    "timing_decorator",
    "cached_recommendation",
]
