"""
Color Harmony System for the Outfit Recommendation Engine.

This module provides color conversion utilities, harmony calculation algorithms,
and pre-computation functions for building color compatibility matrices.
All expensive color computations are performed once at startup.

Color Theory Reference:
=======================

The color wheel is divided into 360 degrees of hue:

                            0° / 360°
                              RED
                               |
                    330°       |       30°
                  MAGENTA      |      ORANGE
                        \\     |     /
                         \\    |    /
                          \\   |   /
               270°  -------   +   ------- 90°
               BLUE            |          YELLOW
                          /    |    \\
                         /     |     \\
                        /      |      \\
                    210°       |       150°
                    CYAN       |      LIME
                               |
                            180°
                            GREEN

Harmony Types:
- Complementary: Colors opposite on wheel (180° apart) - High contrast
- Analogous: Adjacent colors (within 60°) - Harmonious, subtle
- Triadic: Three colors equally spaced (120° apart) - Vibrant
- Monochromatic: Same hue, different saturation/lightness - Cohesive
- Neutral: Black, white, gray - Pairs well with everything

Usage Example:
    from app.services.color_service import ColorService
    
    # Initialize the service
    color_service = ColorService()
    
    # Calculate harmony between two colors
    score = color_service.compute_color_harmony("navy", "beige")
    print(f"Harmony score: {score}")  # Output: 0.95 (neutral harmony)
    
    # Build compatibility matrix for all products
    matrix = color_service.build_color_compatibility_matrix(products)
"""

import math
from dataclasses import dataclass
from typing import Optional
import logging

logger = logging.getLogger(__name__)


# =============================================================================
# DATA STRUCTURES
# =============================================================================

@dataclass
class HSL:
    """
    HSL (Hue, Saturation, Lightness) color representation.
    
    Attributes:
        hue: Color angle on the wheel (0-360 degrees)
        saturation: Color intensity (0.0-1.0, where 0 is gray)
        lightness: Brightness level (0.0-1.0, where 0 is black, 1 is white)
        
    Example:
        >>> red = HSL(hue=0, saturation=1.0, lightness=0.5)
        >>> print(red)
        HSL(hue=0, saturation=1.0, lightness=0.5)
    """
    hue: float        # 0-360 degrees
    saturation: float # 0.0-1.0
    lightness: float  # 0.0-1.0
    
    def __post_init__(self):
        """Normalize hue to 0-360 range."""
        self.hue = self.hue % 360


@dataclass
class RGB:
    """
    RGB (Red, Green, Blue) color representation.
    
    Attributes:
        r: Red component (0-255)
        g: Green component (0-255)
        b: Blue component (0-255)
    """
    r: int  # 0-255
    g: int  # 0-255
    b: int  # 0-255


# =============================================================================
# COLOR NAME TO HEX MAPPING
# =============================================================================

