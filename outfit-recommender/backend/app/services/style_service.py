"""
Style Compatibility Engine for the Outfit Recommendation System.

This module provides style matching algorithms, compatibility scoring,
and style extraction from products. The engine uses a pre-defined
compatibility matrix based on fashion theory and real product data.

Style Theory Reference:
=======================

Fashion styles exist on a spectrum from casual to formal, with additional
dimensions for aesthetic categories (vintage, minimalist, etc.).

    CASUAL ←―――――――――――――――――――――――――――――→ FORMAL
       │                                      │
       ├─ Streetwear                         ├─ Business
       ├─ Athletic                           ├─ Luxury
       ├─ Bohemian                           └─ Preppy
       └─ Grunge
       
    MINIMALIST ←――――――――――――――――――――――――→ MAXIMALIST
       │                                      │
       └─ Clean, simple                       └─ Bohemian, eclectic

Style Compatibility Philosophy:
- Similar aesthetic categories pair well (casual + streetwear)
- Neutral styles (minimalist) work with many others
- Contrasting styles can clash (grunge + formal)
- Some combinations create interesting tension (vintage + luxury)

Usage Example:
    from app.services.style_service import StyleService
    
    style_service = StyleService()
    
    # Get compatibility between two styles
    score = style_service.get_style_compatibility("streetwear", "casual")
    print(f"Compatibility: {score}")  # Output: 1.0
    
    # Calculate outfit consistency
    consistency = style_service.calculate_style_consistency(outfit)
"""

from typing import Optional
from dataclasses import dataclass
import logging

from app.models.enums import StyleType

logger = logging.getLogger(__name__)


# =============================================================================
# STYLE WEIGHT SYSTEM
# =============================================================================

@dataclass
class StyleWeight:
    """
    Weight and dominance information for a style.
    
    Some styles are more "dominant" in an outfit - they heavily influence
    the overall aesthetic. Others are more "flexible" and blend easily.
    
    Attributes:
        style: The StyleType
        weight: Dominance weight (0.0-1.0, higher = more dominant)
        description: Human-readable description
    """
    style: StyleType
    weight: float
    description: str


# Style weights define how dominant each style is in an outfit
# Higher weight = style has more influence on overall look
STYLE_WEIGHTS: dict[StyleType, float] = {
    StyleType.FORMAL: 1.0,       # Highly dominant - formal pieces define the look
    StyleType.GRUNGE: 0.9,       # Very distinctive aesthetic
    StyleType.STREETWEAR: 0.85,  # Bold, statement-making
    StyleType.BOHEMIAN: 0.8,     # Distinct aesthetic
    StyleType.ATHLETIC: 0.75,    # Functional aesthetic
    StyleType.LUXURY: 0.7,       # Quality over style dominance
    StyleType.VINTAGE: 0.65,     # Can blend with multiple aesthetics
    StyleType.PREPPY: 0.6,       # Classic, blendable
    StyleType.MINIMALIST: 0.4,   # Intentionally neutral/flexible
    StyleType.CASUAL: 0.3,       # Most flexible, blends with everything
}


# =============================================================================
# STYLE COMPATIBILITY MATRIX
# =============================================================================

# Primary compatibility matrix: defines relationships between all style pairs
# Structure: style -> {compatible: [...], neutral: [...], incompatible: [...]}
# 
# Scores applied:
#   - compatible: 1.0 (excellent pairing)
#   - neutral: 0.7 (acceptable, won't clash)
#   - incompatible: 0.3 (may clash, use with caution)
#   - same style: 1.0 (always compatible with itself)
#   - not listed: 0.5 (unknown/default)

