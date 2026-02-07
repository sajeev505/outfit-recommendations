---
name: backend-architecture-outfit-recommendation
description: Comprehensive guide for building high-performance AI-powered outfit recommendation systems with sub-1s response times
version: 1.0
---

# Backend Architecture Skill: AI-Powered Outfit Recommendation System

## Core Architecture Principles

### 1. PERFORMANCE-FIRST DESIGN (< 1 Second Response Time)

**Critical Performance Strategies:**

#### A. Data Pre-Processing Layer
```
STRATEGY: Compute expensive operations ONCE at startup/build time
- Color extraction and harmony scoring (pre-computed)
- Style compatibility matrices (cached)
- Category relationship graphs (in-memory)
- Price tier clustering (indexed)
```

#### B. Caching Architecture
```
Multi-Layer Caching Strategy:

L1 - In-Memory Cache (Redis/Node Cache)
├── Hot outfit combinations (frequently requested)
├── Product metadata (colors, styles, attributes)
└── Compatibility scores between products

L2 - Pre-Generated Recommendations
├── Top 100 most popular base products → pre-computed outfits
├── Stored as JSON in database or file system
└── Generated during off-peak hours

L3 - Partial Result Caching
├── Cache intermediate scoring results
├── Store color harmony calculations
└── Keep category compatibility lookups
```

#### C. Hybrid AI Approach
```
SYNCHRONOUS (Real-time, < 200ms):
- Rule-based filtering (color, category, price)
- Pre-computed compatibility scores
- Mathematical scoring algorithms

ASYNCHRONOUS (Background processing):
- LLM-based style reasoning (for cache warming)
- Image analysis and color extraction
- Trend analysis and popularity scoring

RESULT: Primary response uses fast rules + cached AI insights
```

### 2. DATA MODELING

#### Product Schema
```typescript
interface Product {
  sku_id: string;
  title: string;
  category: ProductCategory; // top, bottom, footwear, accessory
  sub_category: string;
  
  // Pre-computed attributes (calculated once at data load)
  attributes: {
    colors: {
      primary: string;      // Hex color
      secondary?: string;
      accent?: string;
      colorFamily: ColorFamily; // e.g., 'warm', 'cool', 'neutral'
    };
    style: StyleType[];     // e.g., ['casual', 'streetwear']
    season: Season[];       // e.g., ['winter', 'fall']
    occasion: Occasion[];   // e.g., ['casual', 'semi-formal']
    priceRange: PriceRange; // 'budget', 'mid', 'premium', 'luxury'
  };
  
  // Compatibility scores (pre-computed)
  compatibilityIndex: {
    colorHarmony: Map<string, number>;    // sku_id -> score
    styleMatch: Map<string, number>;
    occasionFit: Map<string, number>;
  };
  
  price: number;
  brand: string;
  gender: string[];
  tags: string[];
  image_url: string;
}
```

#### Outfit Schema
```typescript
interface Outfit {
  outfit_id: string;
  base_product_sku: string;
  
  components: {
    top?: Product;
    bottom?: Product;
    footwear: Product;
    accessories: Product[];  // At least 1 required
  };
  
  scores: {
    match_score: number;      // Overall 0-1 score
    breakdown: {
      color_harmony: number;   // 0-1
      style_consistency: number; // 0-1
      occasion_fit: number;    // 0-1
      season_match: number;    // 0-1
      budget_alignment: number; // 0-1
    };
  };
  
  reasoning: string;          // AI-generated or template-based
  total_price: number;
  created_at: timestamp;
}
```

### 3. RECOMMENDATION ALGORITHM

#### Phase 1: Fast Filtering (< 50ms)
```python
def fast_filter_candidates(base_product, product_catalog):
    """
    Use rule-based filters to reduce 585 products to ~50-100 candidates
    """
    candidates = {
        'tops': [],
        'bottoms': [],
        'footwear': [],
        'accessories': []
    }
    
    # Filter by category compatibility
    for product in product_catalog:
        if is_category_compatible(base_product.category, product.category):
            # Filter by color harmony (pre-computed)
            if base_product.compatibilityIndex.colorHarmony[product.sku_id] > 0.6:
                # Filter by style match
                if has_style_overlap(base_product, product):
                    candidates[product.category].append(product)
    
    return candidates
```

#### Phase 2: Outfit Generation (< 100ms)
```python
def generate_outfits(base_product, candidates, count=5):
    """
    Create distinct outfit combinations using smart pairing
    """
    outfits = []
    
    # Strategy: Start with highest-scored items, ensure variety
    for i in range(count):
        outfit = create_outfit_combination(
            base_product,
            candidates,
            diversity_factor=i * 0.2  # Increase diversity for each outfit
        )
        outfits.append(outfit)
    
    return outfits
```

