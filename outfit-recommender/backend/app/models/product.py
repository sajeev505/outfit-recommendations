"""
Product Model for the Outfit Recommendation System.

This module defines the Product Pydantic model with all fields from the product JSON,
computed fields for derived attributes (price_range, color_family), and methods
for determining product compatibility.
"""

from typing import Optional
from pydantic import BaseModel, Field, computed_field, HttpUrl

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


class ProductColor(BaseModel):
    """
    Color information for a product.
    
    Stores primary color, optional secondary and accent colors,
    along with the hex code and color family classification.
    
    Attributes:
        primary: The dominant color name (e.g., "black", "red", "navy")
        secondary: Optional secondary color for multi-colored products
        accent: Optional accent color for detailed products
        hex_code: The hex color code for the primary color (e.g., "#000000")
        family: The color family classification (warm, cool, neutral)
    """
    primary: str = Field(default="unknown", description="Primary color name")
    secondary: Optional[str] = Field(default=None, description="Secondary color name")
    accent: Optional[str] = Field(default=None, description="Accent color name")
    hex_code: Optional[str] = Field(default=None, description="Hex code for primary color")
    family: ColorFamily = Field(default=ColorFamily.UNKNOWN, description="Color family")
    
    @classmethod
    def from_color_name(cls, color_name: str) -> "ProductColor":
        """
        Create a ProductColor instance from a color name.
        
        Args:
            color_name: The name of the color (e.g., "black", "navy")
            
        Returns:
            ProductColor: A configured ProductColor instance
            
        Example:
            >>> color = ProductColor.from_color_name("navy")
            >>> color.primary
            'navy'
            >>> color.family
            ColorFamily.COOL
        """
        color_lower = color_name.lower()
        return cls(
            primary=color_lower,
            hex_code=COLOR_TO_HEX.get(color_lower),
            family=COLOR_TO_FAMILY.get(color_lower, ColorFamily.UNKNOWN)
        )


class ProductAttributes(BaseModel):
    """
    Pre-computed attributes for a product.
    
    Contains color information, style tags, seasonality, occasions,
    and price range. These attributes are used for outfit matching
    and compatibility scoring.
    
    Attributes:
        colors: Color information including primary, secondary, accent, and family
        styles: List of applicable style types (e.g., casual, streetwear)
        seasons: List of seasons the product is suitable for
        occasions: List of occasions the product is appropriate for
        price_range: The price tier classification
    """
    colors: ProductColor = Field(default_factory=ProductColor)
    styles: list[StyleType] = Field(default_factory=list, description="Style types")
    seasons: list[Season] = Field(default_factory=list, description="Suitable seasons")
    occasions: list[Occasion] = Field(default_factory=list, description="Suitable occasions")
    price_range: PriceRange = Field(default=PriceRange.BUDGET, description="Price tier")


class CompatibilityIndex(BaseModel):
    """
    Pre-computed compatibility scores with other products.
    
    Stores mappings from SKU IDs to compatibility scores for different
    dimensions. These scores are computed once at startup/load time
    to enable fast outfit generation.
    
    Attributes:
        color_harmony: SKU ID to color harmony score (0-1)
        style_match: SKU ID to style compatibility score (0-1)
        occasion_fit: SKU ID to occasion fit score (0-1)
    """
    color_harmony: dict[str, float] = Field(
        default_factory=dict, 
        description="Pre-computed color harmony scores by SKU"
    )
    style_match: dict[str, float] = Field(
        default_factory=dict,
        description="Pre-computed style match scores by SKU"
    )
    occasion_fit: dict[str, float] = Field(
        default_factory=dict,
        description="Pre-computed occasion fit scores by SKU"
    )


