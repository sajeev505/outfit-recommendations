# Backend Test Suite

Comprehensive test suite for the Outfit Recommender API with >80% code coverage target.

## Test Structure

```
tests/
├── conftest.py                    # Shared fixtures and utilities
├── test_color_service.py          # Color harmony tests
├── test_style_service.py          # Style compatibility tests
├── test_recommendation_engine.py  # Recommendation engine tests
├── test_api_endpoints.py          # API endpoint tests
├── test_data_quality.py           # Data validation tests
└── performance/                   # Performance tests
    ├── conftest.py               # Performance test fixtures
    ├── locustfile.py             # Load testing script
    ├── test_cache_efficiency.py  # Cache performance tests
    ├── test_concurrent_requests.py
    └── test_recommendation_speed.py
```

## Running Tests

### Run All Tests
```bash
cd backend
pytest
```

### Run with Coverage Report
```bash
pytest --cov=app --cov-report=html --cov-report=term-missing
```

### Run Specific Test File
```bash
pytest tests/test_color_service.py
pytest tests/test_style_service.py
pytest tests/test_recommendation_engine.py
pytest tests/test_api_endpoints.py
pytest tests/test_data_quality.py
```

### Run Specific Test Class
```bash
pytest tests/test_color_service.py::TestColorService
```

### Run with Verbose Output
```bash
pytest -v
```

### Run and Stop on First Failure
```bash
pytest -x
```

### Run Only Fast Tests (exclude slow/performance)
```bash
pytest -m "not slow and not performance"
```

## Test Coverage Targets

| Module | Target | Description |
|--------|--------|-------------|
| `color_service.py` | >80% | Color harmony calculations |
| `style_service.py` | >80% | Style compatibility scoring |
| `recommendation_service.py` | >80% | Core recommendation engine |
| `api/recommendations.py` | >80% | API endpoints |
| Data Quality | 100% pass | Product data validation |

## Test Categories

### Unit Tests
- `test_color_service.py` - Tests color conversion, harmony calculations
- `test_style_service.py` - Tests style compatibility, extraction
- `test_recommendation_engine.py` - Tests filtering, scoring, generation

### Integration Tests
- `test_api_endpoints.py` - Tests API request/response cycle

### Data Quality Tests
- `test_data_quality.py` - Validates product data integrity

### Performance Tests
- `tests/performance/` - Load testing and benchmarks

## Key Fixtures

### Product Fixtures
- `sample_product` - Single sample product
- `sample_products` - List covering all categories
- `diverse_product_catalog` - Large diverse catalog

### Service Fixtures
- `color_service` - ColorService instance
- `style_service` - StyleService instance
- `recommendation_engine` - Engine with test data

### Mock Fixtures
- `mock_recommendation_engine` - Mocked engine for API tests

## Writing New Tests

1. Use fixtures from `conftest.py`
2. Follow naming convention: `test_<feature>_<scenario>`
3. Group related tests in classes
4. Use descriptive docstrings
5. Add appropriate markers for slow/integration tests

Example:
```python
class TestFeature:
    """Tests for feature X."""
    
    def test_feature_normal_case(self, sample_product):
        """Test feature X with normal input."""
        result = feature_function(sample_product)
        assert result is not None
    
    def test_feature_edge_case(self):
        """Test feature X with edge case."""
        with pytest.raises(ValueError):
            feature_function(None)
```

## Generating Coverage Report

```bash
# Terminal report
pytest --cov=app --cov-report=term-missing

# HTML report (open htmlcov/index.html)
pytest --cov=app --cov-report=html

# XML report (for CI/CD)
pytest --cov=app --cov-report=xml
```

## Performance Testing with Locust

```bash
cd backend
locust -f tests/performance/locustfile.py --host=http://localhost:8000
```

Then open http://localhost:8089 to run load tests.
