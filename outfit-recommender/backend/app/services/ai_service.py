"""
AI Service for Outfit Recommendation Engine.

Provides AI-powered features with multi-provider support:
- OpenAI (GPT-4, GPT-3.5)
- Anthropic (Claude)
- Template-based fallback

Features:
- Async functions for outfit reasoning, color extraction, style classification
- Timeout handling (max 2s)
- Rate limiting with semaphore
- Cost tracking
- Automatic fallback to templates

Environment Variables:
- OPENAI_API_KEY: OpenAI API key
- ANTHROPIC_API_KEY: Anthropic API key
- AI_PROVIDER: 'openai', 'anthropic', or 'template' (default: 'template')
- AI_TIMEOUT: Request timeout in seconds (default: 2.0)
"""

import os
import json
import time
import random
import asyncio
import logging
import hashlib
from abc import ABC, abstractmethod
from typing import Optional, Any
from dataclasses import dataclass, field
from enum import Enum

logger = logging.getLogger(__name__)


# =============================================================================
# CONFIGURATION
# =============================================================================

class AIProvider(str, Enum):
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    TEMPLATE = "template"


@dataclass
class AIConfig:
    """AI service configuration."""
    provider: AIProvider = AIProvider.TEMPLATE
    openai_api_key: Optional[str] = None
    anthropic_api_key: Optional[str] = None
    timeout: float = 2.0
    max_retries: int = 2
    max_concurrent: int = 5
    daily_budget: float = 10.0  # USD
    
    @classmethod
    def from_env(cls) -> "AIConfig":
        """Load configuration from environment variables."""
        provider_str = os.getenv("AI_PROVIDER", "template").lower()
        try:
            provider = AIProvider(provider_str)
        except ValueError:
            provider = AIProvider.TEMPLATE
        
        return cls(
            provider=provider,
            openai_api_key=os.getenv("OPENAI_API_KEY"),
            anthropic_api_key=os.getenv("ANTHROPIC_API_KEY"),
            timeout=float(os.getenv("AI_TIMEOUT", "2.0")),
            max_retries=int(os.getenv("AI_MAX_RETRIES", "2")),
            max_concurrent=int(os.getenv("AI_MAX_CONCURRENT", "5")),
            daily_budget=float(os.getenv("AI_DAILY_BUDGET", "10.0"))
        )


# =============================================================================
# COST TRACKER
# =============================================================================

@dataclass
class CostTracker:
    """Track AI API usage and costs."""
    total_requests: int = 0
    total_tokens: int = 0
    total_cost: float = 0.0
    daily_cost: float = 0.0
    last_reset: float = field(default_factory=time.time)
    
    # Cost per 1K tokens (approximate)
    COSTS = {
        "gpt-4-turbo": {"input": 0.01, "output": 0.03},
        "gpt-4": {"input": 0.03, "output": 0.06},
        "gpt-3.5-turbo": {"input": 0.0005, "output": 0.0015},
        "claude-3-5-sonnet": {"input": 0.003, "output": 0.015},
        "claude-3-haiku": {"input": 0.00025, "output": 0.00125}
    }
    
    def track(self, model: str, input_tokens: int, output_tokens: int):
        """Track a request's cost."""
        # Reset daily cost if new day
        if time.time() - self.last_reset > 86400:
            self.daily_cost = 0.0
            self.last_reset = time.time()
        
        self.total_requests += 1
        self.total_tokens += input_tokens + output_tokens
        
        # Calculate cost
        costs = self.COSTS.get(model, {"input": 0.001, "output": 0.002})
        cost = (input_tokens / 1000) * costs["input"] + (output_tokens / 1000) * costs["output"]
        
        self.total_cost += cost
        self.daily_cost += cost
        
        return cost
    
    def is_over_budget(self, budget: float) -> bool:
        return self.daily_cost >= budget
    
    def to_dict(self) -> dict:
        return {
            "total_requests": self.total_requests,
            "total_tokens": self.total_tokens,
            "total_cost_usd": round(self.total_cost, 4),
            "daily_cost_usd": round(self.daily_cost, 4)
        }


