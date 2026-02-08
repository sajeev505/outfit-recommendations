"""
Data Loading Script for Culture Circle Outfit Recommendation System

This script reads the Excel product data, normalizes it, and outputs a clean JSON file.

Key transformations:
1. Parse 'tags' column from string representation to actual Python list
2. Normalize 'gender' field to consistent format
3. Handle missing values gracefully
4. Rename columns to match the API schema

Usage:
    python -m app.utils.load_data
    
    Or import and call:
    from app.utils.load_data import load_and_clean_data
    products = load_and_clean_data()
"""

import ast
import json
import os
from pathlib import Path
from typing import Any


# ============================================================================
# CONFIGURATION
# ============================================================================

# Path to the source Excel file (relative to project root)
EXCEL_FILE_PATH = Path(__file__).parent.parent.parent.parent.parent / "problem Statement" / "Culture Circle Project Data without images.xlsx"

# Output JSON file path
OUTPUT_JSON_PATH = Path(__file__).parent.parent.parent.parent / "data" / "products_clean.json"


# ============================================================================
# GENDER NORMALIZATION MAPPING
# ============================================================================

# Maps all possible gender variations to a standardized format
# The output is always a list to support potential multi-gender products in the future
GENDER_MAPPING = {
    # Male variations
    "male": ["male"],
    "Male": ["male"],
    "MALE": ["male"],
    "men": ["male"],
    "Men": ["male"],
    "MEN": ["male"],
    "man": ["male"],
    "Man": ["male"],
    
    # Female variations
    "female": ["female"],
    "Female": ["female"],
    "FEMALE": ["female"],
    "women": ["female"],
    "Women": ["female"],
    "WOMEN": ["female"],
    "woman": ["female"],
    "Woman": ["female"],
    
    # Unisex variations
    "unisex": ["unisex"],
    "Unisex": ["unisex"],
    "UNISEX": ["unisex"],
}

# Default gender when value is missing or unrecognized
DEFAULT_GENDER = ["unisex"]


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def parse_tags(tags_string: Any) -> list[str]:
    """
    Parse the 'tags' column from a string representation to an actual list.
    
    The Excel file stores tags as strings like: "['tag1', 'tag2', 'tag3']"
    This function safely converts them to actual Python lists.
    
    Args:
        tags_string: The raw tags value from the Excel file
        
    Returns:
        A list of tag strings, or empty list if parsing fails
        
    Examples:
        >>> parse_tags("['winter', 'jacket']")
        ['winter', 'jacket']
        >>> parse_tags(None)
        []
        >>> parse_tags("invalid")
        []
    """
    # Handle missing values
    if tags_string is None or (isinstance(tags_string, float) and str(tags_string) == 'nan'):
        return []
    
    # Already a list (shouldn't happen, but handle it)
    if isinstance(tags_string, list):
        return [str(tag).strip() for tag in tags_string]
    
    # Convert to string and try to parse
    tags_str = str(tags_string).strip()
    
    if not tags_str or tags_str.lower() == 'nan':
        return []
    
    try:
        # Use ast.literal_eval for safe parsing of Python literals
        # This is safer than eval() as it only parses literals, not arbitrary code
        parsed = ast.literal_eval(tags_str)
        
        if isinstance(parsed, list):
            # Ensure all items are strings and stripped of whitespace
            return [str(tag).strip() for tag in parsed if tag]
        else:
            # If it parsed to something other than a list, wrap it
            return [str(parsed).strip()] if parsed else []
            
    except (ValueError, SyntaxError) as e:
        # If parsing fails, try to extract tags manually
        # This handles malformed data like: "tag1, tag2, tag3"
        if ',' in tags_str:
            return [tag.strip().strip("'\"[]") for tag in tags_str.split(',') if tag.strip()]
        elif tags_str:
            return [tags_str.strip("'\"[]")]
        return []


def normalize_gender(gender_value: Any) -> list[str]:
    """
    Normalize the 'gender' field to a consistent format.
    
    Args:
        gender_value: The raw gender value from the Excel file
        
    Returns:
        A list containing the normalized gender: ["male"], ["female"], or ["unisex"]
        
    Examples:
        >>> normalize_gender("male")
        ['male']
        >>> normalize_gender("Women")
        ['female']
        >>> normalize_gender(None)
        ['unisex']
    """
    # Handle missing values (pandas NaN becomes float 'nan')
    if gender_value is None:
        return DEFAULT_GENDER
    
    if isinstance(gender_value, float):
        # NaN check
        import math
        if math.isnan(gender_value):
            return DEFAULT_GENDER
    
    # Convert to string and look up in mapping
    gender_str = str(gender_value).strip()
    
    if not gender_str or gender_str.lower() == 'nan':
        return DEFAULT_GENDER
    
    # Return mapped value or default if not found
    return GENDER_MAPPING.get(gender_str, DEFAULT_GENDER)


