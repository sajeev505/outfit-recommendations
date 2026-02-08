# Outfit Recommender System

A production-grade outfit recommendation engine that generates stylistically coherent outfit combinations from a product catalog. Built with a hybrid AI architecture combining deterministic algorithms for sub-second responses with optional LLM enhancement for richer explanations.

The system solves the **"what goes with this?"** problem in fashion e-commerce. Given any product from the catalog, it recommends complete outfits that work together in terms of **color harmony, style consistency, occasion fit, and budget alignment**. The recommendation engine processes 585 products and generates scored outfit combinations in under 1 second.

**Key Features:**
- 🎨 **Color Harmony Scoring**: HSL-based complementary, analogous, and neutral color matching
- 👔 **Style Compatibility**: 10 style types with weighted compatibility matrix
- ⚡ **Sub-second Response**: Pre-computed matrices and intelligent caching
- 🤖 **Hybrid AI**: Optional GPT/Claude integration for enhanced reasoning
- 📊 **Multi-factor Scoring**: Color (30%) + Style (25%) + Occasion (20%) + Season (15%) + Budget (10%)

**Tech Stack:**
| Layer | Technology |
|-------|------------|
| Backend | Python 3.11+, FastAPI, Pydantic v2 |
| Frontend | React 18, TypeScript, Vite |
| Caching | Redis (primary) / In-memory (fallback) |
| AI | OpenAI GPT-4/3.5, Anthropic Claude, Template fallback |
| Testing | Pytest, Locust |

---

## Table of Contents

