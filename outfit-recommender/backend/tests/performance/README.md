# Performance Testing Suite

## Overview
Comprehensive performance testing for the Outfit Recommender API using pytest and locust.

---

## Setup

```bash
# Install dependencies
pip install pytest pytest-asyncio httpx locust

# Start the backend server
cd outfit-recommender/backend
uvicorn main:app --reload
```

---

## Running Tests

### Pytest Performance Tests

```bash
cd outfit-recommender/backend

# Run all performance tests
pytest tests/performance/ -v -s

# Run specific test file
pytest tests/performance/test_recommendation_speed.py -v -s

# Run with timing report
pytest tests/performance/ -v -s --durations=10
```

### Locust Load Tests

```bash
cd outfit-recommender/backend/tests/performance

# Interactive web UI (http://localhost:8089)
locust -f locustfile.py --host=http://localhost:8000

# Headless mode: 100 users, 10 users/sec spawn rate, 5 minutes
locust -f locustfile.py --host=http://localhost:8000 \
    --headless -u 100 -r 10 -t 5m \
    --html=report.html
```

---

## Test Files

| File | Purpose |
|------|---------|
| `conftest.py` | Shared fixtures, utilities, thresholds |
| `test_recommendation_speed.py` | Response time validation, percentiles |
| `test_concurrent_requests.py` | 50 concurrent users, race detection |
| `test_cache_efficiency.py` | Cache hit rate, timing comparisons |
| `locustfile.py` | Realistic load simulation |

---

## Interpreting Results

### Response Time Thresholds
- **P50**: < 500ms (median response)
- **P95**: < 800ms (95th percentile)
- **P99**: < 950ms (99th percentile)
- **Max**: < 1000ms (all requests)

### Cache Performance
- **Hit Rate Target**: > 80%
- **Expected Speedup**: 2-5x faster with cache hits

### Load Test Metrics
- **Success Rate**: > 95%
- **Error Rate**: < 5%
- **RPS Target**: 50+ requests/second with 100 users

---

## Troubleshooting

**Slow responses**: Check if cache is warming up. First requests will be slower.

**High error rate**: Ensure backend server is running and has enough resources.

**Cache misses**: Verify cache configuration in `app/core/cache.py`.