def safe_string(value: Any, default: str = "") -> str:
    """
    Safely convert a value to string, handling NaN and None.
    
    Args:
        value: Any value to convert
        default: Default string if value is missing
        
    Returns:
        The value as a string, or default if missing/NaN
    """
    if value is None:
        return default
    
    if isinstance(value, float):
        import math
        if math.isnan(value):
            return default
    
    result = str(value).strip()
    return result if result and result.lower() != 'nan' else default


def safe_number(value: Any, default: float = 0.0) -> float:
    """
    Safely convert a value to a number, handling NaN and None.
    
    Args:
        value: Any value to convert
        default: Default number if value is missing
        
    Returns:
        The value as a float, or default if missing/NaN
    """
    if value is None:
        return default
    
    try:
        import math
        num = float(value)
        return default if math.isnan(num) else num
    except (ValueError, TypeError):
        return default


# ============================================================================
# MAIN DATA LOADING FUNCTION
# ============================================================================

def load_and_clean_data(excel_path: Path = None, output_path: Path = None) -> dict:
    """
    Load Excel data, clean and normalize it, and save to JSON.
    
    This is the main entry point for data loading. It:
    1. Reads the Excel file using pandas
    2. Transforms each row according to the output schema
    3. Normalizes gender and parses tags
    4. Handles missing values gracefully
    5. Saves the result to a JSON file
    
    Args:
        excel_path: Path to the Excel file (uses default if None)
        output_path: Path for the output JSON (uses default if None)
        
    Returns:
        A dictionary with a 'products' key containing the list of products
        
    Raises:
        FileNotFoundError: If the Excel file doesn't exist
        ValueError: If the Excel file has unexpected structure
    """
    import pandas as pd
    
    # Use default paths if not provided
    excel_path = excel_path or EXCEL_FILE_PATH
    output_path = output_path or OUTPUT_JSON_PATH
    
    print(f"📖 Reading Excel file: {excel_path}")
    
    # Verify file exists
    if not excel_path.exists():
        raise FileNotFoundError(f"Excel file not found: {excel_path}")
    
    # Read Excel file
    df = pd.read_excel(excel_path)
    print(f"   Found {len(df)} products with {len(df.columns)} columns")
    
    # Verify expected columns exist
    expected_columns = ['sku_id', 'title', 'category', 'sub_category', 'lowest_price', 
                       'brand_name', 'gender', 'tags', 'description', 'featured_image']
    missing_columns = [col for col in expected_columns if col not in df.columns]
    if missing_columns:
        print(f"   ⚠️  Warning: Missing expected columns: {missing_columns}")
    
    # Transform each row
    print("🔄 Transforming data...")
    products = []
    
    for idx, row in df.iterrows():
        product = {
            # Required fields - direct mapping
            "sku_id": safe_string(row.get('sku_id'), f"unknown_{idx}"),
            "title": safe_string(row.get('title'), "Untitled Product"),
            
            # Category fields
            "category": safe_string(row.get('category'), ""),
            "sub_category": safe_string(row.get('sub_category'), ""),
            "product_type": safe_string(row.get('product_type'), ""),
            
            # Price - rename from lowest_price
            "price": safe_number(row.get('lowest_price'), 0),
            
            # Brand - rename from brand_name
            "brand": safe_string(row.get('brand_name'), ""),
            
            # Gender - normalized
            "gender": normalize_gender(row.get('gender')),
            
            # Tags - parsed from string representation
            "tags": parse_tags(row.get('tags')),
            
            # Description
            "description": safe_string(row.get('description'), ""),
            
            # Image URL - rename from featured_image
            "image_url": safe_string(row.get('featured_image'), ""),
        }
        products.append(product)
    
    # Wrap in container object
    result = {"products": products}
    
    # Save to JSON
    print(f"💾 Saving to: {output_path}")
    
    # Ensure output directory exists
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    
    print(f"✅ Successfully saved {len(products)} products")
    
    # Print summary statistics
    print("\n📊 Data Summary:")
    print(f"   Total products: {len(products)}")
    print(f"   Products with images: {sum(1 for p in products if p['image_url'])}")
    print(f"   Products with descriptions: {sum(1 for p in products if p['description'])}")
    print(f"   Products with tags: {sum(1 for p in products if p['tags'])}")
    
    # Gender distribution
    gender_counts = {}
    for p in products:
        g = tuple(p['gender'])
        gender_counts[g] = gender_counts.get(g, 0) + 1
    print(f"   Gender distribution: {dict(gender_counts)}")
    
    return result


# ============================================================================
# COMMAND LINE INTERFACE
# ============================================================================

if __name__ == "__main__":
    """
    Run as a standalone script to process the data.
    
    Usage:
        python -m app.utils.load_data
        
    Or from the backend directory:
        python app/utils/load_data.py
    """
    try:
        result = load_and_clean_data()
        print(f"\n🎉 Data loading complete! Check {OUTPUT_JSON_PATH}")
    except FileNotFoundError as e:
        print(f"❌ Error: {e}")
        print("   Make sure the Excel file is in the correct location.")
        exit(1)
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        exit(1)