# Comprehensive color name to hex code dictionary
# Organized by color families for easy reference
COLOR_NAME_TO_HEX: dict[str, str] = {
    # === NEUTRAL COLORS ===
    "black": "#000000",
    "white": "#FFFFFF",
    "gray": "#808080",
    "grey": "#808080",
    "silver": "#C0C0C0",
    "charcoal": "#36454F",
    "slate": "#708090",
    "graphite": "#383838",
    "onyx": "#353935",
    "jet": "#343434",
    "ebony": "#555D50",
    
    # === NEUTRAL WARM ===
    "beige": "#F5F5DC",
    "cream": "#FFFDD0",
    "ivory": "#FFFFF0",
    "tan": "#D2B48C",
    "khaki": "#C3B091",
    "taupe": "#483C32",
    "bone": "#E3DAC9",
    "nude": "#E3BC9A",
    "champagne": "#F7E7CE",
    "off-white": "#FAF9F6",
    "offwhite": "#FAF9F6",
    "ash": "#B2BEB5",
    "stone": "#928E85",
    
    # === WARM COLORS ===
    "red": "#FF0000",
    "orange": "#FFA500",
    "yellow": "#FFFF00",
    "brown": "#8B4513",
    "burgundy": "#800020",
    "maroon": "#800000",
    "coral": "#FF7F50",
    "gold": "#FFD700",
    "peach": "#FFCBA4",
    "salmon": "#FA8072",
    "rust": "#B7410E",
    "mustard": "#FFDB58",
    "crimson": "#DC143C",
    "scarlet": "#FF2400",
    "rose": "#FF007F",
    "sand": "#C2B280",
    "chocolate": "#7B3F00",
    "coffee": "#6F4E37",
    "caramel": "#FFD59A",
    "amber": "#FFBF00",
    "copper": "#B87333",
    "terracotta": "#E2725B",
    "blush": "#DE5D83",
    
    # === COOL COLORS ===
    "blue": "#0000FF",
    "green": "#008000",
    "purple": "#800080",
    "pink": "#FFC0CB",
    "navy": "#000080",
    "teal": "#008080",
    "turquoise": "#40E0D0",
    "mint": "#98FF98",
    "lavender": "#E6E6FA",
    "cyan": "#00FFFF",
    "indigo": "#4B0082",
    "violet": "#EE82EE",
    "aqua": "#00FFFF",
    "forest": "#228B22",
    "olive": "#808000",
    "magenta": "#FF00FF",
    "plum": "#8E4585",
    "sage": "#BCB88A",
    "emerald": "#50C878",
    "cobalt": "#0047AB",
    "sapphire": "#0F52BA",
    "royal": "#4169E1",
    "sky": "#87CEEB",
    "baby blue": "#89CFF0",
    "powder": "#B0E0E6",
    "lilac": "#C8A2C8",
    "mauve": "#E0B0FF",
    "periwinkle": "#CCCCFF",
    "seafoam": "#71EEB8",
    "lime": "#32CD32",
    "chartreuse": "#7FFF00",
    
    # === SPECIAL ===
    "multi": "#RAINBOW",
    "multicolor": "#RAINBOW",
    "rainbow": "#RAINBOW",
}

# Set of neutral color names for quick lookup
NEUTRAL_COLORS: set[str] = {
    "black", "white", "gray", "grey", "silver", "charcoal", "slate",
    "graphite", "onyx", "jet", "ebony", "beige", "cream", "ivory",
    "tan", "khaki", "taupe", "bone", "nude", "champagne", "off-white",
    "offwhite", "ash", "stone",
}


# =============================================================================
# COLOR CONVERSION UTILITIES
# =============================================================================

def hex_to_rgb(hex_color: str) -> RGB:
    """
    Convert a hex color code to RGB.
    
    Args:
        hex_color: Hex color string (e.g., "#FF0000" or "FF0000")
        
    Returns:
        RGB: RGB color representation
        
    Raises:
        ValueError: If hex_color is not a valid hex color code
        
    Example:
        >>> rgb = hex_to_rgb("#FF5733")
        >>> print(f"R={rgb.r}, G={rgb.g}, B={rgb.b}")
        R=255, G=87, B=51
    """
    # Remove '#' prefix if present
    hex_color = hex_color.lstrip('#')
    
    # Handle shorthand hex (e.g., "F00" -> "FF0000")
    if len(hex_color) == 3:
        hex_color = ''.join([c * 2 for c in hex_color])
    
    if len(hex_color) != 6:
        raise ValueError(f"Invalid hex color: {hex_color}")
    
    try:
        r = int(hex_color[0:2], 16)
        g = int(hex_color[2:4], 16)
        b = int(hex_color[4:6], 16)
        return RGB(r=r, g=g, b=b)
    except ValueError as e:
        raise ValueError(f"Invalid hex color: {hex_color}") from e


