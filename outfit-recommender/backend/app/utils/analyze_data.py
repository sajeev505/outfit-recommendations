"""
Data Analysis Script for Culture Circle Outfit Recommendation System

This script analyzes the cleaned product data to:
1. Create category mappings for outfit components (TOP, BOTTOM, FOOTWEAR, ACCESSORY)
2. Extract color information from product titles, tags, and descriptions
3. Infer style tags (casual, formal, streetwear, etc.)
4. Generate comprehensive statistics and a data analysis report

Usage:
    python -m app.utils.analyze_data
    
Outputs:
    - /data/category_mappings.json - Category classifications and color/style mappings
    - /data/data_analysis_report.md - Human-readable analysis report
"""

import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


# ============================================================================
# CONFIGURATION
# ============================================================================

# Input/output paths
INPUT_JSON_PATH = Path(__file__).parent.parent.parent.parent / "data" / "products_clean.json"
CATEGORY_MAPPINGS_PATH = Path(__file__).parent.parent.parent.parent / "data" / "category_mappings.json"
REPORT_PATH = Path(__file__).parent.parent.parent.parent / "data" / "data_analysis_report.md"


# ============================================================================
# CATEGORY MAPPING DEFINITIONS
# ============================================================================

# Maps categories and sub-categories to outfit component types
# These are used to classify products for outfit generation

COMPONENT_TYPE_RULES = {
    "TOP": {
        # Main categories that are tops
        "categories": [
            "tops", "apparel", "outerwear", "clothing set"
        ],
        # Sub-categories that are tops
        "sub_categories": [
            "hoodie", "t shirt", "sweater", "sweatshirt", "jacket", "jackets",
            "tank top", "polo shirt", "shirts", "shirt", "weatherproof clothing",
            "co-ord set", "wearable items"
        ],
        # Keywords in title/tags that indicate a top
        "keywords": [
            "hoodie", "shirt", "sweater", "jacket", "top", "tee", "jersey",
            "pullover", "cardigan", "blazer", "coat", "vest"
        ]
    },
    "BOTTOM": {
        "categories": [
            "one-piece"
        ],
        "sub_categories": [
            "dress", "pants", "jeans", "shorts", "skirt", "trousers", "leggings"
        ],
        "keywords": [
            "pants", "jeans", "shorts", "skirt", "trousers", "leggings", "joggers",
            "dress", "bottom", "chinos"
        ]
    },
    "FOOTWEAR": {
        "categories": [
            "casual footwear", "performance footwear", "shoes", "sandals",
            "daily footwear", "formal footwear", "footwear accessories"
        ],
        "sub_categories": [
            "sneakers", "running shoes", "slides", "clogs", "hiking shoes",
            "oxfords", "boots", "loafers", "slippers", "shoe laces", "shoe trees",
            "sneaker care", "shoe racks & organizers"
        ],
        "keywords": [
            "sneaker", "shoe", "boot", "sandal", "slipper", "loafer", "oxford",
            "jordan", "dunk", "air max", "yeezy", "runner"
        ]
    },
    "ACCESSORY": {
        "categories": [
            "jewelry", "watches", "bags", "accessories", "wearable technology",
            "eyewear", "luggage"
        ],
        "sub_categories": [
            "bracelets", "rings", "necklaces & pendants", "earrings", "pendant",
            "chains", "analog watches", "digital watches", "quartz watches",
            "mechanical watches", "fitness trackers", "sunglasses",
            "protective eyewear", "wallets", "card holders", "belts", "caps",
            "backpacks & outdoor storage", "handbags", "totes", "duffel bags",
            "messenger & shoulder bags", "purses", "cases", "socks"
        ],
        "keywords": [
            "watch", "bracelet", "necklace", "ring", "earring", "chain",
            "wallet", "bag", "cap", "hat", "belt", "glasses", "sunglasses",
            "pendant", "tracker", "socks"
        ]
    }
}

