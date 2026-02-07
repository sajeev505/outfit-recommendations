# QUICK REFERENCE CHEAT SHEET
## Culture Circle Outfit Recommendation System

---

## 📋 PROJECT AT A GLANCE

**Goal:** AI-powered outfit recommendation system with <1s response time

**Tech Stack:**
- Backend: Python 3.11+ | FastAPI | Pydantic | Redis
- Frontend: React | TypeScript | Vite | TailwindCSS
- AI: OpenAI GPT-4 / Anthropic Claude (async)
- Data: 585 products from Excel

**Key Requirements:**
- ✅ Generate complete outfits (top, bottom, footwear, accessory)
- ✅ Response time < 1 second
- ✅ Distinct outfit variations
- ✅ Score-based ranking (0-1 scale)
- ✅ Professional design (not generic AI)

---

## 🏗️ SYSTEM ARCHITECTURE

```
┌─────────────┐
│   Request   │
│  (base SKU) │
└──────┬──────┘
       │
       v
┌─────────────────┐
│  Fast Filter    │ ← Pre-computed color matrix
│  (50ms)         │ ← In-memory product catalog
└──────┬──────────┘
       │
       v
┌─────────────────┐
│ Generate        │
│ Combinations    │ ← Ensure diversity
│ (100ms)         │
└──────┬──────────┘
       │
       v
┌─────────────────┐
│ Calculate       │ ← 5 scoring dimensions
│ Scores          │ ← Weighted average
│ (50ms)          │
└──────┬──────────┘
       │
       v
┌─────────────────┐
│ Attach AI       │ ← From cache (if available)
│ Reasoning       │ ← Or template fallback
│ (50ms)          │
└──────┬──────────┘
       │
       v
┌─────────────────┐
│  Response       │ ⏱️ Total: ~250-400ms
│  (JSON)         │
└─────────────────┘

Background Worker (Async):
┌─────────────────┐
│ Generate AI     │ → Cache for future requests
│ Reasoning       │
│ (2-5s)          │
└─────────────────┘
```

---

## 🎯 KEY ALGORITHMS

### 1. Color Harmony Scoring
```python
def compute_color_harmony(color1, color2) -> float:
    # Convert hex → HSL
    hsl1 = hex_to_hsl(color1)
    hsl2 = hex_to_hsl(color2)
    
    hue_diff = abs(hsl1.hue - hsl2.hue)
    
    # Scoring rules:
    if 150 <= hue_diff <= 210:
        return 0.9  # Complementary
    elif hue_diff <= 60:
        return 0.85  # Analogous
    elif is_neutral(hsl1) or is_neutral(hsl2):
        return 0.95  # Neutral harmony
    elif hue_diff <= 15:
        return 0.8  # Monochromatic
    else:
        return 0.5  # No strong harmony
```

### 2. Match Score Calculation
```python
match_score = (
    color_harmony * 0.30 +
    style_consistency * 0.25 +
    occasion_fit * 0.20 +
    season_match * 0.15 +
    budget_alignment * 0.10
)
```

### 3. Diversity Enforcement
```python
# Don't always pick top-scored items
for i in range(outfit_count):
    diversity_factor = i * 0.2
    
    # Add randomness proportional to diversity
    item = select_with_diversity(
        candidates,
        diversity_factor
    )
```

---

## 📊 DATA MODEL

### Product
```typescript
{
  sku_id: string,
  title: string,
  category: "top" | "bottom" | "footwear" | "accessory",
  price: number,
  attributes: {
    colors: {
      primary: string,  // hex
      colorFamily: "warm" | "cool" | "neutral"
    },
    styles: ["casual", "streetwear", ...],
    seasons: ["winter", "fall", ...],
    priceRange: "budget" | "mid" | "premium" | "luxury"
  }
}
```

### Outfit
```typescript
{
  outfit_id: string,
  base_product_sku: string,
  components: {
    top: Product | null,
    bottom: Product | null,
    footwear: Product,  // required
    accessories: Product[]  // min 1 required
  },
  scores: {
    match_score: 0.87,
    breakdown: {
      color_harmony: 0.92,
      style_consistency: 0.85,
      occasion_fit: 0.90,
      season_match: 0.88,
      budget_alignment: 0.80
    }
  },
  reasoning: string,
  total_price: number
}
```