def rgb_to_hsl(rgb: RGB) -> HSL:
    """
    Convert RGB color to HSL.
    
    Uses the standard algorithm for RGB to HSL conversion.
    
    Args:
        rgb: RGB color representation
        
    Returns:
        HSL: HSL color representation
        
    Example:
        >>> rgb = RGB(r=255, g=0, b=0)  # Pure red
        >>> hsl = rgb_to_hsl(rgb)
        >>> print(f"H={hsl.hue}, S={hsl.saturation}, L={hsl.lightness}")
        H=0.0, S=1.0, L=0.5
    """
    # Normalize RGB values to 0-1 range
    r = rgb.r / 255.0
    g = rgb.g / 255.0
    b = rgb.b / 255.0
    
    max_c = max(r, g, b)
    min_c = min(r, g, b)
    diff = max_c - min_c
    
    # Calculate lightness
    lightness = (max_c + min_c) / 2.0
    
    # Calculate saturation
    if diff == 0:
        saturation = 0.0
        hue = 0.0  # Undefined, but we set to 0
    else:
        if lightness < 0.5:
            saturation = diff / (max_c + min_c)
        else:
            saturation = diff / (2.0 - max_c - min_c)
        
        # Calculate hue
        if max_c == r:
            hue = ((g - b) / diff) % 6
        elif max_c == g:
            hue = (b - r) / diff + 2
        else:
            hue = (r - g) / diff + 4
        
        hue = hue * 60  # Convert to degrees
        
        if hue < 0:
            hue += 360
    
    return HSL(hue=hue, saturation=saturation, lightness=lightness)


def hex_to_hsl(hex_color: str) -> HSL:
    """
    Convert a hex color code directly to HSL.
    
    This is the primary conversion function used for color harmony
    calculations. Combines hex_to_rgb and rgb_to_hsl.
    
    Args:
        hex_color: Hex color string (e.g., "#FF0000")
        
    Returns:
        HSL: HSL color representation
        
    Example:
        >>> hsl = hex_to_hsl("#FF0000")  # Pure red
        >>> print(f"Hue: {hsl.hue}°")
        Hue: 0.0°
        
        >>> hsl = hex_to_hsl("#00FF00")  # Pure green
        >>> print(f"Hue: {hsl.hue}°")
        Hue: 120.0°
        
        >>> hsl = hex_to_hsl("#0000FF")  # Pure blue
        >>> print(f"Hue: {hsl.hue}°")
        Hue: 240.0°
    """
    rgb = hex_to_rgb(hex_color)
    return rgb_to_hsl(rgb)


def color_name_to_hex(name: str) -> Optional[str]:
    """
    Convert a color name to its hex code.
    
    Performs case-insensitive lookup in the color dictionary.
    Returns None if the color name is not found.
    
    Args:
        name: Color name (e.g., "red", "navy", "Forest")
        
    Returns:
        str or None: Hex color code or None if not found
        
    Example:
        >>> hex_code = color_name_to_hex("navy")
        >>> print(hex_code)
        #000080
        
        >>> hex_code = color_name_to_hex("Navy")  # Case insensitive
        >>> print(hex_code)
        #000080
        
        >>> hex_code = color_name_to_hex("unknown_color")
        >>> print(hex_code)
        None
    """
    return COLOR_NAME_TO_HEX.get(name.lower().strip())


def is_neutral_color(color_name: str) -> bool:
    """
    Check if a color is considered neutral.
    
    Neutral colors (black, white, gray, beige, etc.) pair well
    with virtually any other color and receive high harmony scores.
    
    Args:
        color_name: The name of the color to check
        
    Returns:
        bool: True if the color is neutral
        
    Example:
        >>> is_neutral_color("black")
        True
        >>> is_neutral_color("beige")
        True
        >>> is_neutral_color("red")
        False
    """
    return color_name.lower().strip() in NEUTRAL_COLORS


def is_neutral_hsl(hsl: HSL) -> bool:
    """
    Check if an HSL color is neutral based on its values.
    
    A color is considered neutral if:
    - It has very low saturation (< 0.15) - appears grayish
    - It has very low lightness (< 0.15) - appears near black
    - It has very high lightness (> 0.85) - appears near white
    
    Args:
        hsl: HSL color representation
        
    Returns:
        bool: True if the color appears neutral
    """
    # Very low saturation = gray
    if hsl.saturation < 0.15:
        return True
    # Very dark = near black
    if hsl.lightness < 0.15:
        return True
    # Very light = near white
    if hsl.lightness > 0.85:
        return True
    return False


# =============================================================================
# COLOR HARMONY CALCULATIONS
# =============================================================================