# =============================================================================
# BASE PROVIDER
# =============================================================================

class BaseAIProvider(ABC):
    """Abstract base class for AI providers."""
    
    @abstractmethod
    async def generate(self, prompt: str, max_tokens: int = 150) -> str:
        """Generate text from prompt."""
        pass
    
    @abstractmethod
    async def generate_json(self, prompt: str, max_tokens: int = 200) -> dict:
        """Generate JSON response from prompt."""
        pass
    
    @property
    @abstractmethod
    def is_available(self) -> bool:
        """Check if provider is available."""
        pass


# =============================================================================
# OPENAI PROVIDER
# =============================================================================

class OpenAIProvider(BaseAIProvider):
    """OpenAI GPT provider."""
    
    def __init__(self, api_key: str, model: str = "gpt-3.5-turbo"):
        self._api_key = api_key
        self._model = model
        self._client = None
        self._initialize()
    
    def _initialize(self):
        try:
            from openai import AsyncOpenAI
            self._client = AsyncOpenAI(api_key=self._api_key)
            logger.info(f"OpenAI provider initialized with model: {self._model}")
        except ImportError:
            logger.warning("OpenAI library not installed")
            self._client = None
        except Exception as e:
            logger.error(f"Failed to initialize OpenAI: {e}")
            self._client = None
    
    @property
    def is_available(self) -> bool:
        return self._client is not None
    
    async def generate(self, prompt: str, max_tokens: int = 150) -> str:
        if not self._client:
            raise RuntimeError("OpenAI client not available")
        
        response = await self._client.chat.completions.create(
            model=self._model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=max_tokens,
            temperature=0.7
        )
        return response.choices[0].message.content
    
    async def generate_json(self, prompt: str, max_tokens: int = 200) -> dict:
        if not self._client:
            raise RuntimeError("OpenAI client not available")
        
        response = await self._client.chat.completions.create(
            model=self._model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=max_tokens,
            temperature=0.3,
            response_format={"type": "json_object"}
        )
        return json.loads(response.choices[0].message.content)


# =============================================================================
# ANTHROPIC PROVIDER
# =============================================================================

class AnthropicProvider(BaseAIProvider):
    """Anthropic Claude provider."""
    
    def __init__(self, api_key: str, model: str = "claude-3-5-sonnet-20241022"):
        self._api_key = api_key
        self._model = model
        self._client = None
        self._initialize()
    
    def _initialize(self):
        try:
            from anthropic import AsyncAnthropic
            self._client = AsyncAnthropic(api_key=self._api_key)
            logger.info(f"Anthropic provider initialized with model: {self._model}")
        except ImportError:
            logger.warning("Anthropic library not installed")
            self._client = None
        except Exception as e:
            logger.error(f"Failed to initialize Anthropic: {e}")
            self._client = None
    
    @property
    def is_available(self) -> bool:
        return self._client is not None
    
    async def generate(self, prompt: str, max_tokens: int = 150) -> str:
        if not self._client:
            raise RuntimeError("Anthropic client not available")
        
        response = await self._client.messages.create(
            model=self._model,
            max_tokens=max_tokens,
            messages=[{"role": "user", "content": prompt}]
        )
        return response.content[0].text
    
    async def generate_json(self, prompt: str, max_tokens: int = 200) -> dict:
        if not self._client:
            raise RuntimeError("Anthropic client not available")
        
        json_prompt = prompt + "\n\nRespond with valid JSON only."
        response = await self._client.messages.create(
            model=self._model,
            max_tokens=max_tokens,
            messages=[{"role": "user", "content": json_prompt}]
        )
        return json.loads(response.content[0].text)


# =============================================================================
# TEMPLATE PROVIDER (Fallback)
# =============================================================================