---

## 🔧 PERFORMANCE OPTIMIZATIONS

### What's Pre-computed (Once at Startup)
- ✅ Color compatibility matrix (585 × 585)
- ✅ Style compatibility lookups
- ✅ Category mappings
- ✅ Price range clusters
- ✅ Product catalog in memory

### What's Cached (Redis, 1hr TTL)
- ✅ Outfit combinations for popular products
- ✅ AI-generated reasoning
- ✅ Product metadata
- ✅ Search results

### What's Async (Background Worker)
- ✅ AI reasoning generation
- ✅ Cache warming for top products
- ✅ Trend analysis
- ✅ Analytics updates

### What's Real-time (Per Request)
- ✅ Filtering candidates
- ✅ Generating combinations
- ✅ Calculating scores
- ✅ Formatting response

**Result:** 95% of requests complete in <500ms

---

## 🎨 DESIGN AESTHETICS CHOSEN

Pick ONE from these categories:

1. **Brutalism** → Raw, stark, high-contrast
2. **Glassmorphism** → Frosted, translucent, layered
3. **Gradient Mesh** → Colorful, smooth, organic
4. **Dark Cyberpunk** → Neon, futuristic, high-tech
5. **Swiss/Modernist** → Grid-based, precise, minimal
6. **Editorial** → Magazine-style, photo-forward

**Chosen:** ________________

**Key Design Elements:**
- Font 1 (Display): ________________
- Font 2 (Body): ________________
- Primary Color: ________________
- Accent Color: ________________
- Unique Feature: ________________

---

## 📝 API ENDPOINTS

### POST /api/v1/recommendations/generate
```bash
curl -X POST http://localhost:8000/api/v1/recommendations/generate \
  -H "Content-Type: application/json" \
  -d '{
    "base_product_sku": "PMUMYUKET945",
    "preferences": {
      "max_price": 15000,
      "occasion": "casual",
      "season": "winter"
    },
    "count": 5
  }'
```

### GET /api/v1/products/{sku}
```bash
curl http://localhost:8000/api/v1/products/PMUMYUKET945
```

### GET /api/v1/health
```bash
curl http://localhost:8000/api/v1/health
```

---

## 🧪 TESTING COMMANDS

### Backend Tests
```bash
# All tests
pytest

# With coverage
pytest --cov=app --cov-report=html

# Performance tests
pytest tests/performance/

# Specific test
pytest tests/test_color_service.py -v
```

### Load Testing
```bash
# Install locust
pip install locust

# Run load test
locust -f tests/performance/load_test.py --host http://localhost:8000

# Target: 100 concurrent users, 5 min duration
```

### Frontend Tests
```bash
# Unit tests
npm test

# E2E tests (if implemented)
npm run test:e2e
```

---

## 🚀 DEPLOYMENT COMMANDS

### Local Development
```bash
# Backend
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000

# Frontend
cd frontend
npm install
npm run dev
```

### Docker
```bash
# Build and run all services
docker-compose up --build

# Backend only
docker-compose up backend

# View logs
docker-compose logs -f backend
```

### Production Deploy (Example: Render)
```bash
# Push to Git
git add .
git commit -m "Production ready"
git push origin main

# Render auto-deploys from main branch
# Set environment variables in Render dashboard
```

---

## 📊 MONITORING METRICS

### Performance Targets
| Metric | Target | How to Measure |
|--------|--------|----------------|
| P50 response time | < 400ms | `/api/v1/metrics` |
| P95 response time | < 800ms | `/api/v1/metrics` |
| P99 response time | < 1000ms | Load test |
| Cache hit rate | > 70% | `/api/v1/metrics` |
| AI cost per day | < $5 | Cost tracker |

### Quality Targets
| Metric | Target | How to Measure |
|--------|--------|----------------|
| Outfit completeness | 100% | Manual review |
| Distinct outfits | 5 unique | Visual inspection |
| Match score range | 0.7 - 0.95 | API responses |
| Reasoning quality | > 8/10 | Manual review |

---

## 🐛 DEBUGGING CHECKLIST

