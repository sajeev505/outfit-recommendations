"""
Enums for the Outfit Recommendation System.

This module defines all enumerated types used throughout the recommendation engine,
including product categories, color families, style types, seasons, and price ranges.
These enums provide type safety and consistent categorization across the system.
"""

from enum import Enum


class ProductCategory(str, Enum):
    """
    Categories of products in the outfit recommendation system.
    
    Each category represents a distinct component type that can be part of an outfit.
    Using str as base class allows JSON serialization and comparison with string values.
    
    Attributes:
        TOP: Upper body garments (shirts, hoodies, jackets, sweaters, etc.)
        BOTTOM: Lower body garments (pants, jeans, shorts, skirts, etc.)
        FOOTWEAR: Shoes and foot-related items (sneakers, boots, sandals, etc.)
        ACCESSORY: Supplementary items (watches, bags, jewelry, socks, etc.)
    """
    TOP = "TOP"
    BOTTOM = "BOTTOM"
    FOOTWEAR = "FOOTWEAR"
    ACCESSORY = "ACCESSORY"


class ColorFamily(str, Enum):
    """
    Color family classifications based on color theory.
    
    Colors are grouped into families to simplify color harmony calculations
    and outfit matching. This classification aids in determining which colors
    work well together.
    
    Attributes:
        WARM: Colors with red, orange, or yellow undertones (red, orange, brown, gold, etc.)
        COOL: Colors with blue, green, or purple undertones (blue, green, purple, teal, etc.)
        NEUTRAL: Colors without strong warm or cool undertones (black, white, gray, beige, etc.)
        UNKNOWN: Fallback for colors that cannot be classified
    """
    WARM = "warm"
    COOL = "cool"
    NEUTRAL = "neutral"
    UNKNOWN = "unknown"


class StyleType(str, Enum):
    """
    Fashion style categories for products and outfits.
    
    Style types help match products that share aesthetic coherence.
    Products can have multiple style tags, and compatibility is determined
    by style overlap and compatibility matrices.
    
    Attributes:
        CASUAL: Everyday, relaxed, comfortable wear
        FORMAL: Business, elegant, professional attire
        STREETWEAR: Urban, hip-hop inspired, bold statement pieces
        ATHLETIC: Sports, fitness, activewear
        VINTAGE: Retro, classic, throwback styles
        LUXURY: Premium, designer, high-end fashion
        MINIMALIST: Clean, simple, understated designs
        BOHEMIAN: Boho, hippie, free-spirit aesthetics
        PREPPY: Collegiate, ivy league, classic American
        GRUNGE: Punk, rock, edgy, alternative styles
    """
    CASUAL = "casual"
    FORMAL = "formal"
    STREETWEAR = "streetwear"
    ATHLETIC = "athletic"
    VINTAGE = "vintage"
    LUXURY = "luxury"
    MINIMALIST = "minimalist"
    BOHEMIAN = "bohemian"
    PREPPY = "preppy"
    GRUNGE = "grunge"


class Season(str, Enum):
    """
    Seasonal appropriateness for products.
    
    Indicates when a product is most suitable to wear based on
    weather conditions and seasonal fashion trends.
    
    Attributes:
        SPRING: Suitable for spring weather (light layers)
        SUMMER: Suitable for hot weather (breathable, lightweight)
        FALL: Suitable for autumn weather (medium layers)
        WINTER: Suitable for cold weather (warm, insulated)
        ALL_SEASON: Versatile items suitable year-round
    """
    SPRING = "spring"
    SUMMER = "summer"
    FALL = "fall"
    WINTER = "winter"
    ALL_SEASON = "all_season"