STYLE_COMPATIBILITY: dict[str, dict[str, list[str]]] = {
    "casual": {
        "compatible": [
            "streetwear",   # Casual streetwear is common
            "athletic",     # Athleisure
            "minimalist",   # Clean casual
            "vintage",      # Relaxed vintage vibes
            "preppy",       # Casual preppy (polo + jeans)
        ],
        "neutral": [
            "bohemian",     # Can work in casual settings
            "luxury",       # Casual luxury exists
        ],
        "incompatible": [
            "formal",       # Opposite ends of spectrum
            "grunge",       # Aesthetic mismatch
        ],
    },
    
    "formal": {
        "compatible": [
            "luxury",       # Formal luxury pairing
            "minimalist",   # Clean, professional
            "preppy",       # Classic formal elements
        ],
        "neutral": [
            "vintage",      # Classic vintage can be formal
        ],
        "incompatible": [
            "streetwear",   # Aesthetic clash
            "athletic",     # Function vs. form
            "bohemian",     # Casual vs. formal
            "grunge",       # Direct opposition
            "casual",       # Opposite ends
        ],
    },
    
    "streetwear": {
        "compatible": [
            "casual",       # Everyday streetwear
            "athletic",     # Sporty street style
            "vintage",      # Retro streetwear
            "grunge",       # Urban edge
        ],
        "neutral": [
            "luxury",       # High-end streetwear exists
            "minimalist",   # Clean street style
        ],
        "incompatible": [
            "formal",       # Aesthetic clash
            "preppy",       # Different subcultures
            "bohemian",     # Different aesthetics
        ],
    },
    
    "athletic": {
        "compatible": [
            "casual",       # Athleisure
            "streetwear",   # Sporty street
            "minimalist",   # Clean athletic wear
        ],
        "neutral": [
            "vintage",      # Retro sportswear
        ],
        "incompatible": [
            "formal",       # Function clash
            "luxury",       # Unless high-end athletic
            "bohemian",     # Aesthetic mismatch
            "grunge",       # Different vibes
            "preppy",       # Different contexts
        ],
    },
    
    "vintage": {
        "compatible": [
            "casual",       # Relaxed vintage
            "streetwear",   # Retro street style
            "bohemian",     # Similar free-spirit vibe
            "grunge",       # 90s aesthetic
        ],
        "neutral": [
            "luxury",       # Vintage luxury
            "formal",       # Classic vintage formal
            "preppy",       # Heritage style
            "minimalist",   # Clean vintage
        ],
        "incompatible": [
            "athletic",     # Limited overlap
        ],
    },
    
    "luxury": {
        "compatible": [
            "formal",       # High-end formal
            "minimalist",   # Quiet luxury
            "preppy",       # Classic luxury
        ],
        "neutral": [
            "casual",       # Casual luxury
            "streetwear",   # Luxury streetwear (Balenciaga, etc.)
            "vintage",      # Vintage luxury pieces
        ],
        "incompatible": [
            "athletic",     # Different contexts
            "grunge",       # Aesthetic opposition
            "bohemian",     # Different philosophy
        ],
    },
    
    "minimalist": {
        "compatible": [
            "casual",       # Clean casual
            "formal",       # Professional minimal
            "athletic",     # Functional minimal
            "luxury",       # Quiet luxury
        ],
        "neutral": [
            "streetwear",   # Clean street
            "vintage",      # Can blend
            "preppy",       # Classic elements
        ],
        "incompatible": [
            "bohemian",     # Maximalist vs minimalist
            "grunge",       # Different aesthetics
        ],
    },
    
    "bohemian": {
        "compatible": [
            "vintage",      # Similar free-spirit vibe
        ],
        "neutral": [
            "casual",       # Relaxed settings
            "grunge",       # Alternative aesthetics
        ],
        "incompatible": [
            "formal",       # Opposite philosophy
            "athletic",     # Different contexts
            "luxury",       # Different aesthetic
            "minimalist",   # Max vs min
            "streetwear",   # Different subcultures
            "preppy",       # Different vibes
        ],
    },
    
    "preppy": {
        "compatible": [
            "casual",       # Casual preppy
            "formal",       # Business casual
            "luxury",       # Classic luxury
        ],
        "neutral": [
            "minimalist",   # Clean preppy
            "vintage",      # Heritage style
        ],
        "incompatible": [
            "streetwear",   # Different subcultures
            "athletic",     # Different contexts (unless tennis/golf)
            "bohemian",     # Opposite aesthetics
            "grunge",       # Opposite aesthetics
        ],
    },
    
    "grunge": {
        "compatible": [
            "streetwear",   # Urban edge
            "vintage",      # 90s grunge
        ],
        "neutral": [
            "bohemian",     # Alternative aesthetics
        ],
        "incompatible": [
            "formal",       # Direct opposition
            "luxury",       # Aesthetic clash
            "athletic",     # Different vibes
            "minimalist",   # Different philosophy
            "preppy",       # Opposite subcultures
            "casual",       # Basic vs. edgy
        ],
    },
}