#### Phase 3: Scoring (< 50ms)
```python
def calculate_match_score(outfit):
    """
    Fast mathematical scoring using pre-computed values
    """
    scores = {
        'color_harmony': calculate_color_harmony(outfit),      # O(1) - lookup
        'style_consistency': calculate_style_consistency(outfit), # O(n) - n=4-6 items
        'occasion_fit': calculate_occasion_fit(outfit),        # O(1) - lookup
        'season_match': calculate_season_match(outfit),        # O(1) - lookup
        'budget_alignment': calculate_budget_spread(outfit),   # O(1) - math
    }
    
    # Weighted average
    match_score = (
        scores['color_harmony'] * 0.30 +
        scores['style_consistency'] * 0.25 +
        scores['occasion_fit'] * 0.20 +
        scores['season_match'] * 0.15 +
        scores['budget_alignment'] * 0.10
    )
    
    return match_score, scores
```

### 4. COLOR HARMONY SYSTEM

#### Pre-Computation Strategy
```python
# Run ONCE at startup or data load
def build_color_compatibility_matrix():
    """
    Extract colors from all products and compute harmony scores
    """
    color_matrix = {}
    
    for product_a in products:
        color_matrix[product_a.sku_id] = {}
        
        for product_b in products:
            # Calculate harmony score using color theory
            score = compute_color_harmony(
                product_a.attributes.colors,
                product_b.attributes.colors
            )
            color_matrix[product_a.sku_id][product_b.sku_id] = score
    
    return color_matrix  # Store in Redis or in-memory

def compute_color_harmony(colors_a, colors_b):
    """
    Use color theory: complementary, analogous, triadic, neutral harmony
    """
    # Convert hex to HSL
    hsl_a = hex_to_hsl(colors_a.primary)
    hsl_b = hex_to_hsl(colors_b.primary)
    
    # Check harmony rules
    hue_diff = abs(hsl_a.hue - hsl_b.hue)
    
    scores = []
    
    # Complementary (opposite on color wheel)
    if 150 <= hue_diff <= 210:
        scores.append(0.9)
    
    # Analogous (adjacent on color wheel)
    if hue_diff <= 60:
        scores.append(0.85)
    
    # Neutral harmony (one is neutral)
    if is_neutral(hsl_a) or is_neutral(hsl_b):
        scores.append(0.95)
    
    # Monochromatic (same hue, different saturation/lightness)
    if hue_diff <= 15:
        scores.append(0.8)
    
    return max(scores) if scores else 0.5
```

### 5. STYLE COMPATIBILITY SYSTEM

```python
# Pre-defined style compatibility matrix
STYLE_COMPATIBILITY = {
    'streetwear': {
        'compatible': ['casual', 'athletic', 'urban'],
        'neutral': ['smart-casual'],
        'incompatible': ['formal', 'business', 'luxury']
    },
    'formal': {
        'compatible': ['business', 'smart-casual', 'luxury'],
        'neutral': ['classic'],
        'incompatible': ['streetwear', 'athletic', 'grunge']
    },
    # ... more style mappings
}

def calculate_style_consistency(outfit):
    """
    Check if all items share compatible style tags
    """
    all_styles = []
    for item in outfit.components.values():
        if isinstance(item, list):  # accessories
            for acc in item:
                all_styles.extend(acc.attributes.style)
        elif item:
            all_styles.extend(item.attributes.style)
    
    # Calculate pairwise compatibility
    compatibility_scores = []
    for style_a in all_styles:
        for style_b in all_styles:
            if style_a != style_b:
                score = get_style_compatibility(style_a, style_b)
                compatibility_scores.append(score)
    
    return sum(compatibility_scores) / len(compatibility_scores)

def get_style_compatibility(style_a, style_b):
    """O(1) lookup from pre-defined matrix"""
    if style_b in STYLE_COMPATIBILITY[style_a]['compatible']:
        return 1.0
    elif style_b in STYLE_COMPATIBILITY[style_a]['neutral']:
        return 0.7
    else:
        return 0.3
```

### 6. API DESIGN

#### Endpoint Structure
```
POST /api/v1/recommendations/generate
Content-Type: application/json

Request:
{
  "base_product_sku": "PMUMYUKET945",
  "preferences": {
    "max_price": 15000,
    "occasion": "casual",
    "season": "winter",
    "style_preference": ["streetwear", "casual"]
  },
  "count": 5
}

Response (< 1 second):
{
  "request_id": "req_abc123",
  "base_product": { /* product details */ },
  "outfits": [
    {
      "outfit_id": "outfit_1",
      "match_score": 0.87,
      "components": {
        "base": { /* base product */ },
        "top": { /* product */ },
        "bottom": { /* product */ },
        "footwear": { /* product */ },
        "accessories": [{ /* product */ }]
      },
      "score_breakdown": {
        "color_harmony": 0.92,
        "style_consistency": 0.85,
        "occasion_fit": 0.90,
        "season_match": 0.88,
        "budget_alignment": 0.80
      },
      "reasoning": "This outfit combines complementary colors...",
      "total_price": 12500
    }
    // ... 4 more outfits
  ],
  "processing_time_ms": 234,
  "cache_hit": false
}
```

