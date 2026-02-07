---
name: ai-integration-outfit-recommendations
description: Guide for integrating AI/LLM capabilities into outfit recommendation systems with performance and quality considerations
version: 1.0
---

# AI Integration Skill: Outfit Recommendation System

## 🎯 CORE PRINCIPLE: HYBRID AI ARCHITECTURE

**The Challenge:** AI inference is too slow for <1s responses
**The Solution:** Use AI strategically with caching and pre-processing

---

## 🏗️ HYBRID ARCHITECTURE DESIGN

### Layer 1: Fast Rule-Based Engine (Real-time)
**Purpose:** Initial filtering and scoring
**Performance:** < 100ms
**Accuracy:** 70-80%

```python
def fast_recommendation_engine(base_product):
    """
    Rule-based system using pre-computed scores
    No AI inference during request
    """
    # 1. Filter by category compatibility
    compatible_items = filter_by_category(base_product)
    
    # 2. Score using pre-computed matrices
    scored_items = apply_compatibility_scores(compatible_items)
    
    # 3. Generate outfits
    outfits = create_combinations(scored_items)
    
    # 4. Use cached AI reasoning (if available)
    outfits = attach_cached_reasoning(outfits)
    
    return outfits
```

### Layer 2: AI Enhancement Layer (Asynchronous)
**Purpose:** Generate reasoning, improve scores, warm cache
**Performance:** Runs in background
**Accuracy:** 90-95%

```python
async def ai_enhancement_worker():
    """
    Background worker that pre-generates AI insights
    Runs continuously to warm cache
    """
    while True:
        # Get next product to enhance
        product = queue.get_next_product()
        
        # Generate AI reasoning for top outfits
        outfits = fast_recommendation_engine(product)
        for outfit in outfits[:3]:  # Top 3 only
            reasoning = await generate_ai_reasoning(outfit)
            cache.set(f"reasoning:{outfit.id}", reasoning)
        
        # Sleep to avoid rate limits
        await asyncio.sleep(0.5)
```

---

## 🤖 AI USE CASES

### Use Case 1: Style Reasoning Generation
**Purpose:** Explain why an outfit works
**Timing:** Async/Pre-computed
**Model:** GPT-4 / Claude / Llama

```python
async def generate_style_reasoning(outfit):
    """
    Generate human-readable explanation of outfit compatibility
    """
    prompt = f"""
You are a professional fashion stylist. Explain why this outfit works well together.

Base Item: {outfit.base.title}
- Category: {outfit.base.category}
- Color: {outfit.base.color}
- Style: {outfit.base.style}

Outfit Items:
- Top: {outfit.top.title} ({outfit.top.color})
- Bottom: {outfit.bottom.title} ({outfit.bottom.color})
- Footwear: {outfit.footwear.title} ({outfit.footwear.color})
- Accessories: {[a.title for a in outfit.accessories]}

Provide a 2-3 sentence explanation focusing on:
1. Color harmony
2. Style compatibility
3. Occasion appropriateness

Keep it concise and professional.
"""
    
    response = await openai_client.chat.completions.create(
        model="gpt-4-turbo",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=150,
        temperature=0.7
    )
    
    return response.choices[0].message.content
```

### Use Case 2: Color Extraction from Text
**Purpose:** Extract color information when not explicitly provided
**Timing:** Pre-processing (once per product)
**Model:** GPT-3.5 / Claude Haiku (fast + cheap)

```python
def extract_colors_from_description(product):
    """
    Use AI to extract color information from product title/description
    Run once during data loading
    """
    prompt = f"""
Extract the primary and secondary colors from this product description.

Title: {product.title}
Description: {product.description}

Respond in JSON format:
{{
  "primary_color": "color name or 'unknown'",
  "secondary_color": "color name or 'unknown'",
  "color_family": "warm|cool|neutral"
}}
"""
    
    response = openai_client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
        max_tokens=100
    )
    
    return json.loads(response.choices[0].message.content)
```

### Use Case 3: Style Tag Classification
**Purpose:** Normalize and enhance style tags
**Timing:** Pre-processing
**Model:** Claude Haiku / GPT-3.5

```python
STYLE_TAXONOMY = [
    "streetwear", "casual", "formal", "business", "athletic",
    "bohemian", "minimalist", "vintage", "luxury", "grunge"
]

def classify_product_style(product):
    """
    AI classification to standardize style tags
    """
    prompt = f"""
Classify this fashion product into 1-3 style categories.

Product: {product.title}
Description: {product.description}
Existing Tags: {product.tags}

Available styles: {', '.join(STYLE_TAXONOMY)}

Return only the style names as a comma-separated list.
Example: "streetwear, casual"
"""
    
    response = openai_client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=50
    )
    
    styles = response.choices[0].message.content.strip().split(',')
    return [s.strip() for s in styles]
```