# =============================================================================
# STYLE KEYWORDS FOR EXTRACTION
# =============================================================================

# Keywords that indicate each style (used for extracting style from product data)
STYLE_KEYWORDS: dict[StyleType, list[str]] = {
    StyleType.CASUAL: [
        "casual", "everyday", "relaxed", "comfortable", "easy",
        "laid-back", "weekend", "chill", "basic", "simple", "effortless",
    ],
    StyleType.FORMAL: [
        "formal", "elegant", "office", "business", "professional",
        "dress", "suit", "corporate", "executive", "smart", "dressy",
        "black-tie", "cocktail",
    ],
    StyleType.STREETWEAR: [
        "street", "urban", "hip-hop", "skate", "graffiti", "hypebeast",
        "supreme", "off-white", "bape", "stussy", "palace", "drop",
        "hype", "sneakerhead", "yeezy",
    ],
    StyleType.ATHLETIC: [
        "sport", "running", "fitness", "gym", "training", "workout",
        "active", "performance", "athletic", "exercise", "yoga",
        "marathon", "activewear", "athleisure", "sporty",
    ],
    StyleType.VINTAGE: [
        "vintage", "retro", "classic", "old-school", "throwback",
        "heritage", "nostalgic", "antique", "90s", "80s", "70s",
        "timeless", "traditional", "historical",
    ],
    StyleType.LUXURY: [
        "premium", "designer", "luxury", "high-end", "exclusive",
        "boutique", "couture", "fashion", "deluxe", "elite", "refined",
        "sophisticated", "upscale", "opulent",
    ],
    StyleType.MINIMALIST: [
        "minimal", "minimalist", "simple", "clean", "understated",
        "basic", "essential", "sleek", "modern", "monochrome",
        "nude", "neutral", "quiet",
    ],
    StyleType.BOHEMIAN: [
        "boho", "bohemian", "hippie", "free-spirit", "artsy",
        "eclectic", "ethnic", "tribal", "folk", "flowing",
        "layered", "earthy", "gypsy",
    ],
    StyleType.PREPPY: [
        "preppy", "ivy", "collegiate", "polo", "tennis", "yacht",
        "country club", "classic american", "ralph lauren", "varsity",
        "nautical", "plaid", "cable-knit",
    ],
    StyleType.GRUNGE: [
        "grunge", "punk", "rock", "edgy", "alternative",
        "distressed", "ripped", "band", "rebellious", "dark",
        "oversized", "flannel", "chains",
    ],
}


# =============================================================================
# BRAND TO STYLE MAPPING
# =============================================================================

# Map known brands to their primary styles (helps with style inference)
BRAND_STYLES: dict[str, list[StyleType]] = {
    # Luxury brands
    "amiri": [StyleType.LUXURY, StyleType.STREETWEAR],
    "ami paris": [StyleType.LUXURY, StyleType.MINIMALIST],
    "polo ralph lauren": [StyleType.PREPPY, StyleType.LUXURY],
    "kenzo": [StyleType.LUXURY, StyleType.STREETWEAR],
    "fear of god": [StyleType.STREETWEAR, StyleType.LUXURY, StyleType.MINIMALIST],
    "all saints": [StyleType.GRUNGE, StyleType.CASUAL],
    
    # Streetwear brands
    "supreme": [StyleType.STREETWEAR],
    "bape": [StyleType.STREETWEAR],
    "palace": [StyleType.STREETWEAR],
    "stussy": [StyleType.STREETWEAR, StyleType.CASUAL],
    
    # Athletic brands
    "nike": [StyleType.ATHLETIC, StyleType.STREETWEAR],
    "adidas": [StyleType.ATHLETIC, StyleType.STREETWEAR],
    "puma": [StyleType.ATHLETIC, StyleType.CASUAL],
    "new balance": [StyleType.ATHLETIC, StyleType.VINTAGE],
    
    # Casual/Indie brands
    "myugen": [StyleType.STREETWEAR, StyleType.CASUAL, StyleType.VINTAGE],
    "hashway": [StyleType.CASUAL, StyleType.MINIMALIST],
    "blacklist co": [StyleType.MINIMALIST, StyleType.STREETWEAR],
    "forfksake": [StyleType.STREETWEAR, StyleType.GRUNGE],
    "nofomo": [StyleType.CASUAL, StyleType.STREETWEAR],
}


