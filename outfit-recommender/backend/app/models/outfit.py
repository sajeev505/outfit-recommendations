"""
Outfit Model for the Outfit Recommendation System.

This module defines the Outfit Pydantic model which represents a complete
outfit recommendation with components, scoring breakdown, reasoning, and
total price calculation.
"""

from datetime import datetime
from typing import Optional
from uuid import uuid4
from pydantic import BaseModel, Field, computed_field

from .product import Product, ProductSummary
from .enums import ProductCategory


class ScoreBreakdown(BaseModel):
    """
    Detailed breakdown of outfit matching scores.
    
    Each score is a float between 0 and 1, where:
    - 0.0-0.3: Poor match
    - 0.3-0.5: Below average
    - 0.5-0.7: Acceptable
    - 0.7-0.85: Good match
    - 0.85-1.0: Excellent match
    
    Attributes:
        color_harmony: How well the colors work together (weight: 30%)
        style_consistency: How coherent the overall style is (weight: 25%)
        occasion_fit: How appropriate for the target occasion (weight: 20%)
        season_match: How suitable for the target season (weight: 15%)
        budget_alignment: How well prices align within the outfit (weight: 10%)
    """
    color_harmony: float = Field(
        default=0.0, 
        ge=0.0, 
        le=1.0,
        description="Color harmony score (0-1)"
    )
    style_consistency: float = Field(
        default=0.0, 
        ge=0.0, 
        le=1.0,
        description="Style consistency score (0-1)"
    )
    occasion_fit: float = Field(
        default=0.0, 
        ge=0.0, 
        le=1.0,
        description="Occasion fit score (0-1)"
    )
    season_match: float = Field(
        default=0.0, 
        ge=0.0, 
        le=1.0,
        description="Season match score (0-1)"
    )
    budget_alignment: float = Field(
        default=0.0, 
        ge=0.0, 
        le=1.0,
        description="Budget alignment score (0-1)"
    )
    
    def calculate_weighted_score(self) -> float:
        """
        Calculate the weighted overall match score.
        
        Uses the following weights:
        - Color harmony: 30%
        - Style consistency: 25%
        - Occasion fit: 20%
        - Season match: 15%
        - Budget alignment: 10%
        
        Returns:
            float: The weighted average score (0-1)
        """
        return (
            self.color_harmony * 0.30 +
            self.style_consistency * 0.25 +
            self.occasion_fit * 0.20 +
            self.season_match * 0.15 +
            self.budget_alignment * 0.10
        )


class OutfitScores(BaseModel):
    """
    Complete scoring information for an outfit.
    
    Contains both the overall match score and the detailed breakdown
    by scoring dimensions.
    
    Attributes:
        match_score: Overall combined score (0-1)
        breakdown: Detailed scores by dimension
    """
    match_score: float = Field(
        default=0.0, 
        ge=0.0, 
        le=1.0,
        description="Overall match score (0-1)"
    )
    breakdown: ScoreBreakdown = Field(
        default_factory=ScoreBreakdown,
        description="Detailed score breakdown"
    )
    
    @classmethod
    def from_breakdown(cls, breakdown: ScoreBreakdown) -> "OutfitScores":
        """
        Create OutfitScores from a ScoreBreakdown with auto-calculated match_score.
        
        Args:
            breakdown: The detailed score breakdown
            
        Returns:
            OutfitScores: Complete scores with calculated match_score
        """
        return cls(
            match_score=breakdown.calculate_weighted_score(),
            breakdown=breakdown
        )


class OutfitComponents(BaseModel):
    """
    Components of an outfit recommendation.
    
    An outfit can contain:
    - Optional top (if base product is not a top)
    - Optional bottom (if base product is not a bottom)
    - Required footwear
    - At least one accessory
    
    The base product is stored separately in the Outfit model.
    
    Attributes:
        top: Upper body garment (shirt, hoodie, jacket, etc.)
        bottom: Lower body garment (pants, jeans, shorts, etc.)
        footwear: Shoes (required in every outfit)
        accessories: List of accessories (at least 1 required)
    """
    top: Optional[Product] = Field(
        default=None,
        description="Top component (optional if base is a top)"
    )
    bottom: Optional[Product] = Field(
        default=None,
        description="Bottom component (optional if base is a bottom)"
    )
    footwear: Optional[Product] = Field(
        default=None,
        description="Footwear component (required)"
    )
    accessories: list[Product] = Field(
        default_factory=list,
        description="Accessory components (at least 1 required)"
    )
    
    def get_all_products(self) -> list[Product]:
        """
        Get a list of all non-null components.
        
        Returns:
            list[Product]: All products in this outfit components
        """
        products = []
        if self.top:
            products.append(self.top)
        if self.bottom:
            products.append(self.bottom)
        if self.footwear:
            products.append(self.footwear)
        products.extend(self.accessories)
        return products
    
    def count_components(self) -> int:
        """
        Count the number of non-null components.
        
        Returns:
            int: Number of components in this outfit
        """
        return len(self.get_all_products())
    
    def is_complete(self) -> bool:
        """
        Check if the outfit has all required components.
        
        An outfit is complete if it has:
        - Footwear
        - At least one accessory
        
        Returns:
            bool: True if outfit meets minimum requirements
        """
        return self.footwear is not None and len(self.accessories) >= 1