### Response Time > 1s
- [ ] Check if caching is enabled
- [ ] Verify Redis connection
- [ ] Profile with `cProfile`
- [ ] Check candidate pool size
- [ ] Verify no AI in sync path

### Outfits Too Similar
- [ ] Increase diversity_factor
- [ ] Check candidate filtering (too aggressive?)
- [ ] Verify scoring weights
- [ ] Add randomness to selection

### AI Reasoning Issues
- [ ] Check API key validity
- [ ] Verify prompt quality
- [ ] Check rate limits
- [ ] Ensure fallback works
- [ ] Review cached responses

### Frontend Not Loading
- [ ] Check CORS settings
- [ ] Verify API URL
- [ ] Check browser console
- [ ] Verify environment variables
- [ ] Check network tab in DevTools

---

## 💰 COST ESTIMATION

### AI Costs (OpenAI GPT-4)
```
Reasoning generation: ~$0.01 per request
Daily requests: 1,000
Cache hit rate: 80%

Actual AI calls: 1,000 × 0.2 = 200
Daily cost: 200 × $0.01 = $2
Monthly cost: $2 × 30 = $60
```

### Reduce Costs:
- Use GPT-3.5 instead ($0.001/request → $6/month)
- Increase cache TTL
- Pre-generate for popular items
- Use templates for simple cases

---

## 📚 FILE LOCATIONS

### Critical Files
```
/backend
  /app
    /services
      recommendation_service.py  ← Core algorithm
      color_service.py          ← Color harmony
      style_service.py          ← Style compatibility
      ai_service.py             ← AI integration
    /api
      recommendations.py        ← API endpoints
    /models
      product.py                ← Data models
    /core
      cache.py                  ← Caching layer
  main.py                       ← FastAPI app

/frontend
  /src
    /pages
      Recommend.tsx             ← Main UI
    /components
      /ui                       ← Design system
    /services
      api.ts                    ← API client

/data
  products_clean.json           ← Processed data
  category_mappings.json        ← Category rules
```

---

## 🎯 COMMON PROMPTS FOR CODING AGENT

### When Implementing Color Harmony
```
Implement color harmony system following docs/BACKEND_ARCHITECTURE.md section 4.
Include all harmony rules: complementary, analogous, neutral, monochromatic.
Add comprehensive comments explaining the color theory.
Include test cases with example color pairs.
```

### When Building API Endpoints
```
Create FastAPI endpoints following docs/BACKEND_ARCHITECTURE.md section 6.
Include request validation, error handling, and response timing.
Add CORS middleware and logging.
Follow the exact response format from the skill file.
```

### When Styling Frontend
```
Style this component using the brand design from Agent-Skills/skills/brand-design/DESIGN_SYSTEM.md.
Use the color palette, typography, and spacing from that section.
Add animations that match the aesthetic.
Make it responsive and accessible.
```

---

## ✅ PRE-SUBMISSION CHECKLIST

### Code
- [ ] All tests pass
- [ ] No linting errors
- [ ] Performance < 1s
- [ ] Code is commented

### Documentation
- [ ] README complete
- [ ] API docs accurate
- [ ] Setup instructions tested
- [ ] Architecture diagram clear

### Deployment
- [ ] App deployed and accessible
- [ ] Environment variables set
- [ ] Demo video recorded
- [ ] All links work

### Quality
- [ ] Design is distinctive
- [ ] Mobile responsive
- [ ] No console errors
- [ ] Data validated

---

## 📞 EMERGENCY CONTACTS (When Stuck)

1. **Error messages** → Read carefully, Google it
2. **Skill files** → Search for relevant section
3. **Stack Overflow** → Search your specific error
4. **Documentation** → FastAPI, React, Redis docs
5. **AI Chat** → Ask specific technical questions

**Format for help requests:**
"I'm implementing [X]. Expected [Y], got [Z]. Here's my code: [paste]. I think the issue is [reasoning]. What am I missing?"

---

## 🎓 KEY LEARNINGS TO INTERNALIZE

1. **Performance = Pre-computation + Caching**
2. **AI = Async + Cache + Fallback**
3. **Quality = Scoring + Diversity + Validation**
4. **Design = Aesthetic + Consistency + Animation**
5. **Success = Understanding + Documentation + Demo**

---

**Keep this cheat sheet open while coding! 📌**