# =============================================================================
# CORE FUNCTIONS
# =============================================================================

def get_style_compatibility(style_a: str | StyleType, style_b: str | StyleType) -> float:
    """
    Get compatibility score between two styles.
    
    Scoring:
    ┌────────────────────┬───────┬──────────────────────────────┐
    │ Relationship       │ Score │ Description                  │
    ├────────────────────┼───────┼──────────────────────────────┤
    │ Same style         │ 1.0   │ Perfect match                │
    │ Compatible         │ 1.0   │ Pairs well together          │
    │ Neutral            │ 0.7   │ Acceptable, won't clash      │
    │ Unknown            │ 0.5   │ Not in matrix                │
    │ Incompatible       │ 0.3   │ May clash                    │
    └────────────────────┴───────┴──────────────────────────────┘
    
    Args:
        style_a: First style (StyleType or string)
        style_b: Second style (StyleType or string)
        
    Returns:
        float: Compatibility score (0.0 - 1.0)
        
    Examples:
        >>> get_style_compatibility("streetwear", "casual")
        1.0
        >>> get_style_compatibility("formal", "grunge")
        0.3
        >>> get_style_compatibility(StyleType.CASUAL, StyleType.ATHLETIC)
        1.0
    """
    # Normalize to lowercase strings
    if isinstance(style_a, StyleType):
        style_a = style_a.value
    if isinstance(style_b, StyleType):
        style_b = style_b.value
    
    style_a = style_a.lower().strip()
    style_b = style_b.lower().strip()
    
    # Same style = perfect compatibility
    if style_a == style_b:
        return 1.0
    
    # Check if style_a is in our matrix
    if style_a not in STYLE_COMPATIBILITY:
        logger.debug(f"Unknown style: {style_a}")
        return 0.5  # Default for unknown styles
    
    style_map = STYLE_COMPATIBILITY[style_a]
    
    # Check relationship
    if style_b in style_map.get("compatible", []):
        return 1.0
    elif style_b in style_map.get("neutral", []):
        return 0.7
    elif style_b in style_map.get("incompatible", []):
        return 0.3
    else:
        return 0.5  # Not specified = default


def get_style_weight(style: str | StyleType) -> float:
    """
    Get the dominance weight for a style.
    
    Higher weight means the style has more influence on overall outfit aesthetic.
    
    Args:
        style: The style to get weight for
        
    Returns:
        float: Weight value (0.0 - 1.0)
    """
    if isinstance(style, str):
        try:
            style = StyleType(style.lower().strip())
        except ValueError:
            return 0.5  # Default weight for unknown styles
    
    return STYLE_WEIGHTS.get(style, 0.5)


def extract_styles_from_text(text: str) -> list[StyleType]:
    """
    Extract style types from a text string (title, description, tags).
    
    Searches for style keywords in the text and returns matching styles.
    
    Args:
        text: Text to search for style keywords
        
    Returns:
        list[StyleType]: List of detected styles (may be empty)
        
    Example:
        >>> extract_styles_from_text("casual streetwear hoodie")
        [StyleType.CASUAL, StyleType.STREETWEAR]
        >>> extract_styles_from_text("premium designer jacket")
        [StyleType.LUXURY]
    """
    if not text:
        return []
    
    text_lower = text.lower()
    found_styles: set[StyleType] = set()
    
    for style_type, keywords in STYLE_KEYWORDS.items():
        for keyword in keywords:
            if keyword in text_lower:
                found_styles.add(style_type)
                break  # Found this style, move to next
    
    return list(found_styles)