### Use Case 4: Trend Scoring
**Purpose:** Adjust recommendations based on current trends
**Timing:** Periodic (daily/weekly batch job)
**Model:** GPT-4 with web search

```python
async def analyze_fashion_trends():
    """
    Periodic analysis of current fashion trends
    Updates scoring weights in recommendation engine
    """
    prompt = """
Based on current 2026 fashion trends, rank these style attributes by popularity (1-10):

1. Oversized silhouettes
2. Bold colors vs pastels
3. Minimalism vs maximalism
4. Athletic wear
5. Vintage/retro styles
6. Sustainable/eco fashion
7. Techwear/functional
8. Bohemian/romantic
9. Monochrome looks
10. Layering

Format: "attribute: score"
"""
    
    response = await openai_client.chat.completions.create(
        model="gpt-4-turbo",
        messages=[{"role": "user", "content": prompt}]
    )
    
    # Parse and update trend weights
    trend_scores = parse_trend_scores(response)
    cache.set("trend_weights", trend_scores, ttl=86400)  # 24hr cache
```

---

## 📊 PERFORMANCE OPTIMIZATION STRATEGIES

### Strategy 1: Prompt Engineering for Speed
```python
# ❌ BAD: Verbose prompt, slow response
prompt = """
You are an expert fashion stylist with 20 years of experience...
[300 words of context]
Please provide a detailed analysis...
"""

# ✅ GOOD: Concise prompt, faster response
prompt = """
Fashion stylist: Explain why this outfit works (2-3 sentences).
Items: [list]
Focus: color, style, occasion.
"""
```

### Strategy 2: Batch Processing
```python
async def batch_generate_reasoning(outfits):
    """
    Process multiple outfits in one API call
    """
    batch_prompt = "Generate reasoning for these outfits:\n\n"
    
    for i, outfit in enumerate(outfits):
        batch_prompt += f"Outfit {i+1}: {outfit_to_text(outfit)}\n\n"
    
    batch_prompt += "Respond with numbered reasoning for each outfit."
    
    response = await ai_client.generate(batch_prompt)
    return parse_batch_response(response)
```

### Strategy 3: Caching Strategy
```python
class AIReasoningCache:
    """
    Multi-level caching for AI-generated content
    """
    def __init__(self):
        self.memory_cache = {}  # Hot cache
        self.redis_cache = redis.Redis()  # Warm cache
        self.db_cache = Database()  # Cold storage
    
    def get(self, outfit_id):
        # Check memory first (fastest)
        if outfit_id in self.memory_cache:
            return self.memory_cache[outfit_id]
        
        # Check Redis (fast)
        cached = self.redis_cache.get(f"ai:{outfit_id}")
        if cached:
            self.memory_cache[outfit_id] = cached
            return cached
        
        # Check database (slow but persistent)
        db_result = self.db_cache.get(outfit_id)
        if db_result:
            self.redis_cache.set(f"ai:{outfit_id}", db_result, ex=3600)
            return db_result
        
        return None
    
    def set(self, outfit_id, reasoning):
        self.memory_cache[outfit_id] = reasoning
        self.redis_cache.set(f"ai:{outfit_id}", reasoning, ex=3600)
        self.db_cache.store(outfit_id, reasoning)
```

### Strategy 4: Fallback to Templates
```python
def get_reasoning(outfit, use_ai=True):
    """
    Fallback to template if AI is unavailable or slow
    """
    # Try cached AI reasoning first
    cached = ai_cache.get(outfit.id)
    if cached:
        return cached
    
    # If AI is enabled and fast enough, generate
    if use_ai and ai_client.is_available():
        try:
            reasoning = await asyncio.wait_for(
                generate_ai_reasoning(outfit),
                timeout=0.5  # 500ms max
            )
            ai_cache.set(outfit.id, reasoning)
            return reasoning
        except asyncio.TimeoutError:
            pass  # Fall through to template
    
    # Use template-based reasoning as fallback
    return generate_template_reasoning(outfit)

def generate_template_reasoning(outfit):
    """
    Fast, rule-based reasoning generation
    """
    templates = {
        'complementary_colors': "This outfit uses complementary colors ({color1} and {color2}) to create visual interest.",
        'monochrome': "The monochromatic color scheme in {color} creates a sophisticated, cohesive look.",
        'style_match': "All pieces share a {style} aesthetic, ensuring a unified appearance.",
    }
    
    # Detect which template applies
    if outfit.color_scheme == 'complementary':
        template = templates['complementary_colors']
        return template.format(
            color1=outfit.primary_color,
            color2=outfit.secondary_color
        )
    # ... more template logic
```