# Items to exclude from outfit recommendations (not wearable fashion)
EXCLUDED_CATEGORIES = [
    "figures", "kitchen & dining accessories", "home & furniture accessories",
    "fragrances", "cosmetics", "drinkware & barware", "home decor",
    "consumer electronics accessories", "fitness & recovery", "health & wellness accessories",
    "paper products", "food storage", "winter sports gear", "haircare", "skincare",
    "medical supplies & devices", "pet feeding essentials", "kitchenware",
    "personal electronics", "kitchen tools", "dolls & playsets",
    "mental wellness & stress management", "camping & hiking", "pet outfitting",
    "desk & workspace essentials", "books & publications", "travel accessories",
    "tools and accessories", "small kitchen appliances", "cookware",
    "ride-on & play equipment", "games", "building & construction",
    "sexual health & wellbeing", "vitamins & supplements", "furniture",
    "writing & drawing instruments", "filing & documentation", "travel organizers",
    "baby & kids furniture", "outdoor apparel & accessories"
]


# ============================================================================
# COLOR EXTRACTION
# ============================================================================

# Comprehensive color dictionary with hex values
COLOR_DICTIONARY = {
    # Basic colors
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
    
    # Extended colors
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
    "multi": "#RAINBOW",
    "multicolor": "#RAINBOW",
    "rainbow": "#RAINBOW",
}

# Color families for harmony calculations
COLOR_FAMILIES = {
    "neutral": ["black", "white", "grey", "gray", "beige", "cream", "ivory", 
                "tan", "khaki", "taupe", "bone", "ash", "stone", "nude", 
                "champagne", "off-white", "offwhite", "charcoal", "graphite"],
    "warm": ["red", "orange", "yellow", "brown", "burgundy", "maroon", "coral",
             "gold", "tan", "peach", "salmon", "rust", "mustard", "crimson",
             "scarlet", "rose", "sand", "chocolate", "coffee", "caramel"],
    "cool": ["blue", "green", "purple", "pink", "navy", "teal", "turquoise",
             "mint", "lavender", "cyan", "indigo", "violet", "aqua", "forest"],
}


def extract_color(product: dict) -> dict:
    """
    Extract color information from a product.
    
    Uses a fallback chain:
    1. Check title for known color words
    2. Check tags for color mentions
    3. Check description for color words
    4. Return 'unknown' as fallback
    
    Returns:
        dict with 'primary', 'hex', and 'family' keys
    """
    # Combine all text sources for searching
    title = product.get("title", "").lower()
    tags = " ".join(product.get("tags", [])).lower()
    description = product.get("description", "").lower()
    
    # Build a prioritized search: title first, then tags, then description
    search_texts = [title, tags, description]
    
    for text in search_texts:
        if not text:
            continue
            
        # Check for each color (longer names first to avoid partial matches)
        sorted_colors = sorted(COLOR_DICTIONARY.keys(), key=len, reverse=True)
        
        for color in sorted_colors:
            # Use word boundary matching to avoid false positives
            # e.g., "red" shouldn't match "bored"
            pattern = r'\b' + re.escape(color) + r'\b'
            if re.search(pattern, text):
                # Determine color family
                family = "neutral"  # default
                for fam, colors in COLOR_FAMILIES.items():
                    if color in colors:
                        family = fam
                        break
                
                return {
                    "primary": color,
                    "hex": COLOR_DICTIONARY[color],
                    "family": family
                }
    
    # Fallback
    return {
        "primary": "unknown",
        "hex": None,
        "family": "unknown"
    }


# ============================================================================
# STYLE INFERENCE
# ============================================================================

# Style keywords for classification
STYLE_KEYWORDS = {
    "casual": [
        "casual", "everyday", "relaxed", "comfortable", "easy", "laid-back",
        "weekend", "chill", "basic", "simple"
    ],
    "formal": [
        "formal", "elegant", "office", "business", "professional", "dress",
        "suit", "corporate", "executive", "smart"
    ],
    "streetwear": [
        "street", "urban", "hip-hop", "skate", "graffiti", "hypebeast",
        "supreme", "off-white", "bape", "stussy", "palace"
    ],
    "athletic": [
        "sport", "running", "fitness", "gym", "training", "workout", "active",
        "performance", "athletic", "exercise", "yoga", "marathon"
    ],
    "vintage": [
        "vintage", "retro", "classic", "old-school", "throwback", "heritage",
        "nostalgic", "antique", "90s", "80s", "70s"
    ],
    "luxury": [
        "premium", "designer", "luxury", "high-end", "exclusive", "boutique",
        "couture", "fashion", "deluxe", "elite"
    ],
    "minimalist": [
        "minimal", "minimalist", "simple", "clean", "understated", "basic",
        "essential", "sleek", "modern"
    ],
    "bohemian": [
        "boho", "bohemian", "hippie", "free-spirit", "artsy", "eclectic",
        "ethnic", "tribal", "folk"
    ],
    "preppy": [
        "preppy", "ivy", "collegiate", "polo", "tennis", "yacht", "country club",
        "classic american"
    ],
    "grunge": [
        "grunge", "punk", "rock", "edgy", "alternative", "distressed", "ripped"
    ]
}