class TemplateProvider(BaseAIProvider):
    """
    Template-based provider for fast, cost-free responses.
    Used as fallback when AI is unavailable or over budget.
    """
    
    # Reasoning templates
    REASONING_TEMPLATES = [
        "This outfit creates a {harmony_type} look with the {primary_color} {base_type} as the focal point. The {secondary_colors} complement beautifully, while the {style} aesthetic ties everything together for a polished {occasion} ensemble.",
        "The {primary_color} {base_type} pairs excellently with {secondary_colors}, creating {harmony_type} color harmony. This {style} combination works particularly well for {occasion} occasions.",
        "A {style} look built around the {primary_color} {base_type}. The coordinated pieces in {secondary_colors} create visual balance, making this outfit ideal for {occasion} settings.",
        "This ensemble showcases {harmony_type} styling with the {base_type} in {primary_color} as the anchor piece. The {secondary_colors} accents enhance the overall {style} vibe, perfect for {occasion}.",
        "The {primary_color} {base_type} serves as an excellent foundation for this {style} outfit. With {secondary_colors} creating {harmony_type} contrast, this look is versatile enough for {occasion} wear."
    ]
    
    # Color extraction templates
    COLOR_FAMILIES = {
        "red": "warm", "orange": "warm", "yellow": "warm", "pink": "warm",
        "blue": "cool", "green": "cool", "purple": "cool", "teal": "cool",
        "black": "neutral", "white": "neutral", "gray": "neutral", "grey": "neutral",
        "beige": "neutral", "brown": "warm", "navy": "cool", "maroon": "warm"
    }
    
    # Style classification keywords
    STYLE_KEYWORDS = {
        "streetwear": ["street", "urban", "hip", "skate", "graphic"],
        "casual": ["casual", "relaxed", "everyday", "basic", "simple"],
        "formal": ["formal", "dress", "suit", "blazer", "office"],
        "athletic": ["sport", "active", "gym", "fit", "run", "track"],
        "bohemian": ["boho", "floral", "flowy", "vintage"],
        "minimalist": ["minimal", "clean", "simple", "basic"],
        "luxury": ["premium", "designer", "luxury", "silk", "leather"]
    }
    
    @property
    def is_available(self) -> bool:
        return True  # Always available
    
    async def generate(self, prompt: str, max_tokens: int = 150) -> str:
        """Generate using templates (ignores prompt, uses context)."""
        # Templates require context to be passed differently
        # This is a fallback that returns a generic response
        return random.choice(self.REASONING_TEMPLATES).format(
            harmony_type="complementary",
            primary_color="neutral",
            base_type="piece",
            secondary_colors="coordinated tones",
            style="versatile",
            occasion="everyday"
        )
    
    async def generate_json(self, prompt: str, max_tokens: int = 200) -> dict:
        """Generate JSON using template logic."""
        # Parse prompt to extract context
        return {"status": "template_fallback", "data": {}}
    
    def generate_outfit_reasoning(
        self,
        base_product: dict,
        outfit_components: dict,
        color_harmony: str = "complementary",
        occasion: str = "casual"
    ) -> str:
        """Generate reasoning for an outfit using templates."""
        template = random.choice(self.REASONING_TEMPLATES)
        
        # Extract colors
        primary_color = base_product.get("color", "versatile")
        secondary_colors = []
        for component_type, component in outfit_components.items():
            if component and component.get("color"):
                secondary_colors.append(component["color"])
        
        secondary_str = " and ".join(secondary_colors[:2]) if secondary_colors else "coordinated tones"
        
        return template.format(
            harmony_type=color_harmony,
            primary_color=primary_color,
            base_type=base_product.get("category", "piece").lower(),
            secondary_colors=secondary_str,
            style=base_product.get("style", ["casual"])[0] if base_product.get("style") else "casual",
            occasion=occasion
        )
    
    def extract_colors(self, title: str, description: str = "") -> dict:
        """Extract colors from text using keyword matching."""
        text = (title + " " + (description or "")).lower()
        
        primary = "unknown"
        secondary = "unknown"
        family = "neutral"
        
        for color, color_family in self.COLOR_FAMILIES.items():
            if color in text:
                if primary == "unknown":
                    primary = color
                    family = color_family
                elif secondary == "unknown":
                    secondary = color
                    break
        
        return {
            "primary_color": primary,
            "secondary_color": secondary,
            "color_family": family
        }
    
    def classify_style(self, title: str, description: str = "", tags: list = None) -> list[str]:
        """Classify product style using keyword matching."""
        text = (title + " " + (description or "") + " " + " ".join(tags or [])).lower()
        
        matched_styles = []
        for style, keywords in self.STYLE_KEYWORDS.items():
            if any(kw in text for kw in keywords):
                matched_styles.append(style)
        
        return matched_styles if matched_styles else ["casual"]


