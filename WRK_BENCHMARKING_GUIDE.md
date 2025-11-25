# WRK Benchmarking Guide

## Overview

This project includes **two benchmarking approaches**:

1. **Python HTTP Client** (`benchmark.py`) - Simple, concurrent HTTP requests
2. **WRK Load Testing** (`wrk_benchmark.py`) - Professional-grade HTTP benchmarking ⭐ **NEW**

## Why WRK?

`wrk` is a modern HTTP benchmarking tool that provides:

### Advantages over Simple HTTP Clients:

✅ **Accurate Latency Measurements**
- Uses HDR (High Dynamic Range) histograms
- Properly accounts for coordinated omission
- More accurate percentile calculations (p50, p75, p90, p99)

✅ **Better Concurrency Handling**
- Efficient event loop (epoll/kqueue)
- Can sustain higher load with fewer resources
- More realistic connection pooling

✅ **Professional Metrics**
- Request/response rates
- Latency distribution
- Transfer rates
- Socket errors (connect, read, write, timeout)

✅ **Realistic Load Patterns**
- Sustains constant load over time
- Better thread management
- More accurate for capacity planning

### When to Use Each Tool:

| Scenario | Use | Reason |
|----------|-----|--------|
| Quick sanity check | `benchmark.py` | Fast, simple, good for smoke testing |
| Production-like testing | `wrk_benchmark.py` | Accurate, professional metrics |
| Comparing implementations | Both | Different perspectives on performance |
| Capacity planning | `wrk_benchmark.py` | Realistic sustained load |
| CI/CD pipeline | `benchmark.py` | Faster (5-10 min vs 15-20 min) |

## Running WRK Benchmarks

### Prerequisites

```bash
# Install wrk (if not already installed)
brew install wrk

# Verify installation
wrk --version
```

### Start All Servers

```bash
# Terminal 1 - WebFlux/Netty (port 8080)
cd webflux-netty && ./gradlew bootRun

# Terminal 2 - WebFlux/Tomcat (port 8081)
cd webflux-tomcat && ./gradlew bootRun

# Terminal 3 - Spring MVC (port 8082)
cd webflux-mvc && ./gradlew bootRun
```

### Run WRK Benchmark

```bash
# From project root
python3 wrk_benchmark.py
```

**Duration:** Approximately 15-20 minutes
- 3 servers × 5 endpoints × 4 load scenarios = 60 tests
- Each test runs for 30 seconds
- Plus warmup and cooldown periods

## Test Scenarios

The benchmark runs 4 different load levels:

### 1. Low Load (10 connections)
- **Threads:** 2
- **Connections:** 10
- **Duration:** 30 seconds
- **Use case:** Light traffic, baseline performance

### 2. Medium Load (50 connections)
- **Threads:** 4
- **Connections:** 50
- **Duration:** 30 seconds
- **Use case:** Normal production traffic

### 3. High Load (100 connections)
- **Threads:** 8
- **Connections:** 100
- **Duration:** 30 seconds
- **Use case:** Peak traffic conditions

### 4. Very High Load (200 connections)
- **Threads:** 16
- **Connections:** 200
- **Duration:** 30 seconds
- **Use case:** Stress testing, capacity limits

## Understanding WRK Output

### Sample WRK Output:

```
Running 30s test @ http://localhost:8080/api/simple
  4 threads and 50 connections
  Thread Stats   Avg      Stdev     Max   +/- Stdev
    Latency     2.45ms    1.23ms  45.67ms   89.23%
    Req/Sec     5.23k   456.78    6.78k    78.90%
  Latency Distribution
     50%    2.12ms
     75%    2.89ms
     90%    3.45ms
     99%    5.67ms
  625234 requests in 30.01s, 89.34MB read
Requests/sec:  20834.56
Transfer/sec:      2.98MB
```

### Key Metrics Explained:

**Latency:**
- **Avg:** Average response time
- **Stdev:** Standard deviation (consistency indicator)
- **Max:** Worst-case latency
- **+/- Stdev:** Percentage within one standard deviation

**Request Rate:**
- **Req/Sec:** Requests per second per thread
- **Avg/Stdev/Max:** Statistics across all threads

**Percentiles (Most Important!):**
- **50% (p50):** Median - half of requests faster than this
- **75% (p75):** 75% of requests faster than this
- **90% (p90):** 90% of requests faster than this
- **99% (p99):** Only 1% of requests slower - critical for SLAs!

**Overall:**
- **Requests/sec:** Total throughput
- **Transfer/sec:** Network bandwidth used

**Errors:** (if any)
- **connect:** Failed connections
- **read:** Read errors
- **write:** Write errors
- **timeout:** Request timeouts

## Results Output

After running, you'll find:

