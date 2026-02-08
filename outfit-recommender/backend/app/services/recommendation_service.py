"""
Core Recommendation Engine for the Outfit Recommendation System.

This module implements the main recommendation algorithm that generates
outfit combinations from a base product. It uses pre-computed color harmony
and style compatibility scores for sub-second response times.

Performance Targets:
====================
- fast_filter_candidates: < 50ms
- generate_outfits: < 100ms
- calculate_match_score: < 50ms
- Total recommendation: < 1 second

Architecture:
=============
                    ┌─────────────────────┐
                    │   API Request       │
                    │   (base_product)    │
                    └─────────┬───────────┘
                              │
                              ▼
        ┌─────────────────────────────────────────┐
        │         fast_filter_candidates          │
        │  (585 products → 50-100 candidates)     │
        │  < 50ms                                 │
        └─────────────────────┬───────────────────┘
                              │
                              ▼
        ┌─────────────────────────────────────────┐
        │         generate_outfits                │
        │  (Create 5 diverse combinations)        │
        │  < 100ms                                │
        └─────────────────────┬───────────────────┘
                              │
                              ▼
        ┌─────────────────────────────────────────┐
        │         calculate_match_score           │
        │  (Score each outfit 0-1)                │
        │  < 50ms                                 │
        └─────────────────────┬───────────────────┘
                              │
                              ▼
                    ┌─────────────────────┐
                    │   API Response      │
                    │   (5 scored outfits)│
                    └─────────────────────┘

Usage Example:
    from app.services.recommendation_service import RecommendationEngine
    
    # Initialize with pre-loaded data
    engine = RecommendationEngine(
        products=product_catalog,
        color_matrix=color_compatibility_matrix,
        style_service=style_service_instance
    )
    
    # Generate recommendations
    outfits = engine.recommend(base_product_sku="FEAACKB108D2", count=5)
"""

import time
import random
import functools
import logging
from typing import Optional, Callable
from dataclasses import dataclass, field
from collections import defaultdict

from app.models import (
    Product,
    Outfit,
    OutfitComponents,
    OutfitScores,
    ScoreBreakdown,
    ProductCategory,
    StyleType,
    Season,
    PriceRange,
)
from app.services.style_service import (
    StyleService,
    get_style_service,
    get_style_compatibility,
    extract_styles_from_product,
    calculate_style_consistency,
)

logger = logging.getLogger(__name__)


# =============================================================================
# PERFORMANCE DECORATORS
# =============================================================================

def timing_decorator(func: Callable) -> Callable:
    """
    Decorator to measure and log function execution time.
    
    Logs at DEBUG level for normal operations, WARN level if
    execution exceeds expected thresholds.
    
    Example:
        @timing_decorator
        def my_function():
            ...
    """
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start_time = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed_ms = (time.perf_counter() - start_time) * 1000
        
        # Log with appropriate level based on duration
        if elapsed_ms > 200:
            logger.warning(f"{func.__name__} took {elapsed_ms:.2f}ms (SLOW)")
        else:
            logger.debug(f"{func.__name__} took {elapsed_ms:.2f}ms")
        
        return result
    return wrapper