# =============================================================================
# AI SERVICE
# =============================================================================

class AIService:
    """
    Main AI service with multi-provider support.
    
    Features:
    - Automatic provider selection
    - Rate limiting
    - Timeout handling
    - Cost tracking
    - Template fallback
    
    Usage:
        service = AIService.from_config()
        reasoning = await service.generate_outfit_reasoning(outfit)
    """
    
    def __init__(self, config: AIConfig):
        self._config = config
        self._semaphore = asyncio.Semaphore(config.max_concurrent)
        self._cost_tracker = CostTracker()
        self._template_provider = TemplateProvider()
        
        # Initialize providers
        self._providers: dict[AIProvider, BaseAIProvider] = {
            AIProvider.TEMPLATE: self._template_provider
        }
        
        if config.openai_api_key:
            self._providers[AIProvider.OPENAI] = OpenAIProvider(config.openai_api_key)
        
        if config.anthropic_api_key:
            self._providers[AIProvider.ANTHROPIC] = AnthropicProvider(config.anthropic_api_key)
        
        logger.info(f"AIService initialized with provider: {config.provider.value}")
    
    @classmethod
    def from_config(cls) -> "AIService":
        """Create AIService from environment configuration."""
        return cls(AIConfig.from_env())
    
    @property
    def provider(self) -> BaseAIProvider:
        """Get the active provider."""
        # Check budget
        if self._cost_tracker.is_over_budget(self._config.daily_budget):
            logger.warning("Daily budget exceeded, falling back to templates")
            return self._template_provider
        
        # Get configured provider
        provider = self._providers.get(self._config.provider)
        if provider and provider.is_available:
            return provider
        
        # Fallback chain
        for fallback in [AIProvider.OPENAI, AIProvider.ANTHROPIC, AIProvider.TEMPLATE]:
            p = self._providers.get(fallback)
            if p and p.is_available:
                return p
        
        return self._template_provider
    
    async def _call_with_timeout(self, coro, fallback_func=None):
        """Execute coroutine with timeout and retry."""
        for attempt in range(self._config.max_retries):
            try:
                async with self._semaphore:
                    result = await asyncio.wait_for(coro, timeout=self._config.timeout)
                    return result
            except asyncio.TimeoutError:
                logger.warning(f"AI request timed out (attempt {attempt + 1})")
                if attempt == self._config.max_retries - 1:
                    if fallback_func:
                        return fallback_func()
                    raise
            except Exception as e:
                logger.error(f"AI request failed (attempt {attempt + 1}): {e}")
                if attempt == self._config.max_retries - 1:
                    if fallback_func:
                        return fallback_func()
                    raise
                await asyncio.sleep(0.5 * (2 ** attempt))  # Exponential backoff
    
    async def generate_outfit_reasoning(self, outfit: dict) -> str:
        """
        Generate AI reasoning for an outfit.
        
        Args:
            outfit: Dict with base_product and components
            
        Returns:
            str: Human-readable reasoning
        """
        base = outfit.get("base_product", {})
        components = outfit.get("components", {})
        
        # Build prompt
        prompt = f"""Fashion stylist: Explain why this outfit works (2-3 sentences).

Base: {base.get('title', 'Unknown')} ({base.get('color', 'unknown')} {base.get('category', 'item')})
Top: {components.get('top', {}).get('title', 'None')}
Bottom: {components.get('bottom', {}).get('title', 'None')}
Footwear: {components.get('footwear', {}).get('title', 'None')}

Focus: color harmony, style consistency, occasion fit.
Be concise and professional."""

        # Template fallback
        def fallback():
            return self._template_provider.generate_outfit_reasoning(
                base_product=base,
                outfit_components=components,
                occasion=outfit.get("occasion", "casual")
            )
        
        # Use template if that's the active provider
        if isinstance(self.provider, TemplateProvider):
            return fallback()
        
        try:
            return await self._call_with_timeout(
                self.provider.generate(prompt, max_tokens=150),
                fallback_func=fallback
            )
        except Exception as e:
            logger.error(f"Failed to generate reasoning: {e}")
            return fallback()
    
    async def extract_product_colors(self, product: dict) -> dict:
        """
        Extract color information from product.
        
        Args:
            product: Dict with title and description
            
        Returns:
            dict: {primary_color, secondary_color, color_family}
        """
        title = product.get("title", "")
        description = product.get("description", "")
        
        # Template fallback
        def fallback():
            return self._template_provider.extract_colors(title, description)
        
        # Use template if that's the active provider
        if isinstance(self.provider, TemplateProvider):
            return fallback()
        
        prompt = f"""Extract colors from this product.

Title: {title}
Description: {description[:200] if description else 'N/A'}

Respond in JSON:
{{"primary_color": "color or unknown", "secondary_color": "color or unknown", "color_family": "warm|cool|neutral"}}"""

        try:
            return await self._call_with_timeout(
                self.provider.generate_json(prompt, max_tokens=100),
                fallback_func=fallback
            )
        except Exception:
            return fallback()
    
    async def classify_product_style(self, product: dict) -> list[str]:
        """
        Classify product into style categories.
        
        Args:
            product: Dict with title, description, tags
            
        Returns:
            list[str]: Style tags
        """
        title = product.get("title", "")
        description = product.get("description", "")
        tags = product.get("tags", [])
        
        # Template fallback
        def fallback():
            return self._template_provider.classify_style(title, description, tags)
        
        # Use template if that's the active provider
        if isinstance(self.provider, TemplateProvider):
            return fallback()
        
        styles = ["streetwear", "casual", "formal", "athletic", "bohemian", "minimalist", "luxury"]
        
        prompt = f"""Classify this fashion product (1-3 styles).

Product: {title}
Tags: {', '.join(tags[:5]) if tags else 'None'}

Available styles: {', '.join(styles)}
Return comma-separated list only. Example: "casual, streetwear" """

        try:
            result = await self._call_with_timeout(
                self.provider.generate(prompt, max_tokens=50),
                fallback_func=fallback
            )
            if isinstance(result, str):
                return [s.strip().lower() for s in result.split(",") if s.strip()]
            return result
        except Exception:
            return fallback()
    
    def get_stats(self) -> dict:
        """Get AI service statistics."""
        return {
            "provider": self._config.provider.value,
            "available_providers": [
                p.value for p, provider in self._providers.items() 
                if provider.is_available
            ],
            "cost_tracking": self._cost_tracker.to_dict(),
            "config": {
                "timeout": self._config.timeout,
                "max_concurrent": self._config.max_concurrent,
                "daily_budget": self._config.daily_budget
            }
        }


