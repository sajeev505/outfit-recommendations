"""
Pydantic Models for the Outfit Recommendation System.

This module exports all data models used throughout the recommendation engine,
including enums, product models, and outfit models.

Exports:
    Enums:
        - ProductCategory: Product component categories (TOP, BOTTOM, FOOTWEAR, ACCESSORY)
        - ColorFamily: Color family classifications (WARM, COOL, NEUTRAL, UNKNOWN)
        - StyleType: Fashion style types (CASUAL, FORMAL, STREETWEAR, etc.)
        - Season: Seasonal appropriateness (SPRING, SUMMER, FALL, WINTER, ALL_SEASON)
        - Occasion: Occasion types (CASUAL, FORMAL, PARTY, etc.)
        - PriceRange: Price tier classifications (BUDGET, MID, PREMIUM, LUXURY)
    
    Mappings:
        - SUBCATEGORY_TO_CATEGORY: Maps sub-categories to ProductCategory
        - COLOR_TO_FAMILY: Maps color names to ColorFamily
        - COLOR_TO_HEX: Maps color names to hex codes
    
    Product Models:
        - Product: Complete product model with computed fields
        - ProductColor: Color information for a product
        - ProductAttributes: Pre-computed product attributes
        - CompatibilityIndex: Pre-computed compatibility scores
        - ProductSummary: Lightweight product summary for API responses
    
    Outfit Models:
        - Outfit: Complete outfit recommendation model
        - OutfitComponents: Components of an outfit (top, bottom, footwear, accessories)
        - OutfitScores: Scoring information for an outfit
        - ScoreBreakdown: Detailed score breakdown by dimension
        - OutfitSummary: Lightweight outfit summary for list responses
        - OutfitResponse: Full outfit response for API
        - OutfitComponentsSummary: Lightweight components for API responses
"""

# Enums
from .enums import (
    ProductCategory,
    ColorFamily,
    StyleType,
    Season,
    Occasion,
    PriceRange,
    SUBCATEGORY_TO_CATEGORY,
    COLOR_TO_FAMILY,
    COLOR_TO_HEX,
)

# Product Models
from .product import (
    Product,
    ProductColor,
    ProductAttributes,
    CompatibilityIndex,
    ProductSummary,
)

# Outfit Models
from .outfit import (
    Outfit,
    OutfitComponents,
    OutfitComponentsSummary,
    OutfitScores,
    ScoreBreakdown,
    OutfitSummary,
    OutfitResponse,
)


__all__ = [
    # Enums
    "ProductCategory",
    "ColorFamily",
    "StyleType",
    "Season",
    "Occasion",
    "PriceRange",
    # Mappings
    "SUBCATEGORY_TO_CATEGORY",
    "COLOR_TO_FAMILY",
    "COLOR_TO_HEX",
    # Product Models
    "Product",
    "ProductColor",
    "ProductAttributes",
    "CompatibilityIndex",
    "ProductSummary",
    # Outfit Models
    "Outfit",
    "OutfitComponents",
    "OutfitComponentsSummary",
    "OutfitScores",
    "ScoreBreakdown",
    "OutfitSummary",
    "OutfitResponse",
]