### 7. IMPLEMENTATION CHECKLIST

#### Performance Optimization
- [ ] Implement in-memory product catalog (load once at startup)
- [ ] Pre-compute color compatibility matrix
- [ ] Pre-compute style compatibility scores
- [ ] Build category relationship graph
- [ ] Implement Redis/in-memory caching for hot requests
- [ ] Pre-generate outfits for top 100 base products
- [ ] Add request timing/monitoring

#### Core Features
- [ ] Product data loader and parser
- [ ] Color extraction from product metadata/tags
- [ ] Style tag normalization
- [ ] Fast filtering algorithm
- [ ] Outfit combination generator
- [ ] Scoring system (all 5 dimensions)
- [ ] Diversity/variety enforcement
- [ ] API endpoint with validation

#### AI Enhancement (Optional - can be async)
- [ ] LLM-based reasoning generation (cache results)
- [ ] Image-based color extraction (pre-process)
- [ ] Trend analysis for popularity scoring
- [ ] User feedback learning loop

### 8. TECHNOLOGY RECOMMENDATIONS

#### Backend Framework
```
Fast Options:
- Node.js + Express (with clustering)
- Python + FastAPI (async support)
- Go + Gin (extreme performance)

Recommended: FastAPI (Python)
- Fast async support
- Easy data science library integration
- Type safety with Pydantic
- Auto API documentation
```

#### Database/Storage
```
Primary Data: PostgreSQL or MongoDB
- Store product catalog
- Store pre-generated outfits
- Store user preferences

Caching: Redis
- Hot outfit combinations
- Compatibility matrices
- Session data

In-Memory: Python dictionaries / Node.js Map
- Product catalog (loaded at startup)
- Compatibility scores
- Lookup tables
```

#### AI/ML
```
Synchronous (Fast):
- NumPy for color math
- Scikit-learn for clustering
- Custom rule-based algorithms

Asynchronous (Quality):
- OpenAI API for reasoning generation
- Anthropic Claude for style analysis
- Background workers for cache warming
```

### 9. SCALING STRATEGIES

#### Horizontal Scaling
```
Load Balancer
    ├── API Server 1 (shared Redis)
    ├── API Server 2 (shared Redis)
    └── API Server 3 (shared Redis)
            ├── Shared PostgreSQL
            └── Shared Redis Cache
```

#### Vertical Optimization
```
1. Product Catalog: 585 products = ~2MB in memory
2. Compatibility Matrix: 585 × 585 = ~1.3MB floats
3. Total Memory: < 10MB for core data
4. Can easily handle 1000+ req/sec on single instance
```

### 10. TESTING STRATEGY

```python
# Performance Test
def test_response_time():
    start = time.time()
    response = generate_recommendations("PMUMYUKET945")
    elapsed = time.time() - start
    
    assert elapsed < 1.0, f"Response took {elapsed}s, must be < 1s"

# Quality Test
def test_outfit_diversity():
    outfits = generate_recommendations("PMUMYUKET945", count=5)
    
    # Check all outfits are different
    outfit_hashes = [hash_outfit(o) for o in outfits]
    assert len(set(outfit_hashes)) == 5, "Outfits must be distinct"
    
# Validity Test
def test_outfit_completeness():
    outfits = generate_recommendations("PMUMYUKET945")
    
    for outfit in outfits:
        assert outfit.components.footwear is not None
        assert len(outfit.components.accessories) >= 1
        assert outfit.match_score >= 0 and outfit.match_score <= 1
```

## SUCCESS METRICS

**Performance:**
- 95th percentile response time < 800ms
- 99th percentile response time < 1000ms

**Quality:**
- Match scores > 0.7 for all generated outfits
- All outfits have distinct combinations
- Color harmony score > 0.6

**Scalability:**
- Handle 100 concurrent requests
- Cache hit rate > 60% in production
- Cold start time < 5 seconds

## COMMON PITFALLS TO AVOID

1. ❌ Running AI inference synchronously on every request
2. ❌ Loading product data from database on each request
3. ❌ Computing color harmony in real-time
4. ❌ Not caching frequently requested combinations
5. ❌ Creating too similar outfits (lack of diversity)
6. ❌ Not pre-computing expensive operations
7. ❌ Complex database queries during recommendation generation
8. ❌ Not monitoring/logging actual response times

## RECOMMENDED DEVELOPMENT SEQUENCE

1. **Week 1 - Foundation**
   - Data modeling and loading
   - Basic filtering and combination logic
   - Simple scoring system

2. **Week 2 - Performance**
   - Pre-computation layer
   - Caching implementation
   - Response time optimization

3. **Week 3 - Quality**
   - Advanced scoring algorithms
   - Diversity enforcement
   - AI reasoning (async)

4. **Week 4 - Polish**
   - API documentation
   - Testing and validation
   - Deployment preparation