class Occasion(str, Enum):
    """
    Occasions or settings where products are appropriate.
    
    Helps match outfit recommendations to specific events or contexts.
    
    Attributes:
        CASUAL: Everyday, informal settings
        SEMI_FORMAL: Smart casual, business casual events
        FORMAL: Business meetings, formal events
        PARTY: Night out, celebrations, social events
        WORKOUT: Gym, sports, exercise
        OUTDOOR: Hiking, camping, outdoor activities
        WORK: Office, professional environments
        DATE: Romantic outings, dinner dates
    """
    CASUAL = "casual"
    SEMI_FORMAL = "semi-formal"
    FORMAL = "formal"
    PARTY = "party"
    WORKOUT = "workout"
    OUTDOOR = "outdoor"
    WORK = "work"
    DATE = "date"


class PriceRange(str, Enum):
    """
    Price tier classifications for products.
    
    Categorizes products into price brackets to enable budget-aligned
    outfit recommendations. Thresholds are in INR (Indian Rupees).
    
    Price Thresholds:
        - BUDGET: < ₹2,000
        - MID: ₹2,000 - ₹5,000
        - PREMIUM: ₹5,000 - ₹10,000
        - LUXURY: > ₹10,000
    
    Attributes:
        BUDGET: Affordable, value-focused products
        MID: Mid-range, balanced price-quality products
        PREMIUM: Higher-end, quality-focused products
        LUXURY: Top-tier, designer, exclusive products
    """
    BUDGET = "budget"
    MID = "mid"
    PREMIUM = "premium"
    LUXURY = "luxury"
    
    @classmethod
    def from_price(cls, price: float) -> "PriceRange":
        """
        Determine the price range category based on the actual price.
        
        Args:
            price: The product price in INR
            
        Returns:
            PriceRange: The corresponding price range enum value
            
        Examples:
            >>> PriceRange.from_price(1500)
            PriceRange.BUDGET
            >>> PriceRange.from_price(3500)
            PriceRange.MID
            >>> PriceRange.from_price(7000)
            PriceRange.PREMIUM
            >>> PriceRange.from_price(15000)
            PriceRange.LUXURY
        """
        if price < 2000:
            return cls.BUDGET
        elif price < 5000:
            return cls.MID
        elif price < 10000:
            return cls.PREMIUM
        else:
            return cls.LUXURY