def cached_recommendation(max_size: int = 100):
    """
    Decorator to cache recommendation results for frequently requested products.
    
    Uses LRU-style caching with a maximum size limit.
    Cache is keyed by base_product_sku.
    
    Args:
        max_size: Maximum number of cached entries
    """
    def decorator(func: Callable) -> Callable:
        cache: dict[str, tuple[float, list]] = {}  # sku -> (timestamp, result)
        cache_hits = 0
        cache_misses = 0
        
        @functools.wraps(func)
        def wrapper(self, base_product_sku: str, *args, **kwargs):
            nonlocal cache_hits, cache_misses
            
            # Check cache
            if base_product_sku in cache:
                timestamp, result = cache[base_product_sku]
                # Cache valid for 5 minutes
                if time.time() - timestamp < 300:
                    cache_hits += 1
                    logger.debug(f"Cache hit for {base_product_sku} (hits: {cache_hits})")
                    return result
            
            # Cache miss - compute result
            cache_misses += 1
            result = func(self, base_product_sku, *args, **kwargs)
            
            # Store in cache (evict oldest if full)
            if len(cache) >= max_size:
                oldest_key = min(cache.keys(), key=lambda k: cache[k][0])
                del cache[oldest_key]
            
            cache[base_product_sku] = (time.time(), result)
            logger.debug(f"Cache miss for {base_product_sku} (misses: {cache_misses})")
            
            return result
        
        # Expose cache stats
        wrapper.cache = cache
        wrapper.get_stats = lambda: {"hits": cache_hits, "misses": cache_misses}
        wrapper.clear_cache = lambda: cache.clear()
        
        return wrapper
    return decorator


# =============================================================================
# DATA STRUCTURES
# =============================================================================

@dataclass
class FilterConfig:
    """
    Configuration for candidate filtering.
    
    Attributes:
        min_color_harmony: Minimum color harmony score (0-1)
        require_style_overlap: Whether to require at least one shared style
        max_price_ratio: Maximum price ratio relative to base product
        min_candidates_per_category: Minimum candidates to keep per category
    """
    min_color_harmony: float = 0.6
    require_style_overlap: bool = True
    max_price_ratio: float = 3.0
    min_candidates_per_category: int = 5


@dataclass
class RecommendationResult:
    """
    Result of a recommendation request.
    
    Attributes:
        outfits: List of generated outfits
        base_product: The base product used
        processing_time_ms: Total processing time
        cache_hit: Whether result came from cache
        filter_stats: Statistics from filtering phase
    """
    outfits: list[Outfit]
    base_product: Product
    processing_time_ms: float
    cache_hit: bool = False
    filter_stats: dict = field(default_factory=dict)


# =============================================================================
# RECOMMENDATION ENGINE
# =============================================================================

