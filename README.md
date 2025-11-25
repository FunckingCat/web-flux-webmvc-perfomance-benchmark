# WebFlux vs Spring MVC Performance Benchmark

A comprehensive benchmark comparing reactive Spring WebFlux on different servers (Netty, Tomcat) versus traditional blocking Spring MVC.

## Overview

This project contains **three Spring Boot applications**:

1. **webflux-netty** (port 8080) - Spring WebFlux on Netty (reactive, event-loop based)
2. **webflux-tomcat** (port 8081) - Spring WebFlux on Tomcat (reactive APIs on thread-pool architecture)
3. **webflux-mvc** (port 8082) - Spring MVC on Tomcat (blocking, traditional servlet model)

## Key Difference: Coroutines with `runBlocking`

All three implementations use Kotlin coroutine syntax (`delay()`), but they behave **very differently**:

### WebFlux (Netty & Tomcat) - Truly Non-Blocking

```kotlin
GET("/api/db-query") {
    delay(50)  // Suspends coroutine, does NOT block thread
    ServerResponse.ok().bodyValueAndAwait(...)
}
```

- ✅ Non-blocking reactive code
- ✅ Thread can handle other requests during delay
- ✅ Uses Reactor Mono/Flux under the hood

### Spring MVC - Blocking with Coroutine Syntax Sugar

```kotlin
@GetMapping("/api/db-query")
fun dbQuery(): Map<String, Any> = runBlocking {
    delay(50)  // Blocks the thread despite coroutine syntax!
    return mapOf(...)
}
```

- ❌ `runBlocking` **blocks the thread** waiting for coroutine to complete
- ❌ Thread cannot handle other requests during delay
- ❌ Traditional blocking servlet model
- ⚠️ Coroutine syntax is misleading - it's still blocking!

**This is a critical distinction!** The MVC version has coroutine syntax for consistency, but `runBlocking` makes it behave like traditional blocking code.

## Why Test Spring MVC?

Testing Spring MVC alongside WebFlux reveals:

1. **The impact of truly non-blocking I/O** vs blocking with coroutine syntax
2. **How much architecture matters** beyond API/syntax choices
3. **Real-world thread pool exhaustion** under blocking I/O
4. **Whether coroutine syntax provides any benefit** without reactive architecture

## Expected Differences

| Aspect | WebFlux/Netty | WebFlux/Tomcat | Spring MVC |
|--------|---------------|----------------|------------|
| **I/O Model** | Non-blocking | Non-blocking | **Blocking** |
| **Thread Behavior** | Never blocks | Thread pool overhead | **Blocks on I/O** |
| **Concurrency** | Event loop | Thread pool with async | **Thread pool, blocking** |
| **Under Load** | Scales well | Some overhead | **Thread exhaustion** |

**Hypothesis:** Spring MVC should perform worst under high concurrency with I/O-bound operations, as threads block waiting for delays to complete.

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Request Load (c=50)                      │
└───────────────────────┬─────────────────────────────────────┘
                        │
        ┌───────────────┼───────────────┐
        │               │               │
        ▼               ▼               ▼
┌───────────────┐ ┌───────────────┐ ┌───────────────┐
│ WebFlux/Netty │ │WebFlux/Tomcat │ │  Spring MVC   │
│   Port 8080   │ │   Port 8081   │ │   Port 8082   │
└───────┬───────┘ └───────┬───────┘ └───────┬───────┘
        │                 │                 │
        ▼                 ▼                 ▼
┌───────────────┐ ┌───────────────┐ ┌───────────────┐
│ Event Loop    │ │ Thread Pool   │ │ Thread Pool   │
│ (8 threads)   │ │ + AsyncContext│ │ (blocking)    │
│ Non-blocking  │ │ Reactive APIs │ │ runBlocking   │
└───────────────┘ └───────────────┘ └───────────────┘
```

## Running the Benchmark

### 1. Start All Three Servers

```bash
# Terminal 1 - WebFlux/Netty
cd webflux-netty
./gradlew bootRun

# Terminal 2 - WebFlux/Tomcat
cd webflux-tomcat
./gradlew bootRun

# Terminal 3 - Spring MVC
cd webflux-mvc
./gradlew bootRun
```

### 2. Run Benchmarks

**Two benchmarking options available:**

#### Option A: Python HTTP Client (Fast - ~10 minutes)
```bash
python3 benchmark.py
python3 analyze_results.py  # Generate report
```

Good for quick iterations and smoke testing.

#### Option B: WRK Professional Load Testing (Thorough - ~20 minutes)
```bash
python3 wrk_benchmark.py
```

Professional-grade benchmarking with accurate latency measurements. See [WRK_BENCHMARKING_GUIDE.md](WRK_BENCHMARKING_GUIDE.md) for details.

**Recommended: Run both for comprehensive analysis!**

The benchmarks test 5 endpoints at multiple concurrency levels:
- `/api/simple` - Minimal processing (0ms)
- `/api/db-query` - 50ms simulated DB query
- `/api/external-api` - 100ms simulated API call
- `/api/combined` - Multiple parallel operations
- `/api/file-read` - 80ms simulated file I/O

### 3. View Results

**Python Benchmark Results:**
```bash
# Auto-generated comprehensive report
cat BENCHMARK_REPORT.md