def infer_style(product: dict) -> list[str]:
    """
    Infer style tags from product data.
    
    Analyzes title, tags, description, and category to determine
    which style categories the product belongs to.
    
    Returns:
        List of style tags (e.g., ['casual', 'streetwear'])
    """
    # Combine all searchable text
    title = product.get("title", "").lower()
    tags = " ".join(product.get("tags", [])).lower()
    description = product.get("description", "").lower()
    category = product.get("category", "").lower()
    sub_category = product.get("sub_category", "").lower()
    
    all_text = f"{title} {tags} {description} {category} {sub_category}"
    
    detected_styles = []
    
    for style, keywords in STYLE_KEYWORDS.items():
        for keyword in keywords:
            if keyword in all_text:
                if style not in detected_styles:
                    detected_styles.append(style)
                break  # Found one keyword for this style, move to next style
    
    # If no styles detected, default to casual (most common)
    if not detected_styles:
        detected_styles = ["casual"]
    
    return detected_styles


# ============================================================================
# CATEGORY CLASSIFICATION
# ============================================================================

def classify_component_type(product: dict) -> str:
    """
    Classify a product into an outfit component type.
    
    Uses a priority-based matching system:
    1. Match against categories
    2. Match against sub-categories
    3. Match keywords in title/tags
    4. Return 'OTHER' if no match
    
    Returns:
        One of: 'TOP', 'BOTTOM', 'FOOTWEAR', 'ACCESSORY', 'OTHER'
    """
    category = product.get("category", "").lower()
    sub_category = product.get("sub_category", "").lower()
    title = product.get("title", "").lower()
    tags = " ".join(product.get("tags", [])).lower()
    
    # Check if excluded
    for excluded in EXCLUDED_CATEGORIES:
        if excluded.lower() in category:
            return "OTHER"
    
    # Check each component type
    for component_type, rules in COMPONENT_TYPE_RULES.items():
        # Check category match
        for cat in rules["categories"]:
            if cat.lower() in category.lower():
                return component_type
        
        # Check sub-category match
        for sub in rules["sub_categories"]:
            if sub.lower() in sub_category.lower():
                return component_type
        
        # Check keyword match in title/tags
        search_text = f"{title} {tags}"
        for keyword in rules["keywords"]:
            if keyword.lower() in search_text:
                return component_type
    
    return "OTHER"


# ============================================================================
# STATISTICS GENERATION
# ============================================================================