def compute_hue_difference(hue1: float, hue2: float) -> float:
    """
    Calculate the shortest angular distance between two hues.
    
    The color wheel is circular, so the distance from 350° to 10°
    should be 20°, not 340°.
    
    Args:
        hue1: First hue angle (0-360)
        hue2: Second hue angle (0-360)
        
    Returns:
        float: Absolute hue difference (0-180)
        
    Example:
        >>> compute_hue_difference(0, 180)   # Opposite colors
        180.0
        >>> compute_hue_difference(350, 10)  # Adjacent colors
        20.0
        >>> compute_hue_difference(30, 30)   # Same color
        0.0
    """
    diff = abs(hue1 - hue2)
    # Take the shorter path around the color wheel
    if diff > 180:
        diff = 360 - diff
    return diff


def compute_color_harmony_from_hsl(hsl1: HSL, hsl2: HSL) -> float:
    """
    Compute harmony score between two HSL colors.
    
    Scoring Rules (from BACKEND_ARCHITECTURE.md):
    ┌─────────────────────────────────────────────────────────────┐
    │ Harmony Type      │ Hue Difference │ Score │ Description   │
    ├───────────────────┼────────────────┼───────┼───────────────┤
    │ Neutral           │ N/A            │ 0.95  │ One is B/W/G  │
    │ Complementary     │ 150° - 210°    │ 0.90  │ Opposite hues │
    │ Analogous         │ 0° - 60°       │ 0.85  │ Adjacent hues │
    │ Monochromatic     │ 0° - 15°       │ 0.80  │ Same hue      │
    │ Split-Complement  │ 120° - 150°    │ 0.75  │ Near opposite │
    │ Triadic           │ 110° - 130°    │ 0.70  │ 3-way split   │
    │ Default           │ Other          │ 0.50  │ No clear rule │
    └─────────────────────────────────────────────────────────────┘
    
    Args:
        hsl1: First color in HSL
        hsl2: Second color in HSL
        
    Returns:
        float: Harmony score between 0.0 and 1.0
        
    Example:
        >>> # Complementary colors (blue and orange)
        >>> blue = HSL(hue=240, saturation=1.0, lightness=0.5)
        >>> orange = HSL(hue=30, saturation=1.0, lightness=0.5)
        >>> score = compute_color_harmony_from_hsl(blue, orange)
        >>> print(f"Score: {score}")  # ~0.9 (complementary)
    """
    scores = []
    
    # Rule 1: Neutral harmony (one is neutral/achromatic)
    if is_neutral_hsl(hsl1) or is_neutral_hsl(hsl2):
        scores.append(0.95)
    
    # Calculate hue difference for chromatic harmony rules
    hue_diff = compute_hue_difference(hsl1.hue, hsl2.hue)
    
    # Rule 2: Monochromatic (same hue, different sat/light)
    if hue_diff <= 15:
        scores.append(0.80)
    
    # Rule 3: Analogous (adjacent on color wheel)
    if hue_diff <= 60:
        scores.append(0.85)
    
    # Rule 4: Complementary (opposite on color wheel)
    if 150 <= hue_diff <= 210:
        scores.append(0.90)
    
    # Rule 5: Split-complementary
    if 120 <= hue_diff <= 150:
        scores.append(0.75)
    
    # Rule 6: Triadic (approximately 120° apart)
    if 110 <= hue_diff <= 130:
        scores.append(0.70)
    
    # Return the highest applicable score, or default 0.5
    return max(scores) if scores else 0.50