### 1. `wrk-results/raw_results.json`
Complete JSON data for all tests. Useful for custom analysis or visualization.

### 2. `wrk-results/summary.json`
Aggregated statistics per server:
- Average RPS
- Total requests processed
- Total errors
- Error rate percentage

### 3. `wrk-results/WRK_REPORT.md`
Human-readable markdown report with:
- Comparison tables by scenario
- Performance rankings
- Error analysis
- Summary statistics

## Interpreting Results

### What to Look For:

**1. Throughput (RPS - Requests Per Second)**
```
Higher = Better
- Netty:  20,000 RPS  ✓ Excellent
- Tomcat:  5,000 RPS  ⚠️ Needs investigation
- MVC:     3,000 RPS  ❌ Poor for I/O-bound
```

**2. Tail Latencies (p95, p99)**
```
Lower = Better
- Netty:  p99 = 10ms   ✓ Consistent
- Tomcat: p99 = 500ms  ⚠️ Occasional spikes
- MVC:    p99 = 2000ms ❌ Severe queuing
```

The gap between p50 and p99 reveals stability:
- Small gap: Predictable, stable
- Large gap: Occasional severe slowdowns

**3. Error Rates**
```
- Netty:  0 errors     ✓ Reliable
- Tomcat: 18 timeouts  ⚠️ Overloaded
- MVC:    245 timeouts ❌ Cannot handle load
```

### Red Flags:

🚩 **High p99 latency** (> 10x p50) - Thread pool exhaustion, queuing
🚩 **Timeout errors** - Server cannot keep up with load
🚩 **Low RPS with high connections** - Concurrency issues
🚩 **Increasing latency over time** - Memory leaks, resource exhaustion

## Comparing Benchmark Results

Run both benchmarks and compare:

### Python Benchmark (`benchmark.py`)
```bash
python3 benchmark.py          # ~10 minutes
python3 analyze_results.py    # Generate report
cat BENCHMARK_REPORT.md
```

**Strengths:**
- Faster execution
- Good for quick iterations
- Simple to understand

**Limitations:**
- Less accurate latency measurements
- Can't sustain very high loads
- Coordinated omission issue

### WRK Benchmark (`wrk_benchmark.py`)
```bash
python3 wrk_benchmark.py      # ~20 minutes
cat wrk-results/WRK_REPORT.md
```

**Strengths:**
- Professional-grade accuracy
- Better percentile calculations
- Handles high loads efficiently
- Production-realistic testing

**Limitations:**
- Takes longer to run
- Requires wrk installation

### Combined Analysis:

1. Run `benchmark.py` first for quick overview
2. If results are unexpected, run `wrk_benchmark.py` for detailed investigation
3. Compare findings - they should be consistent
4. Use WRK results for production capacity planning

## Advanced Usage

### Custom Scenarios

Edit `wrk_benchmark.py` to add custom scenarios:

```python
SCENARIOS = [
    # (threads, connections, duration, description)
    (2, 10, "30s", "Low load"),
    (8, 150, "60s", "Custom sustained load"),  # Your scenario
]
```

### Testing Specific Endpoints

Comment out endpoints you don't need:

```python
ENDPOINTS = [
    {"path": "/api/simple", "name": "simple", "description": "Instant response"},
    # {"path": "/api/db-query", "name": "db-query", ...},  # Skip this one
]
```

### Longer Duration Tests

For soak testing (checking memory leaks, performance degradation):

```python
SCENARIOS = [
    (8, 100, "10m", "10-minute sustained load"),
]
```

## Troubleshooting

### "wrk not found"
```bash
brew install wrk
# or check path and update WRK_PATH in script
```

### Servers not responding
```bash
# Check servers are running on expected ports
curl http://localhost:8080/api/simple
curl http://localhost:8081/api/simple
curl http://localhost:8082/api/simple
```

### Too many timeouts
- Reduce connection count in SCENARIOS
- Increase server thread pool size
- Check system file descriptor limits: `ulimit -n`

### Out of memory
- Reduce concurrent tests
- Lower connection counts
- Increase server heap: `-Xmx1g -Xms1g`

## Best Practices

1. **Warm up servers** before benchmarking (first few requests are slower)
2. **Run multiple times** to verify consistency
3. **Monitor resources** during tests (CPU, memory, threads)
4. **Test incrementally** - start with low load, increase gradually
5. **Compare against baseline** - establish baseline performance first
6. **Document test conditions** - hardware, network, other processes running

## Summary

Use WRK benchmarking when you need:
- ✅ Accurate production-like performance testing
- ✅ Detailed percentile analysis for SLA planning
- ✅ Capacity planning and stress testing
- ✅ Professional metrics for reports

It's the gold standard for HTTP benchmarking and will give you confidence in your performance numbers!