# Raw CSV data
cat benchmark-results/webflux-netty_results.csv
cat benchmark-results/webflux-tomcat_results.csv
cat benchmark-results/spring-mvc_results.csv

# Resource usage
cat benchmark-results/resource_usage.csv

# Detailed technical analysis
cat DEEP_DIVE_ANALYSIS.md
```

**WRK Benchmark Results:**
```bash
# Professional benchmarking report
cat wrk-results/WRK_REPORT.md

# Raw JSON data
cat wrk-results/raw_results.json
cat wrk-results/summary.json
```

## Endpoints

All three servers expose identical endpoints:

| Endpoint | Description | Delay |
|----------|-------------|-------|
| GET /api/simple | Instant response | 0ms |
| GET /api/db-query | Simulated database query | 50ms |
| GET /api/external-api | Simulated external API call | 100ms |
| GET /api/combined | Multiple parallel operations | 30ms + 40ms |
| GET /api/file-read | Simulated file I/O | 80ms |

## Key Differences in Implementation

### WebFlux (Netty & Tomcat)

```kotlin
@Configuration
class RouterConfig {
    @Bean
    fun routes(): RouterFunction<ServerResponse> = coRouter {
        GET("/api/db-query") {
            delay(50)  // Suspending function - non-blocking
            ServerResponse.ok().bodyValueAndAwait(...)
        }
    }
}
```

### Spring MVC

```kotlin
@RestController
@RequestMapping("/api")
class ApiController {
    @GetMapping("/db-query")
    fun dbQuery(): Map<String, Any> = runBlocking {
        delay(50)  // runBlocking - BLOCKS the thread!
        mapOf(...)
    }
}
```

**Critical:** In Spring MVC, `runBlocking` causes the servlet thread to block. The thread cannot handle other requests while waiting for the delay.

## What Makes This Benchmark Representative

1. **Real I/O patterns**: Simulates database queries, API calls, file operations
2. **Various concurrency levels**: Tests from sequential (c=1) to high load (c=100)
3. **Multiple metrics**: RPS, latency (mean, p50, p95, p99), resource usage
4. **Fair comparison**: Same JVM settings (512MB heap), same endpoint logic
5. **Blocking vs Non-blocking**: Spring MVC tests true blocking behavior

## Expected Findings

Based on architectural differences, we expect:

### At Low Concurrency (c=1-10)
- All three should perform similarly
- Thread blocking isn't a problem yet

### At Medium Concurrency (c=50)
- **Spring MVC should degrade significantly**
- Threads block on `runBlocking`, causing queue buildup
- WebFlux should maintain performance

### At High Concurrency (c=100)
- **Spring MVC should show severe issues**
- Thread pool exhaustion
- Timeouts
- WebFlux/Netty should scale best

## Technologies

- **Java**: 21
- **Spring Boot**: 3.4.0
- **Kotlin**: 2.1.0
- **Build Tool**: Gradle
- **Benchmark Tool**: Python 3 with concurrent HTTP requests

## Project Structure

```
.
├── webflux-netty/          # Spring WebFlux on Netty
├── webflux-tomcat/         # Spring WebFlux on Tomcat
├── webflux-mvc/            # Spring MVC with runBlocking (NEW!)
├── benchmark.py            # Python benchmark script
├── benchmark-results/      # CSV results and resource usage
├── BENCHMARK_REPORT.md     # Quick results summary
├── DEEP_DIVE_ANALYSIS.md   # Detailed technical analysis
└── README.md               # This file
```

## Important Notes

### About `runBlocking` in Spring MVC

The MVC implementation uses `runBlocking` to maintain consistent coroutine syntax across all three projects. However:

- ⚠️ **This is an anti-pattern in production**
- ⚠️ **It defeats the purpose of coroutines**
- ⚠️ **It's used here ONLY for benchmarking**

In a real Spring MVC application, you would either:
1. Use traditional blocking code without coroutines, or
2. Migrate to Spring WebFlux for true non-blocking behavior

### Thread Pool Configuration

All servers use similar thread pool configs:
- Spring MVC/Tomcat: max 200 threads, min 10
- WebFlux/Tomcat: max 200 threads, min 10
- WebFlux/Netty: 8 event loop workers (CPU cores)

Memory limit: 512 MB for all (`-Xmx512m -Xms512m`)

## Further Reading

- **BENCHMARK_REPORT.md** - Results summary with tables and metrics
- **DEEP_DIVE_ANALYSIS.md** - Architectural deep dive and explanation of findings
- Spring WebFlux docs: https://docs.spring.io/spring-framework/reference/web/webflux.html
- Kotlin coroutines: https://kotlinlang.org/docs/coroutines-overview.html

## License

This is a benchmark/educational project. Feel free to use and modify.