def extract_styles_from_product(product) -> list[StyleType]:
    """
    Extract style types from a product.
    
    Analyzes multiple product fields in order of priority:
    1. Pre-existing styles in product.attributes.styles
    2. Brand-based style inference
    3. Tags-based extraction
    4. Title-based extraction
    5. Description-based extraction
    
    Args:
        product: Product instance with title, tags, description, brand
        
    Returns:
        list[StyleType]: List of detected styles (defaults to [CASUAL] if none found)
        
    Example:
        >>> product = Product(
        ...     title="Fear of God Essentials Hoodie",
        ...     brand="fear of god",
        ...     tags=["casual", "streetwear", "hoodie"]
        ... )
        >>> styles = extract_styles_from_product(product)
        >>> print(styles)
        [StyleType.STREETWEAR, StyleType.LUXURY, StyleType.CASUAL]
    """
    found_styles: set[StyleType] = set()
    
    # 1. Check pre-existing styles in attributes
    try:
        if product.attributes and product.attributes.styles:
            for style in product.attributes.styles:
                if isinstance(style, StyleType):
                    found_styles.add(style)
                elif isinstance(style, str):
                    try:
                        found_styles.add(StyleType(style.lower()))
                    except ValueError:
                        pass
    except AttributeError:
        pass
    
    # 2. Brand-based inference
    try:
        brand = product.brand.lower().strip() if product.brand else ""
        if brand in BRAND_STYLES:
            found_styles.update(BRAND_STYLES[brand])
    except AttributeError:
        pass
    
    # 3. Tags-based extraction
    try:
        if product.tags:
            tags_text = " ".join(product.tags)
            found_styles.update(extract_styles_from_text(tags_text))
    except AttributeError:
        pass
    
    # 4. Title-based extraction
    try:
        if product.title:
            found_styles.update(extract_styles_from_text(product.title))
    except AttributeError:
        pass
    
    # 5. Description-based extraction (lower priority, only if needed)
    if not found_styles:
        try:
            if product.description:
                found_styles.update(extract_styles_from_text(product.description))
        except AttributeError:
            pass
    
    # Default to CASUAL if no styles detected
    if not found_styles:
        found_styles.add(StyleType.CASUAL)
    
    return list(found_styles)


def calculate_style_consistency(outfit) -> float:
    """
    Calculate the overall style consistency score for an outfit.
    
    This function:
    1. Extracts styles from all products in the outfit
    2. Calculates pairwise compatibility scores
    3. Applies style weights to determine influence
    4. Returns a weighted average consistency score
    
    Algorithm:
    - For each unique pair of products, get their style compatibility
    - Weight the score by the product styles' dominance
    - Average all pairwise scores
    
    Args:
        outfit: Outfit instance with base_product and components
        
    Returns:
        float: Consistency score (0.0 - 1.0)
        
    Example:
        >>> # Outfit with all streetwear items
        >>> outfit.base_product = streetwear_hoodie
        >>> outfit.components.bottom = cargo_pants
        >>> outfit.components.footwear = jordan_sneakers
        >>> score = calculate_style_consistency(outfit)
        >>> print(f"Consistency: {score}")  # High score (~0.9+)
    """
    # Get all products in the outfit
    all_products = []
    
    try:
        if outfit.base_product:
            all_products.append(outfit.base_product)
    except AttributeError:
        pass
    
    try:
        all_products.extend(outfit.components.get_all_products())
    except AttributeError:
        pass
    
    if len(all_products) < 2:
        return 1.0  # Single item or empty = perfect consistency
    
    # Extract styles for all products
    product_styles: list[tuple[object, list[StyleType]]] = []
    for product in all_products:
        styles = extract_styles_from_product(product)
        product_styles.append((product, styles))
    
    # Calculate pairwise compatibility
    compatibility_scores: list[float] = []
    
    for i, (prod_a, styles_a) in enumerate(product_styles):
        for j, (prod_b, styles_b) in enumerate(product_styles):
            if i >= j:
                continue  # Avoid duplicate pairs and self-comparison
            
            # Get best compatibility between any style pair
            pair_scores = []
            for style_a in styles_a:
                for style_b in styles_b:
                    score = get_style_compatibility(style_a, style_b)
                    # Weight by style dominance
                    weight_a = get_style_weight(style_a)
                    weight_b = get_style_weight(style_b)
                    weighted_score = score * (weight_a + weight_b) / 2
                    pair_scores.append(weighted_score)
            
            if pair_scores:
                # Use average of all style pairs for this product pair
                avg_score = sum(pair_scores) / len(pair_scores)
                compatibility_scores.append(avg_score)
    
    if not compatibility_scores:
        return 1.0  # No pairs to compare
    
    # Return average of all pairwise scores
    return sum(compatibility_scores) / len(compatibility_scores)