def calculate_statistics(products: list[dict], classifications: dict) -> dict:
    """
    Calculate comprehensive statistics about the product catalog.
    
    Returns:
        Dictionary with various statistics
    """
    stats = {
        "total_products": len(products),
        "wearable_products": sum(1 for p in products 
                                  if classifications[p["sku_id"]]["component_type"] != "OTHER"),
    }
    
    # Component type distribution
    component_counts = Counter(
        classifications[p["sku_id"]]["component_type"] for p in products
    )
    stats["component_distribution"] = dict(component_counts)
    
    # Category distribution
    category_counts = Counter(p["category"] for p in products)
    stats["category_distribution"] = dict(category_counts.most_common(20))
    
    # Price statistics
    prices = [p["price"] for p in products if p["price"] > 0]
    if prices:
        prices_sorted = sorted(prices)
        stats["price_stats"] = {
            "min": min(prices),
            "max": max(prices),
            "avg": round(sum(prices) / len(prices), 2),
            "median": prices_sorted[len(prices_sorted) // 2],
            "q1": prices_sorted[len(prices_sorted) // 4],
            "q3": prices_sorted[3 * len(prices_sorted) // 4],
        }
    
    # Color distribution
    color_counts = Counter(
        classifications[p["sku_id"]]["color"]["primary"] for p in products
    )
    stats["color_distribution"] = dict(color_counts.most_common(15))
    
    # Color family distribution
    family_counts = Counter(
        classifications[p["sku_id"]]["color"]["family"] for p in products
    )
    stats["color_family_distribution"] = dict(family_counts)
    
    # Style distribution
    style_counts = Counter()
    for p in products:
        for style in classifications[p["sku_id"]]["styles"]:
            style_counts[style] += 1
    stats["style_distribution"] = dict(style_counts.most_common())
    
    # Brand distribution
    brand_counts = Counter(p["brand"] for p in products if p["brand"])
    stats["top_brands"] = dict(brand_counts.most_common(10))
    
    # Gender distribution
    gender_counts = Counter()
    for p in products:
        gender_key = tuple(p["gender"])
        gender_counts[str(gender_key)] += 1
    stats["gender_distribution"] = dict(gender_counts)
    
    # Missing data analysis
    stats["missing_data"] = {
        "no_description": sum(1 for p in products if not p["description"]),
        "no_image": sum(1 for p in products if not p["image_url"]),
        "no_category": sum(1 for p in products if not p["category"]),
        "unknown_color": sum(1 for p in products 
                            if classifications[p["sku_id"]]["color"]["primary"] == "unknown"),
    }
    
    return stats


# ============================================================================
# REPORT GENERATION
# ============================================================================

def generate_report(products: list, classifications: dict, stats: dict) -> str:
    """
    Generate a markdown report with analysis findings.
    """
    report = []
    
    report.append("# Culture Circle Product Data Analysis Report")
    report.append("")
    report.append(f"**Generated:** Analysis of {stats['total_products']} products")
    report.append("")
    
    # Executive Summary
    report.append("## Executive Summary")
    report.append("")
    report.append(f"- **Total Products:** {stats['total_products']}")
    report.append(f"- **Wearable Fashion Items:** {stats['wearable_products']} ({round(100*stats['wearable_products']/stats['total_products'])}%)")
    report.append(f"- **Average Price:** ₹{stats['price_stats']['avg']:,.2f}")
    report.append(f"- **Price Range:** ₹{stats['price_stats']['min']:,.0f} - ₹{stats['price_stats']['max']:,.0f}")
    report.append("")
    
    # Component Distribution
    report.append("## Outfit Component Distribution")
    report.append("")
    report.append("| Component | Count | Percentage |")
    report.append("|-----------|-------|------------|")
    for comp, count in sorted(stats["component_distribution"].items(), 
                               key=lambda x: x[1], reverse=True):
        pct = round(100 * count / stats['total_products'])
        report.append(f"| {comp} | {count} | {pct}% |")
    report.append("")
    
    # Color Distribution
    report.append("## Color Distribution")
    report.append("")
    report.append("### Top 15 Colors")
    report.append("")
    report.append("| Color | Count |")
    report.append("|-------|-------|")
    for color, count in stats["color_distribution"].items():
        report.append(f"| {color.capitalize()} | {count} |")
    report.append("")
    
    report.append("### Color Family Distribution")
    report.append("")
    for family, count in stats["color_family_distribution"].items():
        report.append(f"- **{family.capitalize()}:** {count} products")
    report.append("")
    
    # Style Distribution
    report.append("## Style Distribution")
    report.append("")
    report.append("| Style | Count |")
    report.append("|-------|-------|")
    for style, count in stats["style_distribution"].items():
        report.append(f"| {style.capitalize()} | {count} |")
    report.append("")
    
    # Price Distribution
    report.append("## Price Analysis")
    report.append("")
    ps = stats["price_stats"]
    report.append(f"- **Minimum:** ₹{ps['min']:,.0f}")
    report.append(f"- **Q1 (25%):** ₹{ps['q1']:,.0f}")
    report.append(f"- **Median (50%):** ₹{ps['median']:,.0f}")
    report.append(f"- **Q3 (75%):** ₹{ps['q3']:,.0f}")
    report.append(f"- **Maximum:** ₹{ps['max']:,.0f}")
    report.append(f"- **Average:** ₹{ps['avg']:,.2f}")
    report.append("")
    
    # Price tiers
    report.append("### Price Tier Distribution")
    report.append("")
    budget = sum(1 for p in products if p["price"] < 2000)
    mid = sum(1 for p in products if 2000 <= p["price"] < 5000)
    premium = sum(1 for p in products if 5000 <= p["price"] < 10000)
    luxury = sum(1 for p in products if p["price"] >= 10000)
    report.append(f"- **Budget (<₹2,000):** {budget} products")
    report.append(f"- **Mid-Range (₹2,000-5,000):** {mid} products")
    report.append(f"- **Premium (₹5,000-10,000):** {premium} products")
    report.append(f"- **Luxury (>₹10,000):** {luxury} products")
    report.append("")
    
    # Top Brands
    report.append("## Top 10 Brands")
    report.append("")
    report.append("| Brand | Products |")
    report.append("|-------|----------|")
    for brand, count in stats["top_brands"].items():
        report.append(f"| {brand} | {count} |")
    report.append("")
    
    # Data Quality
    report.append("## Data Quality Analysis")
    report.append("")
    md = stats["missing_data"]
    report.append(f"- **Missing Description:** {md['no_description']} products ({round(100*md['no_description']/stats['total_products'])}%)")
    report.append(f"- **Missing Image:** {md['no_image']} products")
    report.append(f"- **Missing Category:** {md['no_category']} products")
    report.append(f"- **Unknown Color:** {md['unknown_color']} products ({round(100*md['unknown_color']/stats['total_products'])}%)")
    report.append("")
    
    # Recommendations
    report.append("## Recommendations for Outfit Generation")
    report.append("")
    report.append("### Strengths")
    report.append("- Good variety of **TOPS** and **FOOTWEAR**")
    report.append("- Strong **ACCESSORY** selection (watches, jewelry)")
    report.append("- Diverse price range for different budgets")
    report.append("")
    report.append("### Challenges")
    report.append("- **Limited BOTTOMS** - May need to focus on top+footwear+accessory outfits")
    report.append("- High number of non-wearable items (collectibles, home decor)")
    report.append("- Many products have unknown colors - consider image-based extraction")
    report.append("")
    report.append("### Suggested Outfit Formulas")
    report.append("1. **Top + Footwear + Accessory** (most common combination)")
    report.append("2. **Top + Bottom + Footwear** (when bottoms available)")
    report.append("3. **Footwear + Multiple Accessories** (sneaker-focused looks)")
    report.append("")
    
    return "\n".join(report)


# ============================================================================
# MAIN FUNCTION
# ============================================================================

def analyze_data(input_path: Path = None, 
                 mappings_path: Path = None,
                 report_path: Path = None) -> dict:
    """
    Main entry point for data analysis.
    
    Loads product data, classifies each product, and generates outputs.
    """
    input_path = input_path or INPUT_JSON_PATH
    mappings_path = mappings_path or CATEGORY_MAPPINGS_PATH
    report_path = report_path or REPORT_PATH
    
    print(f"📖 Loading products from: {input_path}")
    
    with open(input_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    products = data["products"]
    print(f"   Loaded {len(products)} products")
    
    # Classify each product
    print("🔄 Classifying products...")
    classifications = {}
    
    for product in products:
        sku = product["sku_id"]
        classifications[sku] = {
            "component_type": classify_component_type(product),
            "color": extract_color(product),
            "styles": infer_style(product)
        }
    
    # Calculate statistics
    print("📊 Calculating statistics...")
    stats = calculate_statistics(products, classifications)
    
    # Build output structure
    output = {
        "component_types": {
            comp: rules["sub_categories"] + rules["categories"]
            for comp, rules in COMPONENT_TYPE_RULES.items()
        },
        "color_map": COLOR_DICTIONARY,
        "color_families": COLOR_FAMILIES,
        "style_keywords": STYLE_KEYWORDS,
        "product_classifications": classifications,
        "statistics": stats
    }
    
    # Save category mappings
    print(f"💾 Saving category mappings to: {mappings_path}")
    with open(mappings_path, 'w', encoding='utf-8') as f:
        json.dump(output, f, indent=2, ensure_ascii=False)
    
    # Generate and save report
    print(f"📝 Generating report: {report_path}")
    report = generate_report(products, classifications, stats)
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(report)
    
    # Print summary
    print("\n✅ Analysis complete!")
    print(f"\n📊 Component Distribution:")
    for comp, count in sorted(stats["component_distribution"].items(), 
                               key=lambda x: x[1], reverse=True):
        pct = round(100 * count / stats['total_products'])
        print(f"   {comp}: {count} ({pct}%)")
    
    print(f"\n🎨 Top 5 Colors:")
    for color, count in list(stats["color_distribution"].items())[:5]:
        print(f"   {color}: {count}")
    
    return output


# ============================================================================
# CLI
# ============================================================================

if __name__ == "__main__":
    try:
        analyze_data()
        print(f"\n🎉 Analysis complete! Check the output files.")
    except FileNotFoundError as e:
        print(f"❌ Error: {e}")
        exit(1)
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        exit(1)