1. [Architecture](#architecture)
2. [Recommendation Logic](#recommendation-logic)
3. [Performance Strategy](#performance-strategy)
4. [AI Usage](#ai-usage)
5. [How to Run](#how-to-run)
6. [API Documentation](#api-documentation)
7. [Assumptions & Trade-offs](#assumptions--trade-offs)
8. [Future Enhancements](#future-enhancements)

---

## Architecture

### System Design

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              CLIENT (React + Vite)                          │
│  ┌─────────────┐  ┌──────────────────┐  ┌────────────────────────────────┐  │
│  │ ProductSearch│  │ OutfitCarousel   │  │ ScoreBreakdown                 │  │
│  │ Component    │  │ Component        │  │ Component                      │  │
│  └──────┬──────┘  └────────┬─────────┘  └────────────────────────────────┘  │
│         │                  │                                                 │
│         └──────────────────┼─────────────────────────────────────────────────┤
│                            │                                                 │
│                            ▼                                                 │
│                   ┌────────────────┐                                         │
│                   │   API Service  │  (axios, error handling)                │
└───────────────────┴────────┬───────┴─────────────────────────────────────────┘
                             │
                             │ HTTP/REST
                             ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                           BACKEND (FastAPI)                                  │
│                                                                              │
│  ┌────────────────────────────────────────────────────────────────────────┐  │
│  │                        API Layer (routes.py)                           │  │
│  │   POST /api/v1/recommendations/generate                                │  │
│  │   GET  /api/v1/products/{sku}                                          │  │
│  │   GET  /api/v1/health                                                  │  │
│  └────────────────────────────────────────────────────────────────────────┘  │
│                                    │                                         │
│                                    ▼                                         │
│  ┌─────────────────────────────────────────────────────────────────────────┐ │
│  │                    RECOMMENDATION ENGINE                                │ │
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────────┐ │ │
│  │  │ Fast Filter │→ │ Generate    │→ │ Calculate   │→ │ AI Reasoning    │ │ │
│  │  │ Candidates  │  │ Outfits     │  │ Scores      │  │ (async)         │ │ │
│  │  │ <50ms       │  │ <100ms      │  │ <50ms       │  │ background      │ │ │
│  │  └─────────────┘  └─────────────┘  └─────────────┘  └─────────────────┘ │ │
│  └─────────────────────────────────────────────────────────────────────────┘ │
│                                    │                                         │
│          ┌─────────────────────────┼─────────────────────────┐               │
│          ▼                         ▼                         ▼               │
│  ┌───────────────┐        ┌───────────────┐        ┌───────────────┐         │
│  │ ColorService  │        │ StyleService  │        │  AI Service   │         │
│  │ - HSL convert │        │ - Compat matrix│       │ - OpenAI      │         │
│  │ - Harmony calc│        │ - Extraction   │       │ - Anthropic   │         │
│  │ - Pre-compute │        │ - Consistency  │       │ - Templates   │         │
│  └───────────────┘        └───────────────┘        └───────────────┘         │
│          │                         │                         │               │
│          └─────────────────────────┴─────────────────────────┘               │
│                                    │                                         │
│                                    ▼                                         │
│  ┌─────────────────────────────────────────────────────────────────────────┐ │
│  │                         CACHE LAYER                                     │ │
│  │   ┌──────────────────┐              ┌──────────────────┐                │ │
│  │   │   Redis (prod)   │   fallback   │  In-Memory       │                │ │
│  │   │   - persistent   │ ───────────► │  - session-only  │                │ │
│  │   │   - distributed  │              │  - single node   │                │ │
│  │   └──────────────────┘              └──────────────────┘                │ │
│  └─────────────────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────────────────┘
```

### Data Flow: Request → Filter → Score → AI → Response

```mermaid
sequenceDiagram
    participant Client
    participant API
    participant Engine
    participant Cache
    participant AI

    Client->>API: POST /recommendations/generate
    API->>Cache: Check cache(sku + preferences)
    
    alt Cache Hit
        Cache-->>API: Cached outfits
        API-->>Client: Response (<50ms)
    else Cache Miss
        API->>Engine: recommend(sku, count=5)
        
        Note over Engine: Phase 1: Fast Filter (<50ms)
        Engine->>Engine: Filter 585 → 50-100 candidates
        Engine->>Engine: Color harmony >= 0.6
        Engine->>Engine: Style overlap check
        Engine->>Engine: Price ratio <= 3x
        
        Note over Engine: Phase 2: Generate (<100ms)
        Engine->>Engine: Create 5 diverse outfits
        Engine->>Engine: Diversity factor: 0.0 → 0.8
        
        Note over Engine: Phase 3: Score (<50ms)
        Engine->>Engine: Calculate match_score
        Engine->>Engine: Generate template reasoning
        
        Engine-->>API: 5 scored outfits
        API->>Cache: Store result (TTL: 5min)
        API-->>Client: Response (<1s total)
        
        Note over AI: Async Enhancement
        API-)AI: Warm cache with AI reasoning
        AI-)Cache: Store enhanced reasoning
    end
```

### Why Hybrid AI Approach?

| Approach | Response Time | Cost | Quality |
|----------|--------------|------|---------|
| **Pure LLM** | 2-5s | $$$$ | High reasoning quality |
| **Pure Deterministic** | <200ms | Free | Mechanical explanations |
| **Hybrid (Our Approach)** | <1s sync, async enhancement | $ | Best of both worlds |

**How it works:**
1. **Sync path**: Deterministic scoring + template reasoning → instant response
2. **Async path**: Background worker pre-generates AI reasoning for popular items
3. **Fallback chain**: GPT → Claude → Templates (always available)
4. **Budget protection**: Daily cost cap prevents runaway API costs

---

## Recommendation Logic

### Color Harmony Algorithm

The color service converts colors to **HSL (Hue, Saturation, Lightness)** and calculates harmony based on angular distance on the color wheel:

```
                         RED (0°)
                           ●
                     ╱           ╲
             MAGENTA●               ●ORANGE
                   │                 │
            PURPLE ●                 ● YELLOW
                   │                 │
              BLUE ●─────────────────● LIME
                   │                 │
              CYAN ●                 ● GREEN
                     ╲           ╱
                           ●
                        TEAL (180°)
```

| Harmony Type | Hue Difference | Score | Example |
|--------------|----------------|-------|---------|
| **Neutral** | N/A (B/W/Gray) | 0.95 | Navy + White |
| **Complementary** | 150° - 210° | 0.90 | Blue + Orange |
| **Analogous** | 0° - 60° | 0.85 | Red + Orange |
| **Monochromatic** | 0° - 15° | 0.80 | Light Blue + Navy |
| **Split-Complement** | 120° - 150° | 0.75 | Blue + Red-Orange |
| **Triadic** | 110° - 130° | 0.70 | Red + Yellow + Blue |
| **Default** | Other | 0.50 | Non-harmonious |

**Example Calculation:**
```python
# Navy (#000080) → HSL(240°, 1.0, 0.25)
# Orange (#FFA500) → HSL(39°, 1.0, 0.5)
# Hue difference: |240 - 39| = 201° (or 360-201 = 159°)
# Since 150° <= 159° <= 210° → Complementary → Score: 0.90
```

### Style Compatibility Matrix

10 supported style types with pairwise compatibility scores:

```
           CAS  STR  ATH  FOR  LUX  MIN  GRN  VIN  PRE  BOH
Casual     1.0  0.8  0.7  0.4  0.5  0.7  0.5  0.6  0.6  0.6
Streetwear 0.8  1.0  0.7  0.3  0.5  0.6  0.6  0.5  0.4  0.5
Athletic   0.7  0.7  1.0  0.2  0.3  0.5  0.4  0.3  0.4  0.4
Formal     0.4  0.3  0.2  1.0  0.9  0.7  0.2  0.5  0.7  0.3
Luxury     0.5  0.5  0.3  0.9  1.0  0.8  0.2  0.6  0.6  0.4
Minimalist 0.7  0.6  0.5  0.7  0.8  1.0  0.3  0.5  0.6  0.5
Grunge     0.5  0.6  0.4  0.2  0.2  0.3  1.0  0.7  0.3  0.5
Vintage    0.6  0.5  0.3  0.5  0.6  0.5  0.7  1.0  0.6  0.7
Preppy     0.6  0.4  0.4  0.7  0.6  0.6  0.3  0.6  1.0  0.4
Bohemian   0.6  0.5  0.4  0.3  0.4  0.5  0.5  0.7  0.4  1.0
```

**Style Weight System:**
- **Dominant styles** (Formal, Luxury): Weight 0.8 - override other styles
- **Flexible styles** (Casual, Minimalist): Weight 0.4 - blend well
- **Neutral items**: Compatible with most styles

### Scoring Algorithm Breakdown

Each outfit receives a **match_score** (0.0-1.0) calculated as:

```
match_score = (
    color_harmony       × 0.30 +
    style_consistency   × 0.25 +
    occasion_fit        × 0.20 +
    season_match        × 0.15 +
    budget_alignment    × 0.10
)
```

| Component | Weight | Calculation |
|-----------|--------|-------------|
| **Color Harmony** | 30% | Average pairwise HSL harmony across all items |
| **Style Consistency** | 25% | Overlap ratio of style tags + compatibility matrix |
| **Occasion Fit** | 20% | Most common occasion tag coverage ratio |
| **Season Match** | 15% | Intersection of season tags (ALL_SEASON = 1.0) |
| **Budget Alignment** | 10% | Price ratio score (≤2x=1.0, ≤5x=0.7, >10x=0.3) |

### Diversity Enforcement Mechanism

To avoid recommending 5 identical "best" outfits, the engine uses a **diversity factor**:

```python
for i in range(5):  # Generate 5 outfits
    diversity_factor = min(i * 0.2, 0.8)  # 0.0, 0.2, 0.4, 0.6, 0.8
    
    # Selection shifts from "pick best" to "pick varied"
    # diversity_factor=0.0: Top scorer always
    # diversity_factor=0.8: Random from top 50%
```

This ensures:
- **Outfit 1**: Optimal combination (best scores)
- **Outfit 2-3**: High-quality alternatives
- **Outfit 4-5**: Exploratory/creative options

---

## Performance Strategy

### What is Cached?

| Cache Key Pattern | Content | TTL |
|-------------------|---------|-----|
| `outfit:{sku}:default` | 5 outfit recommendations | 5 min |
| `outfit:{sku}:{pref_hash}` | Recommendations with preferences | 5 min |
| `color_matrix` | Full 585×585 color harmony matrix | 1 hour |
| `product:{sku}` | Individual product data | 1 hour |
| `ai_reasoning:outfit:{id}` | AI-generated reasoning | 1 hour |
| `hot_products` | Most-requested SKUs list | 5 min |

### Pre-computation Strategy

At application startup:

```python
# 1. Load 585 products from JSON
products = load_products("data/products_clean.json")

# 2. Build color compatibility matrix (O(n²) = 342,225 pairs)
color_matrix = color_service.build_color_compatibility_matrix(products)
# Time: ~2-3 seconds at startup

# 3. Pre-extract styles for all products
product_styles = {p.sku_id: extract_styles(p) for p in products}

# 4. Build category indexes
products_by_category = defaultdict(list)
for p in products:
    products_by_category[p.computed_category].append(p)
```

**Result**: All lookups during recommendation are O(1) dictionary accesses.

### Background AI Enhancement

```python
class CacheWarmer:
    """Background worker to pre-generate AI reasoning."""
    
    async def warm_popular_products(self):
        # 1. Get top 20 most-requested products
        hot_products = await analytics.get_hot_products(limit=20)
        
        for sku in hot_products:
            # 2. Check if reasoning already cached
            if cache.exists(f"ai_reasoning:{sku}"):
                continue
            
            # 3. Generate recommendations
            outfits = engine.recommend(sku, count=3)
            
            # 4. Get AI reasoning (async, non-blocking)
            for outfit in outfits:
                reasoning = await ai_service.generate_outfit_reasoning(outfit)
                cache.set(f"ai_reasoning:outfit:{outfit.id}", reasoning)
            
            # 5. Rate limit: 0.5s between products
            await asyncio.sleep(0.5)
```

### Response Time Metrics

| Phase | Target | Typical |
|-------|--------|---------|
| Cache lookup | <5ms | 1-2ms |
| Fast filter | <50ms | 15-30ms |
| Outfit generation | <100ms | 40-60ms |
| Score calculation | <50ms | 20-30ms |
| **Total (cache miss)** | **<200ms** | **80-120ms** |
| **Total (cache hit)** | **<10ms** | **2-5ms** |

---

## AI Usage

### Which AI Models and Why

| Model | Use Case | Why |
|-------|----------|-----|
| **GPT-3.5-turbo** | Primary reasoning | Fast, cheap ($0.002/1K tokens), good quality |
| **GPT-4-turbo** | Premium reasoning | Higher quality for complex outfits |
| **Claude 3.5 Sonnet** | Alternative/fallback | Different perspective, good fashion knowledge |
| **Template** | Cost-free fallback | Always available, instant, predictable |

### When AI Runs (Sync vs Async)

```
┌─────────────────────────────────────────────────────────────────┐
│                     REQUEST FLOW                                 │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  User Request ──► Sync Scoring ──► Template Reasoning ──► Response
│       │                                    │                     │
│       │                                    │                     │
│       └──────────────────────────────────► │                     │
│                                            ▼                     │
│                               [Background Queue]                 │
│                                            │                     │
│                                            ▼                     │
│                               AI Reasoning (async)               │
│                                            │                     │
│                                            ▼                     │
│                               Cache Update                       │
│                                            │                     │
│                     Next Request ◄─────────┘                     │
└─────────────────────────────────────────────────────────────────┘
```

**Sync (in request path):**
- Deterministic scoring
- Template-based reasoning
- Cache operations

**Async (background):**
- AI reasoning generation
- Cache warming
- Analytics processing

### Fallback Strategy

```python
def get_provider():
    # 1. Check budget
    if cost_tracker.daily_cost >= daily_budget:
        return TemplateProvider()  # Free fallback
    
    # 2. Try configured provider
    if openai_available:
        return OpenAIProvider()
    
    if anthropic_available:
        return AnthropicProvider()
    
    # 3. Always have templates
    return TemplateProvider()
```

### Cost Optimization

| Strategy | Savings |
|----------|---------|
| **Template-first for simple requests** | 70% of requests use free templates |
| **Daily budget cap** | $10/day default prevents runaway costs |
| **Background batch processing** | Amortize API calls across users |
| **5-minute caching** | Cache hit rate ~60-80% |
| **Short prompts** | <200 tokens input, <150 tokens output |

**Estimated monthly cost** (10K requests/day): $15-30

---

## How to Run

### Prerequisites

- **Python 3.11+**
- **Node.js 18+**
- **Docker** (optional, for Redis)
- **Git**

### Installation

```bash
# Clone the repository
git clone <repository-url>
cd outfit-recommender

# Create Python virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac
```

### Environment Setup

Create `.env` in `/backend`:

```bash
# AI Configuration (optional)
AI_PROVIDER=template                    # 'openai', 'anthropic', or 'template'
OPENAI_API_KEY=sk-...                   # Optional: for GPT
ANTHROPIC_API_KEY=sk-ant-...            # Optional: for Claude
AI_TIMEOUT=2.0
AI_DAILY_BUDGET=10.0

# Redis (optional)
REDIS_HOST=localhost
REDIS_PORT=6379

# Server
HOST=0.0.0.0
PORT=8000
DEBUG=true
```

### Running Backend

```bash
cd backend

# Install dependencies
pip install -r requirements.txt

# Start the server
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Or with auto-reload for development
python -m uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`
Swagger docs at `http://localhost:8000/docs`

### Running Frontend

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

The frontend will be available at `http://localhost:5173`

### Running Redis (Optional)

```bash
# Using Docker Compose
docker-compose up -d redis

# Verify Redis is running
docker ps
```

### Running Tests

```bash
cd backend

# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/test_color_service.py -v

# Run performance tests
pytest tests/performance/ -v
```

---

## API Documentation

### Generate Recommendations

**POST** `/api/v1/recommendations/generate`

```bash
curl -X POST http://localhost:8000/api/v1/recommendations/generate \
  -H "Content-Type: application/json" \
  -d '{
    "base_product_sku": "FEAACKB108D2",
    "count": 5,
    "preferences": {
      "max_price": 50000,
      "occasion": "casual",
      "style_preference": ["streetwear"]
    }
  }'
```

**Response:**

```json
{
  "request_id": "req_abc123",
  "base_product": {
    "sku_id": "FEAACKB108D2",
    "title": "Air Jordan 1 Retro High OG",
    "price": 16995,
    "computed_category": "FOOTWEAR"
  },
  "outfits": [
    {
      "outfit_id": "outfit_001",
      "components": {
        "top": {
          "sku_id": "FEAACSU208D1",
          "title": "Supreme Box Logo Tee",
          "price": 12500
        },
        "bottom": null,
        "footwear": null,
        "accessories": [
          {
            "sku_id": "FEAAWAT108D1",
            "title": "Casio G-Shock Watch",
            "price": 8999
          }
        ]
      },
      "scores": {
        "match_score": 0.847,
        "breakdown": {
          "color_harmony": 0.90,
          "style_consistency": 0.85,
          "occasion_fit": 0.80,
          "season_match": 0.75,
          "budget_alignment": 0.90
        }
      },
      "reasoning": "Excellent pairing with the Air Jordan 1. The colors create a harmonious palette with classic streetwear aesthetics."
    }
  ],
  "processing_time_ms": 87.4,
  "cache_hit": false
}
```

### Get Product

**GET** `/api/v1/products/{sku}`

```bash
curl http://localhost:8000/api/v1/products/FEAACKB108D2
```

### List Products

**GET** `/api/v1/products?skip=0&limit=20&category=FOOTWEAR`

```bash
curl "http://localhost:8000/api/v1/products?limit=10&category=TOP"
```

### Health Check

**GET** `/api/v1/health`

```bash
curl http://localhost:8000/api/v1/health
```

**Response:**
```json
{
  "status": "healthy",
  "engine_initialized": true,
  "product_count": 585,
  "cache_backend": "redis",
  "ai_provider": "template"
}
```

### Error Codes

| Status | Description |
|--------|-------------|
| `200` | Success |
| `404` | Product not found |
| `422` | Validation error (invalid SKU, bad count) |
| `500` | Internal server error |

---

## Assumptions & Trade-offs

### What Was Simplified

| Area | Simplification | Production Improvement |
|------|---------------|------------------------|
| **User preferences** | Limited to occasion/style/price | Full preference profiles, history-based |
| **Bottoms** | Limited catalog (2 items) | Expand product sourcing |
| **AI reasoning** | Template fallback, 2s timeout | Dedicated AI service, pre-generation |
| **Auth** | None (open API) | JWT, rate limiting per user |
| **Analytics** | Basic request counting | Full funnel tracking, A/B testing |

### What Would Improve with More Time

1. **Personalization engine**: Learn from user clicks, purchases, dwell time
2. **Image-based color extraction**: Use CV to extract colors from product images
3. **Trend awareness**: Incorporate seasonal fashion trends
4. **Size/fit matching**: Ensure recommended items available in user's size
5. **Real-time inventory**: Filter out-of-stock items
6. **Multi-language support**: Reasoning in user's preferred language

### Known Limitations

- **Limited bottoms**: Only 2 bottom products in catalog
- **Color extraction**: 44% products have "unknown" color (relies on text extraction)
- **Cold start**: First request after restart takes 3-4 seconds (matrix building)
- **Single region**: No CDN or multi-region deployment

---

## Future Enhancements

### Short-term (1-2 months)

1. **Visual similarity matching** - Use image embeddings to find visually similar items
2. **Occasion auto-detection** - Infer occasion from user context (time, location)
3. **Price optimization** - Suggest budget-friendly alternatives
4. **Wishlist integration** - "Add entire outfit to cart"

### Medium-term (3-6 months)

5. **User modeling** - Build preference profiles from behavior
6. **A/B testing framework** - Test different scoring weights
7. **Mobile app** - React Native port with offline support
8. **Social features** - Share outfits, get community feedback

### Long-term (6-12 months)

9. **Generative outfit images** - Use Stable Diffusion to visualize complete outfits
10. **Voice interface** - "What should I wear to a summer wedding?"

---

## Project Structure

```
outfit-recommender/
├── backend/
│   ├── app/
│   │   ├── api/              # FastAPI routes
│   │   ├── core/             # Cache, config
│   │   ├── models/           # Pydantic models
│   │   └── services/         # Business logic
│   │       ├── color_service.py
│   │       ├── style_service.py
│   │       ├── recommendation_service.py
│   │       └── ai_service.py
│   ├── tests/                # Pytest test suite
│   ├── main.py               # FastAPI app entry
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/       # React components
│   │   ├── pages/            # Route pages
│   │   ├── services/         # API client
│   │   └── types.ts          # TypeScript types
│   └── package.json
├── data/
│   └── products_clean.json   # Product catalog
├── docker-compose.yml        # Redis setup
└── README.md
```

---

## License

MIT License

---

*Built with ❤️ for Culture Circle*