class RecommendationEngine:
    """
    Core engine for generating outfit recommendations.
    
    The engine uses a three-phase approach:
    1. Fast Filtering: Reduce product catalog to viable candidates
    2. Outfit Generation: Create diverse outfit combinations
    3. Scoring: Calculate match scores for ranking
    
    Pre-computed data (color matrix, style scores) is loaded once
    at initialization for O(1) lookups during recommendation.
    
    Attributes:
        products: List of all products in catalog
        products_by_sku: SKU -> Product mapping for O(1) lookup
        products_by_category: Category -> List[Product] index
        color_matrix: Pre-computed color harmony scores
        style_service: Style compatibility service
        filter_config: Configuration for candidate filtering
        
    Example:
        >>> engine = RecommendationEngine(products, color_matrix, style_service)
        >>> result = engine.recommend("FEAACKB108D2", count=5)
        >>> for outfit in result.outfits:
        ...     print(f"Outfit {outfit.outfit_id}: {outfit.scores.match_score:.2f}")
    """
    
    def __init__(
        self,
        products: list[Product],
        color_matrix: Optional[dict[str, dict[str, float]]] = None,
        style_service: Optional[StyleService] = None,
        filter_config: Optional[FilterConfig] = None,
    ):
        """
        Initialize the recommendation engine.
        
        Args:
            products: Complete product catalog
            color_matrix: Pre-computed color harmony matrix
            style_service: Style compatibility service instance
            filter_config: Optional filter configuration
        """
        logger.info(f"Initializing RecommendationEngine with {len(products)} products")
        
        self.products = products
        self.color_matrix = color_matrix or {}
        self.style_service = style_service or get_style_service()
        self.filter_config = filter_config or FilterConfig()
        
        # Build indexes for fast lookup
        self._build_indexes()
        
        logger.info("RecommendationEngine initialization complete")
    
    def _build_indexes(self) -> None:
        """
        Build internal indexes for O(1) product lookups.
        
        Creates:
        - products_by_sku: SKU -> Product mapping
        - products_by_category: Category -> List[Product] mapping
        - product_styles: SKU -> List[StyleType] cache
        """
        logger.debug("Building product indexes...")
        
        # SKU index
        self.products_by_sku: dict[str, Product] = {
            p.sku_id: p for p in self.products
        }
        
        # Category index
        self.products_by_category: dict[ProductCategory, list[Product]] = defaultdict(list)
        for product in self.products:
            category = product.computed_category
            self.products_by_category[category].append(product)
        
        # Pre-extract styles for all products (cached)
        self.product_styles: dict[str, list[StyleType]] = {}
        for product in self.products:
            self.product_styles[product.sku_id] = extract_styles_from_product(product)
        
        # Log index stats
        for category, products in self.products_by_category.items():
            logger.debug(f"  {category.value}: {len(products)} products")
    
    def get_product(self, sku: str) -> Optional[Product]:
        """
        Get a product by SKU.
        
        Args:
            sku: Product SKU
            
        Returns:
            Product or None if not found
        """
        return self.products_by_sku.get(sku)
    
    # =========================================================================
    # PHASE 1: FAST FILTERING
    # =========================================================================
    
    @timing_decorator
    def fast_filter_candidates(
        self,
        base_product: Product
    ) -> dict[ProductCategory, list[Product]]:
        """
        Filter product catalog to viable outfit candidates.
        
        Applies multiple filter rules to reduce ~585 products to ~50-100
        candidates that could potentially pair with the base product.
        
        Filter Rules:
        1. Category compatibility (don't pair same category, except accessories)
        2. Color harmony > 0.6 (from pre-computed matrix)
        3. Style overlap (at least one shared style tag)
        4. Price within 3x of base product price
        
        Args:
            base_product: The product to build outfit around
            
        Returns:
            dict[ProductCategory, list[Product]]: Filtered candidates by category
            
        Performance Target: < 50ms
        """
        candidates: dict[ProductCategory, list[Product]] = {
            ProductCategory.TOP: [],
            ProductCategory.BOTTOM: [],
            ProductCategory.FOOTWEAR: [],
            ProductCategory.ACCESSORY: [],
        }
        
        base_sku = base_product.sku_id
        base_category = base_product.computed_category
        base_price = base_product.price if base_product.price > 0 else 1000  # Default
        base_styles = set(self.product_styles.get(base_sku, []))
        
        # Price bounds
        min_price = base_price / self.filter_config.max_price_ratio
        max_price = base_price * self.filter_config.max_price_ratio
        
        for product in self.products:
            # Skip the base product itself
            if product.sku_id == base_sku:
                continue
            
            product_category = product.computed_category
            
            # Rule 1: Skip same category (except accessories can stack)
            if product_category == base_category:
                if product_category != ProductCategory.ACCESSORY:
                    continue
            
            # Rule 2: Color harmony check (O(1) lookup)
            if self.color_matrix:
                harmony = self.color_matrix.get(base_sku, {}).get(product.sku_id, 0.5)
                if harmony < self.filter_config.min_color_harmony:
                    continue
            
            # Rule 3: Style overlap check
            if self.filter_config.require_style_overlap:
                product_styles = set(self.product_styles.get(product.sku_id, []))
                # Check for direct overlap or compatible styles
                if not self._has_style_compatibility(base_styles, product_styles):
                    continue
            
            # Rule 4: Price range check
            product_price = product.price if product.price > 0 else 0
            if product_price > 0:  # Only apply if product has price
                if product_price < min_price or product_price > max_price:
                    continue
            
            # Passed all filters - add to candidates
            candidates[product_category].append(product)
        
        # Ensure minimum candidates per category (relax filters if needed)
        for category, products in candidates.items():
            if len(products) < self.filter_config.min_candidates_per_category:
                # Add more products from this category, ignoring some filters
                additional = self._get_fallback_candidates(
                    base_product, 
                    category,
                    exclude_skus={p.sku_id for p in products},
                    count=self.filter_config.min_candidates_per_category - len(products)
                )
                candidates[category].extend(additional)
        
        return candidates
    
    def _has_style_compatibility(
        self,
        styles_a: set[StyleType],
        styles_b: set[StyleType]
    ) -> bool:
        """
        Check if two style sets are compatible.
        
        Compatible means either:
        - Direct overlap (same style in both)
        - Compatible styles (e.g., casual + streetwear)
        """
        # Direct overlap
        if styles_a & styles_b:
            return True
        
        # Check compatibility via style service
        for style_a in styles_a:
            for style_b in styles_b:
                if get_style_compatibility(style_a, style_b) >= 0.7:
                    return True
        
        return False
    
    def _get_fallback_candidates(
        self,
        base_product: Product,
        category: ProductCategory,
        exclude_skus: set[str],
        count: int
    ) -> list[Product]:
        """
        Get fallback candidates when primary filtering is too restrictive.
        
        Uses relaxed criteria to ensure minimum candidates.
        """
        candidates = []
        category_products = self.products_by_category.get(category, [])
        
        for product in category_products:
            if product.sku_id in exclude_skus:
                continue
            if product.sku_id == base_product.sku_id:
                continue
            
            candidates.append(product)
            if len(candidates) >= count:
                break
        
        return candidates
    
    # =========================================================================
    # PHASE 2: OUTFIT GENERATION
    # =========================================================================
    
    @timing_decorator
    def generate_outfits(
        self,
        base_product: Product,
        candidates: dict[ProductCategory, list[Product]],
        count: int = 5
    ) -> list[Outfit]:
        """
        Generate diverse outfit combinations from candidates.
        
        Uses a diversity-aware selection algorithm to avoid picking
        only the top-scored items. Each outfit gets progressively more
        diverse selections to provide variety.
        
        Algorithm:
        1. Sort candidates by compatibility score
        2. For each outfit, select with increasing diversity_factor
        3. diversity_factor shifts selection from top items to varied items
        
        Args:
            base_product: The base product for the outfit
            candidates: Filtered candidates by category
            count: Number of outfits to generate
            
        Returns:
            list[Outfit]: Generated outfit combinations
            
        Performance Target: < 100ms
        """
        outfits = []
        used_combinations: set[tuple] = set()  # Track used item combinations
        
        base_category = base_product.computed_category
        
        for i in range(count):
            # Diversity factor increases with each outfit (0.0 to 0.8)
            diversity_factor = min(i * 0.2, 0.8)
            
            outfit = self._create_outfit_combination(
                base_product=base_product,
                candidates=candidates,
                diversity_factor=diversity_factor,
                used_combinations=used_combinations
            )
            
            if outfit:
                outfits.append(outfit)
                # Track this combination
                combo_key = tuple(sorted(outfit.get_all_skus()))
                used_combinations.add(combo_key)
        
        return outfits
    
    def _create_outfit_combination(
        self,
        base_product: Product,
        candidates: dict[ProductCategory, list[Product]],
        diversity_factor: float,
        used_combinations: set[tuple]
    ) -> Optional[Outfit]:
        """
        Create a single outfit combination.
        
        Args:
            base_product: The base product
            candidates: Available candidates by category
            diversity_factor: 0.0 = pick best, 1.0 = pick random
            used_combinations: Already used item combinations to avoid
            
        Returns:
            Outfit or None if unable to create valid outfit
        """
        components = OutfitComponents()
        base_category = base_product.computed_category
        
        # Determine which components we need based on base product category
        need_top = base_category != ProductCategory.TOP
        need_bottom = base_category != ProductCategory.BOTTOM
        need_footwear = base_category != ProductCategory.FOOTWEAR
        
        # Select top
        if need_top:
            top_candidates = candidates.get(ProductCategory.TOP, [])
            components.top = self._select_item(
                top_candidates, base_product, diversity_factor
            )
        
        # Select bottom
        if need_bottom:
            bottom_candidates = candidates.get(ProductCategory.BOTTOM, [])
            components.bottom = self._select_item(
                bottom_candidates, base_product, diversity_factor
            )
        
        # Select footwear (required)
        if need_footwear:
            footwear_candidates = candidates.get(ProductCategory.FOOTWEAR, [])
            components.footwear = self._select_item(
                footwear_candidates, base_product, diversity_factor
            )
        else:
            # Base product is footwear - it becomes the footwear component
            pass
        
        # Select accessories (at least 1)
        accessory_candidates = candidates.get(ProductCategory.ACCESSORY, [])
        num_accessories = random.randint(1, min(3, len(accessory_candidates)))
        selected_accessories = self._select_multiple_items(
            accessory_candidates, base_product, diversity_factor, count=num_accessories
        )
        components.accessories = selected_accessories
        
        # Create outfit
        outfit = Outfit(
            base_product_sku=base_product.sku_id,
            base_product=base_product,
            components=components
        )
        
        # Calculate scores
        match_score, breakdown = self.calculate_match_score(outfit)
        outfit.scores = OutfitScores(
            match_score=match_score,
            breakdown=breakdown
        )
        
        # Generate reasoning
        outfit.reasoning = self._generate_reasoning(outfit)
        
        return outfit
    
    def _select_item(
        self,
        candidates: list[Product],
        base_product: Product,
        diversity_factor: float
    ) -> Optional[Product]:
        """
        Select a single item from candidates with diversity consideration.
        
        diversity_factor = 0.0: Always pick the best scored item
        diversity_factor = 0.5: Mix of best and random
        diversity_factor = 1.0: Fully random selection
        """
        if not candidates:
            return None
        
        # Score all candidates
        scored = []
        base_sku = base_product.sku_id
        
        for candidate in candidates:
            # Get color harmony score
            color_score = self.color_matrix.get(base_sku, {}).get(
                candidate.sku_id, 0.5
            )
            # Get style compatibility
            base_styles = self.product_styles.get(base_sku, [])
            cand_styles = self.product_styles.get(candidate.sku_id, [])
            style_score = self._calculate_style_compatibility(base_styles, cand_styles)
            
            # Combined score
            combined = (color_score * 0.6) + (style_score * 0.4)
            scored.append((candidate, combined))
        
        # Sort by score descending
        scored.sort(key=lambda x: x[1], reverse=True)
        
        # Apply diversity factor to selection
        if diversity_factor == 0 or len(scored) == 1:
            return scored[0][0]
        
        # Calculate selection index based on diversity
        max_index = min(len(scored) - 1, int(len(scored) * 0.5))  # Top 50%
        selection_index = int(max_index * diversity_factor)
        
        # Add some randomness
        random_offset = random.randint(0, max(1, int(max_index * 0.2)))
        final_index = min(selection_index + random_offset, len(scored) - 1)
        
        return scored[final_index][0]
    
    def _select_multiple_items(
        self,
        candidates: list[Product],
        base_product: Product,
        diversity_factor: float,
        count: int
    ) -> list[Product]:
        """Select multiple non-duplicate items from candidates."""
        if not candidates:
            return []
        
        selected = []
        remaining = candidates.copy()
        
        for _ in range(min(count, len(remaining))):
            item = self._select_item(remaining, base_product, diversity_factor)
            if item:
                selected.append(item)
                remaining = [c for c in remaining if c.sku_id != item.sku_id]
        
        return selected
    
    def _calculate_style_compatibility(
        self,
        styles_a: list[StyleType],
        styles_b: list[StyleType]
    ) -> float:
        """Calculate average style compatibility between two style lists."""
        if not styles_a or not styles_b:
            return 0.5
        
        scores = []
        for s_a in styles_a:
            for s_b in styles_b:
                scores.append(get_style_compatibility(s_a, s_b))
        
        return sum(scores) / len(scores) if scores else 0.5
    
    # =========================================================================
    # PHASE 3: SCORING
    # =========================================================================
    
    @timing_decorator
    def calculate_match_score(self, outfit: Outfit) -> tuple[float, ScoreBreakdown]:
        """
        Calculate comprehensive match score for an outfit.
        
        Score Breakdown with Weights:
        ┌─────────────────────┬────────┬───────────────────────────┐
        │ Component           │ Weight │ Description               │
        ├─────────────────────┼────────┼───────────────────────────┤
        │ color_harmony       │ 30%    │ How well colors work      │
        │ style_consistency   │ 25%    │ Style tag coherence       │
        │ occasion_fit        │ 20%    │ Occasion appropriateness  │
        │ season_match        │ 15%    │ Seasonal compatibility    │
        │ budget_alignment    │ 10%    │ Price spread consistency  │
        └─────────────────────┴────────┴───────────────────────────┘
        
        Args:
            outfit: The outfit to score
            
        Returns:
            tuple[float, ScoreBreakdown]: (overall_score, score_breakdown)
        """
        breakdown = ScoreBreakdown(
            color_harmony=self._score_color_harmony(outfit),
            style_consistency=self._score_style_consistency(outfit),
            occasion_fit=self._score_occasion_fit(outfit),
            season_match=self._score_season_match(outfit),
            budget_alignment=self._score_budget_alignment(outfit)
        )
        
        # Calculate weighted average
        match_score = (
            breakdown.color_harmony * 0.30 +
            breakdown.style_consistency * 0.25 +
            breakdown.occasion_fit * 0.20 +
            breakdown.season_match * 0.15 +
            breakdown.budget_alignment * 0.10
        )
        
        return match_score, breakdown
    
    def _score_color_harmony(self, outfit: Outfit) -> float:
        """
        Score the color harmony of an outfit.
        
        Calculates average pairwise color harmony between all items.
        """
        products = outfit.get_all_products()
        if len(products) < 2:
            return 1.0
        
        scores = []
        for i, prod_a in enumerate(products):
            for j, prod_b in enumerate(products):
                if i >= j:
                    continue
                
                harmony = self.color_matrix.get(prod_a.sku_id, {}).get(
                    prod_b.sku_id, 0.5
                )
                scores.append(harmony)
        
        return sum(scores) / len(scores) if scores else 0.5
    
    def _score_style_consistency(self, outfit: Outfit) -> float:
        """
        Score the style consistency of an outfit.
        
        Uses the style service to calculate outfit-level consistency.
        """
        return calculate_style_consistency(outfit)
    
    def _score_occasion_fit(self, outfit: Outfit) -> float:
        """
        Score how well the outfit fits typical occasions.
        
        Checks if items have compatible occasion tags.
        """
        products = outfit.get_all_products()
        if not products:
            return 0.5
        
        # Collect all occasions
        all_occasions = []
        for product in products:
            try:
                occasions = product.attributes.occasions
                all_occasions.extend(occasions)
            except AttributeError:
                pass
        
        if not all_occasions:
            return 0.7  # Default for untagged items
        
        # Check for occasion consistency
        from collections import Counter
        occasion_counts = Counter(all_occasions)
        
        if not occasion_counts:
            return 0.7
        
        # Score based on how many items share the same occasion
        most_common_count = occasion_counts.most_common(1)[0][1]
        total_items = len(products)
        
        return min(1.0, most_common_count / total_items + 0.3)
    
    def _score_season_match(self, outfit: Outfit) -> float:
        """
        Score seasonal compatibility of outfit items.
        
        Items tagged for the same season score higher.
        """
        products = outfit.get_all_products()
        if not products:
            return 0.5
        
        # Collect all seasons
        season_sets = []
        for product in products:
            try:
                seasons = set(product.attributes.seasons)
                if seasons:
                    season_sets.append(seasons)
            except AttributeError:
                pass
        
        if not season_sets:
            return 0.8  # Default for untagged items
        
        # Check for season overlap
        if len(season_sets) == 1:
            return 1.0
        
        # Calculate intersection ratio
        common_seasons = season_sets[0]
        for season_set in season_sets[1:]:
            common_seasons = common_seasons & season_set
        
        if Season.ALL_SEASON in common_seasons or common_seasons:
            return 1.0
        
        # Partial overlap
        return 0.6
    
    def _score_budget_alignment(self, outfit: Outfit) -> float:
        """
        Score how well-aligned the prices are within the outfit.
        
        Outfits with similar price-tier items score higher
        (avoids mixing $50 items with $5000 items).
        """
        products = outfit.get_all_products()
        prices = [p.price for p in products if p.price > 0]
        
        if len(prices) < 2:
            return 1.0
        
        # Calculate price spread
        min_price = min(prices)
        max_price = max(prices)
        
        if min_price == 0:
            return 0.7
        
        # Ratio of max to min price
        price_ratio = max_price / min_price
        
        # Score based on ratio
        if price_ratio <= 2:
            return 1.0
        elif price_ratio <= 3:
            return 0.9
        elif price_ratio <= 5:
            return 0.7
        elif price_ratio <= 10:
            return 0.5
        else:
            return 0.3
    
    # =========================================================================
    # REASONING GENERATION
    # =========================================================================
    
    def _generate_reasoning(self, outfit: Outfit) -> str:
        """
        Generate human-readable reasoning for the outfit.
        
        Creates a template-based explanation of why this outfit works.
        For more sophisticated reasoning, LLM integration can be added.
        """
        if not outfit.base_product:
            return "Outfit recommendation."
        
        base = outfit.base_product
        score = outfit.scores.match_score if outfit.scores else 0
        breakdown = outfit.scores.breakdown if outfit.scores else ScoreBreakdown()
        
        parts = []
        
        # Opening based on score
        if score >= 0.85:
            parts.append(f"Excellent pairing for the {base.title}.")
        elif score >= 0.7:
            parts.append(f"Great combination with the {base.title}.")
        else:
            parts.append(f"Complementary outfit featuring the {base.title}.")
        
        # Color commentary
        if breakdown.color_harmony >= 0.85:
            parts.append("The colors create a harmonious palette.")
        elif breakdown.color_harmony >= 0.7:
            parts.append("Colors work well together.")
        
        # Style commentary
        if breakdown.style_consistency >= 0.85:
            styles = self.product_styles.get(base.sku_id, [])
            if styles:
                style_name = styles[0].value.title()
                parts.append(f"Maintains a cohesive {style_name} aesthetic.")
        
        # Price summary
        total = outfit.total_price
        if total > 0:
            parts.append(f"Total: ₹{total:,.0f}")
        
        return " ".join(parts)
    
    # =========================================================================
    # MAIN RECOMMENDATION METHOD
    # =========================================================================
    
    @cached_recommendation(max_size=100)
    def recommend(
        self,
        base_product_sku: str,
        count: int = 5,
        preferences: Optional[dict] = None
    ) -> RecommendationResult:
        """
        Generate outfit recommendations for a base product.
        
        This is the main entry point for the recommendation engine.
        Results are cached for frequently requested products.
        
        Args:
            base_product_sku: SKU of the base product
            count: Number of outfits to generate (default 5)
            preferences: Optional user preferences dict
                - max_price: Maximum total outfit price
                - occasion: Target occasion
                - season: Target season
                - style_preference: List of preferred styles
                
        Returns:
            RecommendationResult with outfits and metadata
            
        Raises:
            ValueError: If base_product_sku is not found
            
        Example:
            >>> result = engine.recommend("FEAACKB108D2", count=5)
            >>> print(f"Generated {len(result.outfits)} outfits")
            >>> print(f"Processing time: {result.processing_time_ms:.2f}ms")
        """
        start_time = time.perf_counter()
        
        # Get base product
        base_product = self.get_product(base_product_sku)
        if not base_product:
            raise ValueError(f"Product not found: {base_product_sku}")
        
        # Phase 1: Fast filtering
        candidates = self.fast_filter_candidates(base_product)
        
        filter_stats = {
            "total_candidates": sum(len(v) for v in candidates.values()),
            "by_category": {k.value: len(v) for k, v in candidates.items()}
        }
        
        # Phase 2: Generate outfits
        outfits = self.generate_outfits(base_product, candidates, count)
        
        # Sort by score descending
        outfits.sort(key=lambda o: o.scores.match_score, reverse=True)
        
        # Calculate processing time
        elapsed_ms = (time.perf_counter() - start_time) * 1000
        
        return RecommendationResult(
            outfits=outfits,
            base_product=base_product,
            processing_time_ms=elapsed_ms,
            cache_hit=False,
            filter_stats=filter_stats
        )