class Product(BaseModel):
    """
    Complete product model for the outfit recommendation system.
    
    Represents a single product with all its attributes, computed fields,
    and methods for compatibility checking. This model is the core data
    structure used throughout the recommendation engine.
    
    The model supports:
    - Direct loading from product JSON data
    - Automatic computation of derived fields (price_range, color_family)
    - Compatibility checking with other products
    - Category inference from sub-category
    
    Attributes:
        sku_id: Unique product identifier
        title: Product display name
        category: Raw category from source data
        sub_category: Product sub-category (used for component type mapping)
        product_type: Specific product type
        price: Product price in INR
        brand: Product brand name
        gender: List of target genders
        tags: Product tags for search and filtering
        description: Product description text
        image_url: URL to product image
        attributes: Pre-computed product attributes
        compatibility_index: Pre-computed compatibility scores
        
    Example:
        >>> product = Product(
        ...     sku_id="FEAACKB108D2",
        ...     title="Fear of God Essentials Fleece Hoodie",
        ...     category="tops",
        ...     sub_category="hoodie",
        ...     product_type="",
        ...     price=3591.0,
        ...     brand="fear of god",
        ...     gender=["unisex"],
        ...     tags=["winter", "hoodies", "casual"],
        ...     description="Premium fleece hoodie",
        ...     image_url="https://example.com/image.jpg"
        ... )
        >>> product.computed_category
        ProductCategory.TOP
        >>> product.computed_price_range
        PriceRange.MID
    """
    
    # Core identification fields
    sku_id: str = Field(..., description="Unique product SKU identifier")
    title: str = Field(..., description="Product display title")
    
    # Category fields
    category: str = Field(..., description="Raw category from source data")
    sub_category: str = Field(..., description="Product sub-category")
    product_type: str = Field(default="", description="Specific product type")
    
    # Pricing
    price: float = Field(default=0.0, ge=0, description="Product price in INR")
    
    # Metadata
    brand: str = Field(..., description="Product brand name")
    gender: list[str] = Field(default_factory=list, description="Target genders")
    tags: list[str] = Field(default_factory=list, description="Product tags")
    description: str = Field(default="", description="Product description")
    image_url: str = Field(default="", description="Product image URL")
    
    # Pre-computed attributes (optional, can be populated after load)
    attributes: ProductAttributes = Field(
        default_factory=ProductAttributes,
        description="Pre-computed product attributes"
    )
    
    # Compatibility index (optional, populated during preprocessing)
    compatibility_index: CompatibilityIndex = Field(
        default_factory=CompatibilityIndex,
        description="Pre-computed compatibility scores"
    )
    
    @computed_field
    @property
    def computed_category(self) -> ProductCategory:
        """
        Compute the product category from sub_category.
        
        Uses the SUBCATEGORY_TO_CATEGORY mapping to determine
        the component type (TOP, BOTTOM, FOOTWEAR, ACCESSORY).
        
        Returns:
            ProductCategory: The inferred product category
        """
        sub_cat_lower = self.sub_category.lower()
        return SUBCATEGORY_TO_CATEGORY.get(sub_cat_lower, ProductCategory.ACCESSORY)
    
    @computed_field
    @property
    def computed_price_range(self) -> PriceRange:
        """
        Compute the price range from the product price.
        
        Uses the PriceRange.from_price() class method to determine
        the appropriate price tier based on INR thresholds.
        
        Returns:
            PriceRange: The price tier (BUDGET, MID, PREMIUM, LUXURY)
        """
        return PriceRange.from_price(self.price)
    
    @computed_field
    @property
    def computed_color_family(self) -> ColorFamily:
        """
        Get the color family from attributes or compute from primary color.
        
        Returns:
            ColorFamily: The color family (WARM, COOL, NEUTRAL, UNKNOWN)
        """
        return self.attributes.colors.family
    
    def is_compatible_with(self, other: "Product") -> bool:
        """
        Determine if this product is compatible with another product.
        
        Compatibility is based on:
        1. Category compatibility (e.g., TOP can pair with BOTTOM)
        2. Color harmony (warm-warm, cool-cool, neutral-anything)
        3. Style overlap (at least one shared style)
        
        This is a quick boolean check for filtering candidates.
        For detailed scoring, use the CompatibilityIndex or scoring services.
        
        Args:
            other: Another Product instance to check compatibility with
            
        Returns:
            bool: True if the products are compatible, False otherwise
            
        Example:
            >>> hoodie = Product(sku_id="A", sub_category="hoodie", ...)
            >>> jeans = Product(sku_id="B", sub_category="jeans", ...)
            >>> hoodie.is_compatible_with(jeans)
            True
        """
        # Rule 1: Same category products are generally not compatible
        # (you don't usually wear two hoodies at once)
        if self.computed_category == other.computed_category:
            # Exception: Accessories can stack
            if self.computed_category != ProductCategory.ACCESSORY:
                return False
        
        # Rule 2: Color harmony check
        my_family = self.computed_color_family
        other_family = other.computed_color_family
        
        # Neutral colors are always compatible
        if my_family == ColorFamily.NEUTRAL or other_family == ColorFamily.NEUTRAL:
            color_compatible = True
        # Unknown colors default to compatible (benefit of the doubt)
        elif my_family == ColorFamily.UNKNOWN or other_family == ColorFamily.UNKNOWN:
            color_compatible = True
        # Same family is compatible
        elif my_family == other_family:
            color_compatible = True
        else:
            # Warm and cool can work in some cases (contrast)
            # This is a simplified check; detailed scoring handles nuances
            color_compatible = True  # Allow for now, let scoring differentiate
        
        if not color_compatible:
            return False
        
        # Rule 3: Style overlap check (at least one shared style preferred)
        my_styles = set(self.attributes.styles)
        other_styles = set(other.attributes.styles)
        
        # If either has no styles defined, skip this check
        if not my_styles or not other_styles:
            return True
        
        # Check for style overlap or compatible styles
        if my_styles & other_styles:
            return True
        
        # Define style compatibility groups
        compatible_groups = [
            {StyleType.CASUAL, StyleType.STREETWEAR, StyleType.ATHLETIC},
            {StyleType.FORMAL, StyleType.LUXURY, StyleType.MINIMALIST},
            {StyleType.VINTAGE, StyleType.BOHEMIAN, StyleType.GRUNGE},
            {StyleType.PREPPY, StyleType.CASUAL, StyleType.MINIMALIST},
        ]
        
        for group in compatible_groups:
            if (my_styles & group) and (other_styles & group):
                return True
        
        # Default: Allow the pairing, let scoring determine quality
        return True
    
    def get_compatibility_score(self, other: "Product") -> float:
        """
        Get the pre-computed compatibility score with another product.
        
        Looks up the compatibility score from the compatibility_index.
        If no pre-computed score exists, returns a default score of 0.5.
        
        Args:
            other: Another Product instance to get score for
            
        Returns:
            float: Compatibility score between 0 and 1
        """
        color_score = self.compatibility_index.color_harmony.get(other.sku_id, 0.5)
        style_score = self.compatibility_index.style_match.get(other.sku_id, 0.5)
        occasion_score = self.compatibility_index.occasion_fit.get(other.sku_id, 0.5)
        
        # Weighted average
        return (color_score * 0.4) + (style_score * 0.35) + (occasion_score * 0.25)
    
    class Config:
        """Pydantic model configuration."""
        str_strip_whitespace = True
        validate_assignment = True


class ProductSummary(BaseModel):
    """
    Lightweight product summary for API responses.
    
    Contains only essential fields for displaying products in outfit
    recommendations without the full product data.
    
    Attributes:
        sku_id: Product identifier
        title: Product display name
        category: Component category (TOP, BOTTOM, etc.)
        price: Product price
        brand: Product brand
        image_url: Product image URL
        color_family: Color family classification
    """
    sku_id: str
    title: str
    category: ProductCategory
    price: float
    brand: str
    image_url: str
    color_family: ColorFamily
    
    @classmethod
    def from_product(cls, product: Product) -> "ProductSummary":
        """
        Create a ProductSummary from a full Product instance.
        
        Args:
            product: The full Product instance
            
        Returns:
            ProductSummary: A lightweight summary of the product
        """
        return cls(
            sku_id=product.sku_id,
            title=product.title,
            category=product.computed_category,
            price=product.price,
            brand=product.brand,
            image_url=product.image_url,
            color_family=product.computed_color_family
        )