def calculate_style_consistency_simple(styles_list: list[list[StyleType]]) -> float:
    """
    Simplified style consistency calculation from lists of styles.
    
    Useful when you already have styles extracted and don't need
    product-level analysis.
    
    Args:
        styles_list: List of style lists, one per product
        
    Returns:
        float: Consistency score (0.0 - 1.0)
        
    Example:
        >>> styles = [
        ...     [StyleType.STREETWEAR, StyleType.CASUAL],
        ...     [StyleType.STREETWEAR],
        ...     [StyleType.ATHLETIC, StyleType.CASUAL]
        ... ]
        >>> score = calculate_style_consistency_simple(styles)
        >>> print(f"Score: {score}")
    """
    if len(styles_list) < 2:
        return 1.0
    
    compatibility_scores: list[float] = []
    
    for i, styles_a in enumerate(styles_list):
        for j, styles_b in enumerate(styles_list):
            if i >= j:
                continue
            
            pair_scores = []
            for style_a in styles_a:
                for style_b in styles_b:
                    score = get_style_compatibility(style_a, style_b)
                    pair_scores.append(score)
            
            if pair_scores:
                compatibility_scores.append(max(pair_scores))  # Use best match
    
    return sum(compatibility_scores) / len(compatibility_scores) if compatibility_scores else 1.0


# =============================================================================
# STYLE SERVICE CLASS
# =============================================================================