---

## 🔧 AI MODEL SELECTION GUIDE

### For Color Analysis
**Best Choice:** GPT-3.5-turbo or Claude Haiku
- **Why:** Fast, cheap, accurate for simple tasks
- **Cost:** ~$0.001 per request
- **Speed:** 200-500ms

### For Style Reasoning
**Best Choice:** GPT-4-turbo or Claude Sonnet
- **Why:** Better fashion knowledge, more creative
- **Cost:** ~$0.01 per request
- **Speed:** 1-3s (use async!)

### For Image Analysis (Optional)
**Best Choice:** GPT-4-vision or Claude with images
- **Why:** Can extract colors from product images
- **Cost:** ~$0.02 per image
- **Speed:** 2-5s (pre-process only!)

### For Embeddings (Advanced)
**Best Choice:** text-embedding-3-small (OpenAI)
- **Why:** Create vector representations for similarity search
- **Cost:** ~$0.0001 per 1K tokens
- **Use:** Find similar products, semantic search

---

## 💡 IMPLEMENTATION PATTERNS

### Pattern 1: Pre-warming Cache
```python
def prewarm_popular_products():
    """
    Run on startup or daily job
    Pre-generate AI reasoning for popular items
    """
    popular_skus = analytics.get_top_products(limit=100)
    
    for sku in popular_skus:
        outfits = fast_recommendation_engine(sku)
        
        for outfit in outfits[:3]:  # Top 3
            if not ai_cache.exists(outfit.id):
                reasoning = generate_ai_reasoning(outfit)
                ai_cache.set(outfit.id, reasoning)
                
        # Rate limiting
        time.sleep(0.5)
```

### Pattern 2: Async Enhancement
```python
from fastapi import BackgroundTasks

@app.post("/recommendations")
async def get_recommendations(
    base_sku: str,
    background_tasks: BackgroundTasks
):
    # Fast synchronous response
    outfits = fast_recommendation_engine(base_sku)
    
    # Enhance with AI in background (doesn't block response)
    background_tasks.add_task(enhance_with_ai, outfits)
    
    return {
        "outfits": outfits,
        "processing_time_ms": get_elapsed_time()
    }

async def enhance_with_ai(outfits):
    """
    Background task to add AI reasoning
    Results cached for next request
    """
    for outfit in outfits:
        if not ai_cache.exists(outfit.id):
            reasoning = await generate_ai_reasoning(outfit)
            ai_cache.set(outfit.id, reasoning)
```

### Pattern 3: Progressive Enhancement
```python
@app.get("/recommendations/{outfit_id}/reasoning")
async def get_outfit_reasoning(outfit_id: str):
    """
    Separate endpoint for AI reasoning
    Client can request it after showing outfit
    """
    # Check cache first
    cached = ai_cache.get(outfit_id)
    if cached:
        return {"reasoning": cached, "source": "cache"}
    
    # Generate if not cached
    outfit = get_outfit_by_id(outfit_id)
    reasoning = await generate_ai_reasoning(outfit)
    ai_cache.set(outfit_id, reasoning)
    
    return {"reasoning": reasoning, "source": "generated"}
```

---

## 🎯 QUALITY METRICS

### Measuring AI Reasoning Quality
```python
def evaluate_reasoning_quality(reasoning, outfit):
    """
    Simple heuristics to validate AI output
    """
    quality_score = 0.0
    
    # Check mentions of colors
    colors = extract_colors_from_outfit(outfit)
    for color in colors:
        if color.lower() in reasoning.lower():
            quality_score += 0.2
    
    # Check mentions of style
    if any(style in reasoning.lower() for style in outfit.styles):
        quality_score += 0.3
    
    # Check length (not too short/long)
    word_count = len(reasoning.split())
    if 20 <= word_count <= 60:
        quality_score += 0.3
    
    # Check professional tone (no "I think", "maybe")
    casual_words = ["i think", "maybe", "probably", "not sure"]
    if not any(word in reasoning.lower() for word in casual_words):
        quality_score += 0.2
    
    return quality_score
```

---

## 📚 RECOMMENDED AI LIBRARIES

### OpenAI (GPT)
```python
from openai import AsyncOpenAI

client = AsyncOpenAI(api_key="your-key")

async def generate_with_openai(prompt):
    response = await client.chat.completions.create(
        model="gpt-4-turbo",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=150,
        temperature=0.7
    )
    return response.choices[0].message.content
```