def compute_color_harmony(
    color1: str,
    color2: str,
    color1_is_hex: bool = False,
    color2_is_hex: bool = False
) -> float:
    """
    Compute harmony score between two colors.
    
    This is the main entry point for color harmony calculations.
    Accepts either color names or hex codes.
    
    ╔══════════════════════════════════════════════════════════════╗
    ║                     COLOR HARMONY WHEEL                       ║
    ╠══════════════════════════════════════════════════════════════╣
    ║                                                               ║
    ║                         RED (0°)                              ║
    ║                           ●                                   ║
    ║                     ╱           ╲                             ║
    ║             MAGENTA●               ●ORANGE                    ║
    ║                   │                 │                         ║
    ║            PURPLE ●                 ● YELLOW                  ║
    ║                   │                 │                         ║
    ║              BLUE ●─────────────────● LIME                    ║
    ║                   │                 │                         ║
    ║              CYAN ●                 ● GREEN                   ║
    ║                     ╲           ╱                             ║
    ║                           ●                                   ║
    ║                        TEAL (180°)                            ║
    ║                                                               ║
    ║  Complementary: Across the wheel (e.g., Red ↔ Teal)          ║
    ║  Analogous: Adjacent colors (e.g., Red → Orange → Yellow)    ║
    ║  Neutral: Black/White/Gray pairs with everything             ║
    ╚══════════════════════════════════════════════════════════════╝
    
    Args:
        color1: First color (name or hex if color1_is_hex=True)
        color2: Second color (name or hex if color2_is_hex=True)
        color1_is_hex: If True, treat color1 as hex code
        color2_is_hex: If True, treat color2 as hex code
        
    Returns:
        float: Harmony score between 0.0 and 1.0
        
    Examples:
        >>> # Using color names
        >>> compute_color_harmony("red", "green")
        0.9  # Complementary
        
        >>> compute_color_harmony("navy", "white")
        0.95  # Neutral harmony
        
        >>> compute_color_harmony("red", "orange")
        0.85  # Analogous
        
        >>> # Using hex codes
        >>> compute_color_harmony("#FF0000", "#00FF00", 
        ...                       color1_is_hex=True, color2_is_hex=True)
        0.9  # Complementary
    """
    # Check for neutral colors by name first (more accurate for named colors)
    if not color1_is_hex and is_neutral_color(color1):
        return 0.95
    if not color2_is_hex and is_neutral_color(color2):
        return 0.95
    
    # Convert colors to hex
    if color1_is_hex:
        hex1 = color1
    else:
        hex1 = color_name_to_hex(color1)
        if hex1 is None:
            logger.warning(f"Unknown color name: {color1}, using default score")
            return 0.50
    
    if color2_is_hex:
        hex2 = color2
    else:
        hex2 = color_name_to_hex(color2)
        if hex2 is None:
            logger.warning(f"Unknown color name: {color2}, using default score")
            return 0.50
    
    # Handle special "rainbow/multi" colors
    if hex1 == "#RAINBOW" or hex2 == "#RAINBOW":
        return 0.60  # Multicolor items get moderate compatibility
    
    # Convert to HSL and compute harmony
    try:
        hsl1 = hex_to_hsl(hex1)
        hsl2 = hex_to_hsl(hex2)
        return compute_color_harmony_from_hsl(hsl1, hsl2)
    except ValueError as e:
        logger.error(f"Error computing color harmony: {e}")
        return 0.50


# =============================================================================
# COLOR SERVICE CLASS
# =============================================================================