class StyleService:
    """
    Service class for style compatibility calculations.
    
    Provides a high-level interface for:
    - Getting style compatibility between products
    - Calculating outfit consistency
    - Extracting styles from products
    - Building style-based product groups
    
    Example:
        >>> from app.services.style_service import StyleService
        >>> 
        >>> style_service = StyleService()
        >>> 
        >>> # Check compatibility
        >>> score = style_service.get_compatibility("streetwear", "casual")
        >>> print(f"Compatibility: {score}")
        >>> 
        >>> # Extract product styles
        >>> styles = style_service.extract_styles(product)
        >>> print(f"Styles: {styles}")
    """
    
    def __init__(self):
        """Initialize the style service."""
        logger.info("StyleService initialized")
    
    def get_compatibility(
        self,
        style_a: str | StyleType,
        style_b: str | StyleType
    ) -> float:
        """
        Get compatibility score between two styles.
        
        Args:
            style_a: First style
            style_b: Second style
            
        Returns:
            float: Compatibility score (0.0 - 1.0)
        """
        return get_style_compatibility(style_a, style_b)
    
    def get_weight(self, style: str | StyleType) -> float:
        """
        Get dominance weight for a style.
        
        Args:
            style: The style to get weight for
            
        Returns:
            float: Weight (0.0 - 1.0)
        """
        return get_style_weight(style)
    
    def extract_styles(self, product) -> list[StyleType]:
        """
        Extract styles from a product.
        
        Args:
            product: Product instance
            
        Returns:
            list[StyleType]: Detected styles
        """
        return extract_styles_from_product(product)
    
    def calculate_consistency(self, outfit) -> float:
        """
        Calculate style consistency for an outfit.
        
        Args:
            outfit: Outfit instance
            
        Returns:
            float: Consistency score (0.0 - 1.0)
        """
        return calculate_style_consistency(outfit)
    
    def calculate_product_pair_compatibility(
        self,
        product_a,
        product_b
    ) -> float:
        """
        Calculate style compatibility between two products.
        
        Extracts styles from both products and returns the best
        compatibility score among all style pairs.
        
        Args:
            product_a: First product
            product_b: Second product
            
        Returns:
            float: Compatibility score (0.0 - 1.0)
        """
        styles_a = extract_styles_from_product(product_a)
        styles_b = extract_styles_from_product(product_b)
        
        scores = []
        for s_a in styles_a:
            for s_b in styles_b:
                scores.append(get_style_compatibility(s_a, s_b))
        
        return max(scores) if scores else 0.5
    
    def get_compatible_styles(self, style: str | StyleType) -> list[str]:
        """
        Get list of styles compatible with the given style.
        
        Args:
            style: The style to find compatible matches for
            
        Returns:
            list[str]: Compatible style names
        """
        if isinstance(style, StyleType):
            style = style.value
        style = style.lower().strip()
        
        if style not in STYLE_COMPATIBILITY:
            return []
        
        return STYLE_COMPATIBILITY[style].get("compatible", [])
    
    def get_incompatible_styles(self, style: str | StyleType) -> list[str]:
        """
        Get list of styles incompatible with the given style.
        
        Args:
            style: The style to find incompatible matches for
            
        Returns:
            list[str]: Incompatible style names
        """
        if isinstance(style, StyleType):
            style = style.value
        style = style.lower().strip()
        
        if style not in STYLE_COMPATIBILITY:
            return []
        
        return STYLE_COMPATIBILITY[style].get("incompatible", [])


# =============================================================================
# MODULE-LEVEL SINGLETON
# =============================================================================

_style_service_instance: Optional[StyleService] = None


def get_style_service() -> StyleService:
    """
    Get the singleton StyleService instance.
    
    Returns:
        StyleService: The global style service instance
    """
    global _style_service_instance
    if _style_service_instance is None:
        _style_service_instance = StyleService()
    return _style_service_instance


# =============================================================================
# UNIT TESTS
# =============================================================================