# Sub-category to ProductCategory mapping
# This maps sub_category values from the product data to their parent category
SUBCATEGORY_TO_CATEGORY: dict[str, ProductCategory] = {
    # TOP sub-categories
    "hoodie": ProductCategory.TOP,
    "t shirt": ProductCategory.TOP,
    "sweater": ProductCategory.TOP,
    "sweatshirt": ProductCategory.TOP,
    "jacket": ProductCategory.TOP,
    "jackets": ProductCategory.TOP,
    "tank top": ProductCategory.TOP,
    "polo shirt": ProductCategory.TOP,
    "shirts": ProductCategory.TOP,
    "shirt": ProductCategory.TOP,
    "weatherproof clothing": ProductCategory.TOP,
    "co-ord set": ProductCategory.TOP,
    "wearable items": ProductCategory.TOP,
    "tops": ProductCategory.TOP,
    "apparel": ProductCategory.TOP,
    "outerwear": ProductCategory.TOP,
    "clothing set": ProductCategory.TOP,
    
    # BOTTOM sub-categories
    "dress": ProductCategory.BOTTOM,
    "pants": ProductCategory.BOTTOM,
    "jeans": ProductCategory.BOTTOM,
    "shorts": ProductCategory.BOTTOM,
    "skirt": ProductCategory.BOTTOM,
    "trousers": ProductCategory.BOTTOM,
    "leggings": ProductCategory.BOTTOM,
    "one-piece": ProductCategory.BOTTOM,
    
    # FOOTWEAR sub-categories
    "sneakers": ProductCategory.FOOTWEAR,
    "running shoes": ProductCategory.FOOTWEAR,
    "slides": ProductCategory.FOOTWEAR,
    "clogs": ProductCategory.FOOTWEAR,
    "hiking shoes": ProductCategory.FOOTWEAR,
    "oxfords": ProductCategory.FOOTWEAR,
    "boots": ProductCategory.FOOTWEAR,
    "loafers": ProductCategory.FOOTWEAR,
    "slippers": ProductCategory.FOOTWEAR,
    "shoe laces": ProductCategory.FOOTWEAR,
    "shoe trees": ProductCategory.FOOTWEAR,
    "sneaker care": ProductCategory.FOOTWEAR,
    "shoe racks & organizers": ProductCategory.FOOTWEAR,
    "casual footwear": ProductCategory.FOOTWEAR,
    "performance footwear": ProductCategory.FOOTWEAR,
    "shoes": ProductCategory.FOOTWEAR,
    "sandals": ProductCategory.FOOTWEAR,
    "daily footwear": ProductCategory.FOOTWEAR,
    "formal footwear": ProductCategory.FOOTWEAR,
    "footwear accessories": ProductCategory.FOOTWEAR,
    
    # ACCESSORY sub-categories
    "bracelets": ProductCategory.ACCESSORY,
    "rings": ProductCategory.ACCESSORY,
    "necklaces & pendants": ProductCategory.ACCESSORY,
    "earrings": ProductCategory.ACCESSORY,
    "pendant": ProductCategory.ACCESSORY,
    "chains": ProductCategory.ACCESSORY,
    "analog watches": ProductCategory.ACCESSORY,
    "digital watches": ProductCategory.ACCESSORY,
    "quartz watches": ProductCategory.ACCESSORY,
    "mechanical watches": ProductCategory.ACCESSORY,
    "fitness trackers": ProductCategory.ACCESSORY,
    "sunglasses": ProductCategory.ACCESSORY,
    "protective eyewear": ProductCategory.ACCESSORY,
    "wallets": ProductCategory.ACCESSORY,
    "card holders": ProductCategory.ACCESSORY,
    "belts": ProductCategory.ACCESSORY,
    "caps": ProductCategory.ACCESSORY,
    "backpacks & outdoor storage": ProductCategory.ACCESSORY,
    "handbags": ProductCategory.ACCESSORY,
    "totes": ProductCategory.ACCESSORY,
    "duffel bags": ProductCategory.ACCESSORY,
    "messenger & shoulder bags": ProductCategory.ACCESSORY,
    "purses": ProductCategory.ACCESSORY,
    "cases": ProductCategory.ACCESSORY,
    "socks": ProductCategory.ACCESSORY,
    "jewelry": ProductCategory.ACCESSORY,
    "watches": ProductCategory.ACCESSORY,
    "bags": ProductCategory.ACCESSORY,
    "accessories": ProductCategory.ACCESSORY,
    "wearable technology": ProductCategory.ACCESSORY,
    "eyewear": ProductCategory.ACCESSORY,
    "luggage": ProductCategory.ACCESSORY,
}