class OutfitComponentsSummary(BaseModel):
    """
    Lightweight version of OutfitComponents for API responses.
    
    Uses ProductSummary instead of full Product objects to reduce
    response payload size.
    """
    top: Optional[ProductSummary] = None
    bottom: Optional[ProductSummary] = None
    footwear: Optional[ProductSummary] = None
    accessories: list[ProductSummary] = Field(default_factory=list)
    
    @classmethod
    def from_components(cls, components: OutfitComponents) -> "OutfitComponentsSummary":
        """
        Create a summary from full OutfitComponents.
        
        Args:
            components: Full outfit components
            
        Returns:
            OutfitComponentsSummary: Lightweight summary
        """
        return cls(
            top=ProductSummary.from_product(components.top) if components.top else None,
            bottom=ProductSummary.from_product(components.bottom) if components.bottom else None,
            footwear=ProductSummary.from_product(components.footwear) if components.footwear else None,
            accessories=[ProductSummary.from_product(acc) for acc in components.accessories]
        )


class Outfit(BaseModel):
    """
    Complete outfit recommendation model.
    
    Represents a curated outfit consisting of multiple products that
    work well together based on color harmony, style consistency,
    occasion appropriateness, and other factors.
    
    An outfit always includes:
    - A base product (the starting point for the recommendation)
    - Complementary components (top, bottom, footwear, accessories)
    - Scoring information (overall score + breakdown)
    - AI-generated or template-based reasoning
    
    Attributes:
        outfit_id: Unique identifier for this outfit
        base_product_sku: SKU of the product used as recommendation base
        base_product: Full base product details
        components: All complementary outfit components
        scores: Match scoring information
        reasoning: Explanation of why this outfit works
        created_at: Timestamp of outfit generation
        
    Example:
        >>> outfit = Outfit(
        ...     outfit_id="outfit_001",
        ...     base_product_sku="FEAACKB108D2",
        ...     base_product=hoodie_product,
        ...     components=OutfitComponents(
        ...         bottom=jeans_product,
        ...         footwear=sneakers_product,
        ...         accessories=[watch_product]
        ...     ),
        ...     scores=OutfitScores(match_score=0.87, breakdown=...),
        ...     reasoning="This outfit combines the casual hoodie with..."
        ... )
        >>> outfit.total_price
        12500.0
    """
    
    # Identification
    outfit_id: str = Field(
        default_factory=lambda: f"outfit_{uuid4().hex[:8]}",
        description="Unique outfit identifier"
    )
    
    # Base product reference
    base_product_sku: str = Field(
        ...,
        description="SKU of the base product"
    )
    base_product: Optional[Product] = Field(
        default=None,
        description="Full base product details"
    )
    
    # Outfit components
    components: OutfitComponents = Field(
        default_factory=OutfitComponents,
        description="Outfit component products"
    )
    
    # Scoring
    scores: OutfitScores = Field(
        default_factory=OutfitScores,
        description="Outfit match scores"
    )
    
    # Reasoning
    reasoning: str = Field(
        default="",
        description="AI-generated or template-based outfit reasoning"
    )
    
    # Metadata
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        description="Outfit creation timestamp"
    )
    
    @computed_field
    @property
    def total_price(self) -> float:
        """
        Calculate the total price of all products in the outfit.
        
        Includes the base product price plus all component prices.
        
        Returns:
            float: Total outfit price in INR
        """
        total = 0.0
        
        # Add base product price
        if self.base_product:
            total += self.base_product.price
        
        # Add component prices
        for product in self.components.get_all_products():
            total += product.price
        
        return total
    
    @computed_field
    @property
    def component_count(self) -> int:
        """
        Get the total number of products in the outfit.
        
        Returns:
            int: Number of products including base product
        """
        count = 1 if self.base_product else 0
        count += self.components.count_components()
        return count
    
    @computed_field
    @property
    def is_valid(self) -> bool:
        """
        Check if the outfit meets minimum requirements.
        
        A valid outfit must have:
        - A base product
        - Footwear
        - At least one accessory
        
        Returns:
            bool: True if outfit is valid
        """
        return (
            self.base_product is not None and
            self.components.is_complete()
        )
    
    def get_all_products(self) -> list[Product]:
        """
        Get all products in the outfit including base product.
        
        Returns:
            list[Product]: All products in the outfit
        """
        products = []
        if self.base_product:
            products.append(self.base_product)
        products.extend(self.components.get_all_products())
        return products
    
    def get_all_skus(self) -> list[str]:
        """
        Get all SKU IDs in the outfit.
        
        Returns:
            list[str]: List of SKU IDs
        """
        return [p.sku_id for p in self.get_all_products()]
    
    def has_product(self, sku_id: str) -> bool:
        """
        Check if a product is part of this outfit.
        
        Args:
            sku_id: The SKU ID to check
            
        Returns:
            bool: True if product is in the outfit
        """
        return sku_id in self.get_all_skus()
    
    def get_category_distribution(self) -> dict[ProductCategory, int]:
        """
        Get the count of products per category.
        
        Returns:
            dict: Category to count mapping
        """
        distribution: dict[ProductCategory, int] = {}
        for product in self.get_all_products():
            category = product.computed_category
            distribution[category] = distribution.get(category, 0) + 1
        return distribution
    
    class Config:
        """Pydantic model configuration."""
        str_strip_whitespace = True
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class OutfitSummary(BaseModel):
    """
    Lightweight outfit summary for API list responses.
    
    Contains essential information without full product details.
    Used for displaying outfit lists and search results.
    
    Attributes:
        outfit_id: Unique identifier
        base_product_sku: Base product SKU
        match_score: Overall match score
        total_price: Total outfit price
        component_count: Number of products
        primary_image_url: Main display image (base product image)
        reasoning_preview: First 100 characters of reasoning
    """
    outfit_id: str
    base_product_sku: str
    match_score: float
    total_price: float
    component_count: int
    primary_image_url: str
    reasoning_preview: str
    
    @classmethod
    def from_outfit(cls, outfit: Outfit) -> "OutfitSummary":
        """
        Create a summary from a full Outfit.
        
        Args:
            outfit: The full Outfit instance
            
        Returns:
            OutfitSummary: Lightweight summary
        """
        return cls(
            outfit_id=outfit.outfit_id,
            base_product_sku=outfit.base_product_sku,
            match_score=outfit.scores.match_score,
            total_price=outfit.total_price,
            component_count=outfit.component_count,
            primary_image_url=(
                outfit.base_product.image_url if outfit.base_product else ""
            ),
            reasoning_preview=(
                outfit.reasoning[:100] + "..." 
                if len(outfit.reasoning) > 100 
                else outfit.reasoning
            )
        )