# =============================================================================
# MODULE-LEVEL SINGLETON
# =============================================================================

_engine_instance: Optional[RecommendationEngine] = None


def get_recommendation_engine() -> Optional[RecommendationEngine]:
    """
    Get the global RecommendationEngine instance.
    
    Returns None if the engine hasn't been initialized.
    Use initialize_engine() to set up the engine first.
    
    Returns:
        RecommendationEngine or None
    """
    return _engine_instance


def initialize_engine(
    products: list[Product],
    color_matrix: Optional[dict[str, dict[str, float]]] = None,
    style_service: Optional[StyleService] = None
) -> RecommendationEngine:
    """
    Initialize the global RecommendationEngine instance.
    
    Should be called once at application startup after loading
    product data and pre-computing color matrix.
    
    Args:
        products: Product catalog
        color_matrix: Pre-computed color harmony matrix
        style_service: Style service instance
        
    Returns:
        The initialized RecommendationEngine
    """
    global _engine_instance
    _engine_instance = RecommendationEngine(
        products=products,
        color_matrix=color_matrix,
        style_service=style_service
    )
    return _engine_instance


# =============================================================================
# UNIT TESTS
# =============================================================================

def _run_tests():
    """
    Run unit tests for the recommendation engine.
    
    Note: Requires mock data to run properly.
    """
    print("=" * 60)
    print("RECOMMENDATION ENGINE - UNIT TESTS")
    print("=" * 60)
    
    # Test 1: FilterConfig defaults
    print("\n[TEST 1] FilterConfig")
    config = FilterConfig()
    assert config.min_color_harmony == 0.6
    assert config.max_price_ratio == 3.0
    print(f"  ✓ Default config: harmony={config.min_color_harmony}, price_ratio={config.max_price_ratio}")
    
    # Test 2: RecommendationResult
    print("\n[TEST 2] RecommendationResult")
    result = RecommendationResult(
        outfits=[],
        base_product=None,
        processing_time_ms=150.5
    )
    assert result.processing_time_ms == 150.5
    assert result.cache_hit == False
    print(f"  ✓ Result created: time={result.processing_time_ms}ms")
    
    # Test 3: ScoreBreakdown calculation
    print("\n[TEST 3] ScoreBreakdown")
    breakdown = ScoreBreakdown(
        color_harmony=0.9,
        style_consistency=0.8,
        occasion_fit=0.7,
        season_match=0.85,
        budget_alignment=0.9
    )
    expected = 0.9*0.3 + 0.8*0.25 + 0.7*0.2 + 0.85*0.15 + 0.9*0.1
    actual = breakdown.calculate_weighted_score()
    assert abs(actual - expected) < 0.001, f"Expected {expected}, got {actual}"
    print(f"  ✓ Weighted score: {actual:.3f}")
    
    print("\n" + "=" * 60)
    print("BASIC TESTS PASSED! ✓")
    print("(Full tests require product data)")
    print("=" * 60)


if __name__ == "__main__":
    _run_tests()