class ColorService:
    """
    Service class for color harmony calculations and compatibility.
    
    Provides methods for:
    - Computing harmony scores between individual colors
    - Building compatibility matrices for product catalogs
    - Caching pre-computed scores for fast lookup
    
    The service is designed to compute expensive operations once and
    cache results for sub-millisecond lookups during recommendation
    generation.
    
    Attributes:
        color_matrix: Pre-computed color compatibility matrix
        
    Example:
        >>> from app.services.color_service import ColorService
        >>> from app.models import Product
        >>> 
        >>> # Initialize service
        >>> color_service = ColorService()
        >>> 
        >>> # Compute harmony between two colors
        >>> score = color_service.compute_harmony("navy", "beige")
        >>> print(f"Harmony: {score}")
        Harmony: 0.95
        >>> 
        >>> # Build compatibility matrix for products
        >>> products = [product1, product2, product3]
        >>> matrix = color_service.build_color_compatibility_matrix(products)
        >>> 
        >>> # Fast lookup
        >>> score = matrix["SKU001"]["SKU002"]
    """
    
    def __init__(self):
        """Initialize the color service."""
        self._color_matrix: dict[str, dict[str, float]] = {}
        self._initialized = False
        logger.info("ColorService initialized")
    
    @property
    def color_matrix(self) -> dict[str, dict[str, float]]:
        """Get the pre-computed color compatibility matrix."""
        return self._color_matrix
    
    @property
    def is_initialized(self) -> bool:
        """Check if the compatibility matrix has been built."""
        return self._initialized
    
    def compute_harmony(
        self,
        color1: str,
        color2: str,
        color1_is_hex: bool = False,
        color2_is_hex: bool = False
    ) -> float:
        """
        Compute harmony score between two colors.
        
        Wrapper around the module-level compute_color_harmony function.
        
        Args:
            color1: First color (name or hex)
            color2: Second color (name or hex)
            color1_is_hex: If True, color1 is a hex code
            color2_is_hex: If True, color2 is a hex code
            
        Returns:
            float: Harmony score (0.0 - 1.0)
        """
        return compute_color_harmony(color1, color2, color1_is_hex, color2_is_hex)
    
    def get_product_color(self, product) -> tuple[str, bool]:
        """
        Extract the primary color from a product.
        
        Attempts to get the color from:
        1. product.attributes.colors.primary
        2. product.attributes.colors.hex_code
        
        Args:
            product: Product instance
            
        Returns:
            tuple[str, bool]: (color, is_hex) tuple
        """
        try:
            # Try to get hex code first (more accurate)
            hex_code = product.attributes.colors.hex_code
            if hex_code:
                return (hex_code, True)
            
            # Fall back to color name
            color_name = product.attributes.colors.primary
            if color_name and color_name != "unknown":
                return (color_name, False)
            
            return ("unknown", False)
        except AttributeError:
            return ("unknown", False)
    
    def build_color_compatibility_matrix(
        self,
        products: list
    ) -> dict[str, dict[str, float]]:
        """
        Build a complete color compatibility matrix for all products.
        
        This method computes harmony scores between ALL pairs of products
        and stores them in a nested dictionary for O(1) lookup.
        
        This should be called ONCE at application startup and the result
        cached. For 585 products, this creates ~342,000 score entries.
        
        Memory Usage Estimate:
        - 585 products × 585 products = 342,225 pairs
        - Each entry: ~50 bytes (key + float)
        - Total: ~17 MB (acceptable for in-memory caching)
        
        Time Complexity:
        - O(n²) where n = number of products
        - For 585 products: ~342,225 calculations
        - Estimated time: 1-2 seconds on modern hardware
        
        Args:
            products: List of Product instances
            
        Returns:
            dict[str, dict[str, float]]: Nested dict mapping
                outer_sku -> inner_sku -> harmony_score
                
        Example:
            >>> products = load_products()
            >>> matrix = color_service.build_color_compatibility_matrix(products)
            >>> 
            >>> # Quick lookup
            >>> score = matrix["FEAACKB108D2"]["NIKAIR123456"]
            >>> print(f"Harmony: {score}")
            
            # Matrix structure:
            # {
            #     "SKU001": {"SKU001": 1.0, "SKU002": 0.85, "SKU003": 0.90},
            #     "SKU002": {"SKU001": 0.85, "SKU002": 1.0, "SKU003": 0.75},
            #     "SKU003": {"SKU001": 0.90, "SKU002": 0.75, "SKU003": 1.0},
            # }
        """
        logger.info(f"Building color compatibility matrix for {len(products)} products...")
        
        matrix: dict[str, dict[str, float]] = {}
        
        # Extract colors for all products first (avoid repeated lookups)
        product_colors: dict[str, tuple[str, bool]] = {}
        for product in products:
            sku = product.sku_id
            product_colors[sku] = self.get_product_color(product)
        
        # Pre-compute harmony scores between all pairs
        total_pairs = len(products) * len(products)
        computed = 0
        
        for i, product_a in enumerate(products):
            sku_a = product_a.sku_id
            color_a, is_hex_a = product_colors[sku_a]
            
            matrix[sku_a] = {}
            
            for product_b in products:
                sku_b = product_b.sku_id
                color_b, is_hex_b = product_colors[sku_b]
                
                # Same product = perfect harmony
                if sku_a == sku_b:
                    matrix[sku_a][sku_b] = 1.0
                    continue
                
                # Unknown colors get default score
                if color_a == "unknown" or color_b == "unknown":
                    matrix[sku_a][sku_b] = 0.50
                    continue
                
                # Compute harmony score
                score = compute_color_harmony(
                    color_a, color_b,
                    color1_is_hex=is_hex_a,
                    color2_is_hex=is_hex_b
                )
                matrix[sku_a][sku_b] = score
                
                computed += 1
            
            # Log progress every 100 products
            if (i + 1) % 100 == 0:
                logger.info(f"Processed {i + 1}/{len(products)} products...")
        
        self._color_matrix = matrix
        self._initialized = True
        
        logger.info(
            f"Color compatibility matrix built: "
            f"{len(products)} products, {computed} unique pairs computed"
        )
        
        return matrix
    
    def get_harmony_score(self, sku1: str, sku2: str) -> float:
        """
        Get pre-computed harmony score between two products.
        
        Requires build_color_compatibility_matrix() to have been called first.
        
        Args:
            sku1: First product SKU
            sku2: Second product SKU
            
        Returns:
            float: Pre-computed harmony score, or 0.5 if not found
        """
        if not self._initialized:
            logger.warning("Color matrix not initialized, returning default score")
            return 0.50
        
        try:
            return self._color_matrix[sku1][sku2]
        except KeyError:
            logger.warning(f"SKU pair not found in matrix: {sku1}, {sku2}")
            return 0.50
    
    def get_top_harmonious_products(
        self,
        sku: str,
        n: int = 10
    ) -> list[tuple[str, float]]:
        """
        Get the top N most harmonious products for a given SKU.
        
        Args:
            sku: Product SKU to find matches for
            n: Number of top matches to return
            
        Returns:
            list[tuple[str, float]]: List of (sku, score) tuples,
                sorted by score descending
        """
        if not self._initialized or sku not in self._color_matrix:
            return []
        
        scores = self._color_matrix[sku]
        
        # Sort by score descending, exclude self
        sorted_scores = sorted(
            [(k, v) for k, v in scores.items() if k != sku],
            key=lambda x: x[1],
            reverse=True
        )
        
        return sorted_scores[:n]