### Anthropic (Claude)
```python
from anthropic import AsyncAnthropic

client = AsyncAnthropic(api_key="your-key")

async def generate_with_claude(prompt):
    response = await client.messages.create(
        model="claude-3-5-sonnet-20241022",
        max_tokens=150,
        messages=[{"role": "user", "content": prompt}]
    )
    return response.content[0].text
```

### Local Models (Ollama)
```python
import aiohttp

async def generate_with_ollama(prompt):
    """
    Use local Llama model for zero-cost inference
    Good for pre-processing, not real-time
    """
    async with aiohttp.ClientSession() as session:
        async with session.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "llama3.2",
                "prompt": prompt,
                "stream": False
            }
        ) as resp:
            result = await resp.json()
            return result["response"]
```

---

## ⚠️ AI INTEGRATION GOTCHAS

### 1. Rate Limiting
```python
from asyncio import Semaphore

# Limit concurrent AI requests
ai_semaphore = Semaphore(5)  # Max 5 concurrent requests

async def safe_ai_call(prompt):
    async with ai_semaphore:
        return await ai_client.generate(prompt)
```

### 2. Timeout Handling
```python
async def ai_with_timeout(prompt, timeout=2.0):
    try:
        return await asyncio.wait_for(
            ai_client.generate(prompt),
            timeout=timeout
        )
    except asyncio.TimeoutError:
        logger.warning(f"AI request timed out after {timeout}s")
        return fallback_reasoning(prompt)
```

### 3. Cost Monitoring
```python
class CostTracker:
    def __init__(self):
        self.total_tokens = 0
        self.total_cost = 0.0
    
    def track_request(self, model, input_tokens, output_tokens):
        cost = calculate_cost(model, input_tokens, output_tokens)
        self.total_tokens += input_tokens + output_tokens
        self.total_cost += cost
        
        # Alert if over budget
        if self.total_cost > DAILY_BUDGET:
            disable_ai_features()
```

### 4. Error Handling
```python
async def robust_ai_call(prompt, retries=3):
    for attempt in range(retries):
        try:
            return await ai_client.generate(prompt)
        except RateLimitError:
            await asyncio.sleep(2 ** attempt)  # Exponential backoff
        except APIError as e:
            logger.error(f"AI API error: {e}")
            if attempt == retries - 1:
                return fallback_reasoning(prompt)
```

---

## 🚀 DEPLOYMENT CHECKLIST

- [ ] Set up API keys in environment variables
- [ ] Implement caching layer (Redis recommended)
- [ ] Create background worker for pre-generation
- [ ] Add rate limiting and timeout handling
- [ ] Monitor API costs and usage
- [ ] Implement fallback to templates
- [ ] Test AI response quality
- [ ] Add logging for AI requests
- [ ] Set up alerts for failures/costs
- [ ] Document AI behavior in README

---

## 📈 PERFORMANCE TARGETS

**Primary Request (without AI):**
- Response time: < 500ms
- Uses: Cached data, rule-based scoring
- Quality: 75-80%

**Enhanced Response (with cached AI):**
- Response time: < 800ms
- Uses: Pre-generated AI reasoning
- Quality: 90-95%

**Background Enhancement:**
- Processing time: 2-5s per outfit
- Frequency: Continuous cache warming
- Coverage: Top 100 products, all combinations

---

## 💰 COST OPTIMIZATION

### Estimated Costs (GPT-4-turbo)
```
Cost per reasoning generation: ~$0.01
Daily requests: 1,000
Cache hit rate: 80%

Daily cost: 1,000 × 0.2 × $0.01 = $2/day
Monthly cost: ~$60
```

### Cost Reduction Strategies
1. Use GPT-3.5 instead of GPT-4 (10x cheaper)
2. Increase cache hit rate (target 90%+)
3. Batch requests where possible
4. Use template reasoning for low-value requests
5. Implement aggressive caching (24hr+ TTL)

---

## 🎓 LEARNING PROGRESSION

### Level 1: Basic Integration
- Call AI API for reasoning generation
- Implement simple caching
- Handle errors gracefully

### Level 2: Performance Optimization
- Add background workers
- Implement cache warming
- Use templates as fallbacks

### Level 3: Advanced Features
- Batch processing
- Cost tracking and optimization
- Quality evaluation
- A/B testing AI vs templates

### Level 4: Production-Ready
- Multi-model support
- Automatic failover
- Cost budgeting
- Performance monitoring
- Real-time analytics