def _run_tests():
    """
    Run unit tests for the style compatibility engine.
    
    Execute with: python -m app.services.style_service
    """
    print("=" * 60)
    print("STYLE COMPATIBILITY ENGINE - UNIT TESTS")
    print("=" * 60)
    
    # Test 1: Basic style compatibility
    print("\n[TEST 1] get_style_compatibility - Basic")
    
    # Same style
    score = get_style_compatibility("casual", "casual")
    assert score == 1.0, f"Expected 1.0, got {score}"
    print(f"  ✓ casual + casual = {score}")
    
    # Compatible styles
    score = get_style_compatibility("streetwear", "casual")
    assert score == 1.0, f"Expected 1.0, got {score}"
    print(f"  ✓ streetwear + casual = {score} (compatible)")
    
    # Neutral styles
    score = get_style_compatibility("casual", "bohemian")
    assert score == 0.7, f"Expected 0.7, got {score}"
    print(f"  ✓ casual + bohemian = {score} (neutral)")
    
    # Incompatible styles
    score = get_style_compatibility("formal", "grunge")
    assert score == 0.3, f"Expected 0.3, got {score}"
    print(f"  ✓ formal + grunge = {score} (incompatible)")
    
    # Test 2: StyleType enum compatibility
    print("\n[TEST 2] get_style_compatibility - With StyleType")
    score = get_style_compatibility(StyleType.CASUAL, StyleType.ATHLETIC)
    assert score == 1.0, f"Expected 1.0, got {score}"
    print(f"  ✓ CASUAL + ATHLETIC = {score}")
    
    # Test 3: Style weights
    print("\n[TEST 3] get_style_weight")
    
    weight = get_style_weight(StyleType.FORMAL)
    assert weight == 1.0, f"Expected 1.0, got {weight}"
    print(f"  ✓ FORMAL weight = {weight} (most dominant)")
    
    weight = get_style_weight(StyleType.CASUAL)
    assert weight == 0.3, f"Expected 0.3, got {weight}"
    print(f"  ✓ CASUAL weight = {weight} (least dominant)")
    
    weight = get_style_weight("streetwear")
    assert weight == 0.85, f"Expected 0.85, got {weight}"
    print(f"  ✓ streetwear weight = {weight}")
    
    # Test 4: Extract styles from text
    print("\n[TEST 4] extract_styles_from_text")
    
    styles = extract_styles_from_text("casual streetwear hoodie")
    assert StyleType.CASUAL in styles, f"CASUAL not found in {styles}"
    assert StyleType.STREETWEAR in styles, f"STREETWEAR not found in {styles}"
    print(f"  ✓ 'casual streetwear hoodie' → {[s.value for s in styles]}")
    
    styles = extract_styles_from_text("premium designer luxury jacket")
    assert StyleType.LUXURY in styles, f"LUXURY not found in {styles}"
    print(f"  ✓ 'premium designer luxury jacket' → {[s.value for s in styles]}")
    
    styles = extract_styles_from_text("random text with no styles")
    assert len(styles) == 0, f"Expected empty, got {styles}"
    print(f"  ✓ 'random text' → {styles} (empty)")
    
    # Test 5: Simple consistency calculation
    print("\n[TEST 5] calculate_style_consistency_simple")
    
    # All same style
    styles_list = [
        [StyleType.STREETWEAR],
        [StyleType.STREETWEAR],
        [StyleType.STREETWEAR],
    ]
    score = calculate_style_consistency_simple(styles_list)
    assert score == 1.0, f"Expected 1.0, got {score}"
    print(f"  ✓ All streetwear = {score}")
    
    # Compatible styles
    styles_list = [
        [StyleType.STREETWEAR, StyleType.CASUAL],
        [StyleType.CASUAL],
        [StyleType.ATHLETIC],
    ]
    score = calculate_style_consistency_simple(styles_list)
    assert score >= 0.8, f"Expected >= 0.8, got {score}"
    print(f"  ✓ Streetwear/Casual/Athletic = {score:.2f}")
    
    # Incompatible styles
    styles_list = [
        [StyleType.FORMAL],
        [StyleType.GRUNGE],
    ]
    score = calculate_style_consistency_simple(styles_list)
    assert score <= 0.5, f"Expected <= 0.5, got {score}"
    print(f"  ✓ Formal + Grunge = {score:.2f} (clash)")
    
    # Test 6: StyleService class
    print("\n[TEST 6] StyleService")
    
    service = StyleService()
    
    score = service.get_compatibility("casual", "athletic")
    assert score == 1.0, f"Expected 1.0, got {score}"
    print(f"  ✓ get_compatibility('casual', 'athletic') = {score}")
    
    compatible = service.get_compatible_styles("streetwear")
    assert "casual" in compatible, f"'casual' not in {compatible}"
    print(f"  ✓ compatible with streetwear: {compatible}")
    
    incompatible = service.get_incompatible_styles("formal")
    assert "grunge" in incompatible, f"'grunge' not in {incompatible}"
    print(f"  ✓ incompatible with formal: {incompatible}")
    
    # Test 7: Brand style mapping
    print("\n[TEST 7] BRAND_STYLES")
    
    assert StyleType.LUXURY in BRAND_STYLES["fear of god"]
    print(f"  ✓ 'fear of god' → {[s.value for s in BRAND_STYLES['fear of god']]}")
    
    assert StyleType.PREPPY in BRAND_STYLES["polo ralph lauren"]
    print(f"  ✓ 'polo ralph lauren' → {[s.value for s in BRAND_STYLES['polo ralph lauren']]}")
    
    print("\n" + "=" * 60)
    print("ALL TESTS PASSED! ✓")
    print("=" * 60)


if __name__ == "__main__":
    _run_tests()