class OutfitResponse(BaseModel):
    """
    API response model for outfit recommendations.
    
    Used when returning a full outfit with all details but using
    summary versions of products to reduce payload size.
    
    Attributes:
        outfit_id: Unique identifier
        base_product: Base product summary
        components: Component summaries  
        scores: Full scoring information
        reasoning: Complete reasoning text
        total_price: Total outfit price
        created_at: Creation timestamp
    """
    outfit_id: str
    base_product: Optional[ProductSummary] = None
    components: OutfitComponentsSummary = Field(default_factory=OutfitComponentsSummary)
    scores: OutfitScores = Field(default_factory=OutfitScores)
    reasoning: str = ""
    total_price: float = 0.0
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    @classmethod
    def from_outfit(cls, outfit: Outfit) -> "OutfitResponse":
        """
        Create an API response from a full Outfit.
        
        Args:
            outfit: The full Outfit instance
            
        Returns:
            OutfitResponse: API-ready response model
        """
        return cls(
            outfit_id=outfit.outfit_id,
            base_product=(
                ProductSummary.from_product(outfit.base_product) 
                if outfit.base_product else None
            ),
            components=OutfitComponentsSummary.from_components(outfit.components),
            scores=outfit.scores,
            reasoning=outfit.reasoning,
            total_price=outfit.total_price,
            created_at=outfit.created_at
        )