# Color name to ColorFamily mapping
COLOR_TO_FAMILY: dict[str, ColorFamily] = {
    # Neutral colors
    "black": ColorFamily.NEUTRAL,
    "white": ColorFamily.NEUTRAL,
    "grey": ColorFamily.NEUTRAL,
    "gray": ColorFamily.NEUTRAL,
    "beige": ColorFamily.NEUTRAL,
    "cream": ColorFamily.NEUTRAL,
    "ivory": ColorFamily.NEUTRAL,
    "tan": ColorFamily.NEUTRAL,
    "khaki": ColorFamily.NEUTRAL,
    "taupe": ColorFamily.NEUTRAL,
    "bone": ColorFamily.NEUTRAL,
    "ash": ColorFamily.NEUTRAL,
    "stone": ColorFamily.NEUTRAL,
    "nude": ColorFamily.NEUTRAL,
    "champagne": ColorFamily.NEUTRAL,
    "off-white": ColorFamily.NEUTRAL,
    "offwhite": ColorFamily.NEUTRAL,
    "charcoal": ColorFamily.NEUTRAL,
    "graphite": ColorFamily.NEUTRAL,
    "onyx": ColorFamily.NEUTRAL,
    "jet": ColorFamily.NEUTRAL,
    "ebony": ColorFamily.NEUTRAL,
    "silver": ColorFamily.NEUTRAL,
    
    # Warm colors
    "red": ColorFamily.WARM,
    "orange": ColorFamily.WARM,
    "yellow": ColorFamily.WARM,
    "brown": ColorFamily.WARM,
    "burgundy": ColorFamily.WARM,
    "maroon": ColorFamily.WARM,
    "coral": ColorFamily.WARM,
    "gold": ColorFamily.WARM,
    "peach": ColorFamily.WARM,
    "salmon": ColorFamily.WARM,
    "rust": ColorFamily.WARM,
    "mustard": ColorFamily.WARM,
    "crimson": ColorFamily.WARM,
    "scarlet": ColorFamily.WARM,
    "rose": ColorFamily.WARM,
    "sand": ColorFamily.WARM,
    "chocolate": ColorFamily.WARM,
    "coffee": ColorFamily.WARM,
    "caramel": ColorFamily.WARM,
    
    # Cool colors
    "blue": ColorFamily.COOL,
    "green": ColorFamily.COOL,
    "purple": ColorFamily.COOL,
    "pink": ColorFamily.COOL,
    "navy": ColorFamily.COOL,
    "teal": ColorFamily.COOL,
    "turquoise": ColorFamily.COOL,
    "mint": ColorFamily.COOL,
    "lavender": ColorFamily.COOL,
    "cyan": ColorFamily.COOL,
    "indigo": ColorFamily.COOL,
    "violet": ColorFamily.COOL,
    "aqua": ColorFamily.COOL,
    "forest": ColorFamily.COOL,
    "olive": ColorFamily.COOL,
    "magenta": ColorFamily.COOL,
    "plum": ColorFamily.COOL,
    "slate": ColorFamily.COOL,
}


# Color to hex code mapping
COLOR_TO_HEX: dict[str, str] = {
    "black": "#000000",
    "white": "#FFFFFF",
    "red": "#FF0000",
    "blue": "#0000FF",
    "green": "#008000",
    "yellow": "#FFFF00",
    "orange": "#FFA500",
    "purple": "#800080",
    "pink": "#FFC0CB",
    "brown": "#8B4513",
    "grey": "#808080",
    "gray": "#808080",
    "navy": "#000080",
    "beige": "#F5F5DC",
    "cream": "#FFFDD0",
    "olive": "#808000",
    "burgundy": "#800020",
    "maroon": "#800000",
    "teal": "#008080",
    "coral": "#FF7F50",
    "gold": "#FFD700",
    "silver": "#C0C0C0",
    "tan": "#D2B48C",
    "khaki": "#C3B091",
    "ivory": "#FFFFF0",
    "lavender": "#E6E6FA",
    "turquoise": "#40E0D0",
    "mint": "#98FF98",
    "peach": "#FFCBA4",
    "salmon": "#FA8072",
    "magenta": "#FF00FF",
    "cyan": "#00FFFF",
    "indigo": "#4B0082",
    "violet": "#EE82EE",
    "charcoal": "#36454F",
    "slate": "#708090",
    "taupe": "#483C32",
    "rust": "#B7410E",
    "mustard": "#FFDB58",
    "aqua": "#00FFFF",
    "forest": "#228B22",
    "crimson": "#DC143C",
    "scarlet": "#FF2400",
    "rose": "#FF007F",
    "blush": "#DE5D83",
    "sand": "#C2B280",
    "chocolate": "#7B3F00",
    "coffee": "#6F4E37",
    "caramel": "#FFD59A",
    "nude": "#E3BC9A",
    "champagne": "#F7E7CE",
    "bone": "#E3DAC9",
    "ash": "#B2BEB5",
    "stone": "#928E85",
    "graphite": "#383838",
    "onyx": "#353935",
    "jet": "#343434",
    "ebony": "#555D50",
    "off-white": "#FAF9F6",
    "offwhite": "#FAF9F6",
    "plum": "#8E4585",
}