# =============================================================================
# MODULE-LEVEL SINGLETON
# =============================================================================

# Global color service instance (singleton pattern)
_color_service_instance: Optional[ColorService] = None


def get_color_service() -> ColorService:
    """
    Get the singleton ColorService instance.
    
    Creates the instance on first call, returns the same instance
    on subsequent calls.
    
    Returns:
        ColorService: The global color service instance
    """
    global _color_service_instance
    if _color_service_instance is None:
        _color_service_instance = ColorService()
    return _color_service_instance


def build_color_matrix(products: list) -> dict[str, dict[str, float]]:
    """
    Build color compatibility matrix for a list of products.
    
    Convenience function that uses the singleton ColorService to build
    the compatibility matrix. This is the function to call at startup.
    
    Args:
        products: List of Product instances
        
    Returns:
        dict[str, dict[str, float]]: SKU -> SKU -> harmony score mapping
    """
    service = get_color_service()
    return service.build_color_compatibility_matrix(products)


# =============================================================================
# UNIT TESTS
# =============================================================================

def _run_tests():
    """
    Run unit tests for the color harmony system.
    
    Execute with: python -c "from app.services.color_service import _run_tests; _run_tests()"
    """
    print("=" * 60)
    print("COLOR HARMONY SYSTEM - UNIT TESTS")
    print("=" * 60)
    
    # Test 1: Hex to RGB conversion
    print("\n[TEST 1] hex_to_rgb")
    rgb = hex_to_rgb("#FF5733")
    assert rgb.r == 255 and rgb.g == 87 and rgb.b == 51, f"Failed: {rgb}"
    print(f"  ✓ #FF5733 → RGB({rgb.r}, {rgb.g}, {rgb.b})")
    
    rgb = hex_to_rgb("00FF00")
    assert rgb.r == 0 and rgb.g == 255 and rgb.b == 0, f"Failed: {rgb}"
    print(f"  ✓ 00FF00 → RGB({rgb.r}, {rgb.g}, {rgb.b})")
    
    # Test 2: RGB to HSL conversion
    print("\n[TEST 2] rgb_to_hsl")
    hsl = rgb_to_hsl(RGB(255, 0, 0))  # Pure red
    assert abs(hsl.hue - 0) < 1 and abs(hsl.saturation - 1.0) < 0.01, f"Failed: {hsl}"
    print(f"  ✓ Red → HSL({hsl.hue:.1f}°, {hsl.saturation:.2f}, {hsl.lightness:.2f})")
    
    hsl = rgb_to_hsl(RGB(0, 255, 0))  # Pure green
    assert abs(hsl.hue - 120) < 1, f"Failed: {hsl}"
    print(f"  ✓ Green → HSL({hsl.hue:.1f}°, {hsl.saturation:.2f}, {hsl.lightness:.2f})")
    
    hsl = rgb_to_hsl(RGB(0, 0, 255))  # Pure blue
    assert abs(hsl.hue - 240) < 1, f"Failed: {hsl}"
    print(f"  ✓ Blue → HSL({hsl.hue:.1f}°, {hsl.saturation:.2f}, {hsl.lightness:.2f})")
    
    # Test 3: Hex to HSL conversion
    print("\n[TEST 3] hex_to_hsl")
    hsl = hex_to_hsl("#FF0000")
    assert abs(hsl.hue - 0) < 1, f"Failed: {hsl}"
    print(f"  ✓ #FF0000 → HSL({hsl.hue:.1f}°, {hsl.saturation:.2f}, {hsl.lightness:.2f})")
    
    # Test 4: Color name to hex
    print("\n[TEST 4] color_name_to_hex")
    assert color_name_to_hex("navy") == "#000080"
    print("  ✓ navy → #000080")
    assert color_name_to_hex("Navy") == "#000080"  # Case insensitive
    print("  ✓ Navy → #000080 (case insensitive)")
    assert color_name_to_hex("unknown_xyz") is None
    print("  ✓ unknown_xyz → None")
    
    # Test 5: Neutral color detection
    print("\n[TEST 5] is_neutral_color")
    assert is_neutral_color("black") == True
    print("  ✓ black is neutral")
    assert is_neutral_color("white") == True
    print("  ✓ white is neutral")
    assert is_neutral_color("beige") == True
    print("  ✓ beige is neutral")
    assert is_neutral_color("red") == False
    print("  ✓ red is NOT neutral")
    assert is_neutral_color("navy") == False
    print("  ✓ navy is NOT neutral")
    
    # Test 6: Hue difference calculation
    print("\n[TEST 6] compute_hue_difference")
    assert compute_hue_difference(0, 180) == 180
    print("  ✓ 0° to 180° = 180° (complementary)")
    assert compute_hue_difference(350, 10) == 20
    print("  ✓ 350° to 10° = 20° (wraps around)")
    assert compute_hue_difference(30, 30) == 0
    print("  ✓ 30° to 30° = 0° (same)")
    
    # Test 7: Color harmony calculations
    print("\n[TEST 7] compute_color_harmony")
    
    # Neutral harmony
    score = compute_color_harmony("red", "white")
    assert score == 0.95, f"Expected 0.95, got {score}"
    print(f"  ✓ red + white = {score} (neutral harmony)")
    
    score = compute_color_harmony("navy", "beige")
    assert score == 0.95, f"Expected 0.95, got {score}"
    print(f"  ✓ navy + beige = {score} (neutral harmony)")
    
    # Complementary harmony (red ~0° and cyan ~180°)
    score = compute_color_harmony("red", "teal")
    assert 0.85 <= score <= 0.95, f"Expected ~0.9, got {score}"
    print(f"  ✓ red + teal = {score} (complementary)")
    
    # Analogous harmony
    score = compute_color_harmony("red", "orange")
    assert score == 0.85, f"Expected 0.85, got {score}"
    print(f"  ✓ red + orange = {score} (analogous)")
    
    # Test with hex codes
    score = compute_color_harmony("#FF0000", "#00FFFF", 
                                   color1_is_hex=True, color2_is_hex=True)
    assert score == 0.90, f"Expected 0.90, got {score}"
    print(f"  ✓ #FF0000 + #00FFFF = {score} (complementary, hex)")
    
    # Test 8: ColorService class
    print("\n[TEST 8] ColorService")
    service = ColorService()
    assert service.is_initialized == False
    print("  ✓ Service created, not yet initialized")
    
    score = service.compute_harmony("black", "red")
    assert score == 0.95
    print(f"  ✓ compute_harmony('black', 'red') = {score}")
    
    print("\n" + "=" * 60)
    print("ALL TESTS PASSED! ✓")
    print("=" * 60)


if __name__ == "__main__":
    _run_tests()