# =============================================================================
# BACKGROUND WORKER
# =============================================================================

class AIBackgroundWorker:
    """
    Background worker to pre-generate AI content.
    
    Runs continuously to warm cache with AI-generated reasoning.
    """
    
    def __init__(self, ai_service: AIService, cache, engine):
        self._service = ai_service
        self._cache = cache
        self._engine = engine
        self._running = False
        self._task = None
        self._stats = {
            "items_processed": 0,
            "cache_hits": 0,
            "errors": 0
        }
    
    async def start(self):
        """Start the background worker."""
        if self._running:
            return
        
        self._running = True
        self._task = asyncio.create_task(self._worker_loop())
        logger.info("AI background worker started")
    
    async def stop(self):
        """Stop the background worker."""
        self._running = False
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
        logger.info("AI background worker stopped")
    
    async def _worker_loop(self):
        """Main worker loop."""
        while self._running:
            try:
                await self._process_next_batch()
                await asyncio.sleep(5)  # Wait between batches
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Background worker error: {e}")
                self._stats["errors"] += 1
                await asyncio.sleep(10)  # Back off on error
    
    async def _process_next_batch(self):
        """Process a batch of products."""
        if not self._engine:
            return
        
        # Get top products (by some popularity metric)
        products = self._engine.products[:20]
        
        for product in products:
            cache_key = f"ai_reasoning:{product.sku_id}"
            
            # Skip if already cached
            if self._cache and self._cache.exists(cache_key):
                self._stats["cache_hits"] += 1
                continue
            
            try:
                # Generate recommendations
                result = self._engine.recommend(product.sku_id, count=3)
                
                # Generate reasoning for top outfits
                for outfit in result.outfits[:3]:
                    outfit_dict = {
                        "base_product": {
                            "title": product.title,
                            "color": product.attributes.colors.primary if hasattr(product, 'attributes') else "unknown",
                            "category": product.computed_category.value
                        },
                        "components": {
                            "top": {"title": outfit.components.top.title if outfit.components.top else None},
                            "bottom": {"title": outfit.components.bottom.title if outfit.components.bottom else None},
                            "footwear": {"title": outfit.components.footwear.title if outfit.components.footwear else None}
                        }
                    }
                    
                    reasoning = await self._service.generate_outfit_reasoning(outfit_dict)
                    
                    # Cache the reasoning
                    if self._cache:
                        outfit_cache_key = f"ai_reasoning:outfit:{outfit.outfit_id}"
                        self._cache.set(outfit_cache_key, reasoning, ttl=3600)
                
                self._stats["items_processed"] += 1
                
                # Rate limiting
                await asyncio.sleep(0.5)
                
            except Exception as e:
                logger.warning(f"Failed to process product {product.sku_id}: {e}")
                self._stats["errors"] += 1
    
    def get_stats(self) -> dict:
        return {
            "running": self._running,
            **self._stats
        }


# =============================================================================
# SINGLETON INSTANCE
# =============================================================================

_ai_service_instance: Optional[AIService] = None
_background_worker: Optional[AIBackgroundWorker] = None


def get_ai_service() -> AIService:
    """Get the global AI service instance."""
    global _ai_service_instance
    if _ai_service_instance is None:
        _ai_service_instance = AIService.from_config()
    return _ai_service_instance


def initialize_ai_service(config: Optional[AIConfig] = None) -> AIService:
    """Initialize the global AI service with custom config."""
    global _ai_service_instance
    if config:
        _ai_service_instance = AIService(config)
    else:
        _ai_service_instance = AIService.from_config()
    return _ai_service_instance


async def start_background_worker(cache=None, engine=None) -> AIBackgroundWorker:
    """Start the AI background worker."""
    global _background_worker
    service = get_ai_service()
    _background_worker = AIBackgroundWorker(service, cache, engine)
    await _background_worker.start()
    return _background_worker


async def stop_background_worker():
    """Stop the AI background worker."""
    global _background_worker
    if _background_worker:
        await _background_worker.stop()
        _background_worker = None
