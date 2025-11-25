# WebFlux Performance Benchmark: Comprehensive Report

**Auto-generated from benchmark results**

---

## Executive Summary

This benchmark compares: **WebFlux/Netty, WebFlux/Tomcat, Spring MVC**

## Resource Usage

| Server | Memory (MB) | Threads | CPU % |
|--------|-------------|---------|-------|
| Webflux/Netty | 126.52 | 47 | 0.0 |
| Webflux/Tomcat | 408.86 | 90 | 0.1 |
| Spring/Mvc | 460.36 | 134 | 0.3 |

## Performance Results by Endpoint

### COMBINED Endpoint

| Concurrency | Netty RPS | Tomcat RPS | MVC RPS | Netty Avg | Tomcat Avg | MVC Avg | Winner |
|-------------|-----------|------------|---------|-----------|------------|---------|--------|
| c=1 | 21 | 21 | 12 | 46.77ms | 46.75ms | 80.19ms | Tie |
| c=10 | 201 | 199 | 122 | 49.65ms | 50.00ms | 81.56ms | Tie |
| c=50 | 189 | 197 | 560 | 262.88ms | 251.43ms | 87.19ms | **MVC (2.8x)** |
| c=100 | 1112 | 619 | 1107 | 85.13ms | 74.18ms | 85.07ms | Netty (1.8x) |

### DB-QUERY Endpoint

| Concurrency | Netty RPS | Tomcat RPS | MVC RPS | Netty Avg | Tomcat Avg | MVC Avg | Winner |
|-------------|-----------|------------|---------|-----------|------------|---------|--------|
| c=1 | 18 | 17 | 17 | 56.78ms | 59.88ms | 58.03ms | Tie |
| c=10 | 164 | 156 | 160 | 60.70ms | 63.85ms | 61.85ms | Tie |
| c=50 | 820 | 686 | 295 | 58.92ms | 71.51ms | 167.17ms | **Netty (1.2x)** |
| c=100 | 1672 | 1432 | 1443 | 55.78ms | 65.94ms | 65.71ms | **Netty (1.2x)** |

### EXTERNAL-API Endpoint

| Concurrency | Netty RPS | Tomcat RPS | MVC RPS | Netty Avg | Tomcat Avg | MVC Avg | Winner |
|-------------|-----------|------------|---------|-----------|------------|---------|--------|
| c=1 | 9 | 9 | 9 | 106.89ms | 108.87ms | 109.56ms | Tie |
| c=10 | 91 | 90 | 91 | 110.34ms | 110.74ms | 109.35ms | Tie |
| c=50 | 425 | 429 | 428 | 116.40ms | 114.21ms | 113.57ms | Tie |
| c=100 | 882 | 831 | 869 | 109.62ms | 115.71ms | 111.18ms | Tie |

### FILE-READ Endpoint

| Concurrency | Netty RPS | Tomcat RPS | MVC RPS | Netty Avg | Tomcat Avg | MVC Avg | Winner |
|-------------|-----------|------------|---------|-----------|------------|---------|--------|
| c=1 | 11 | 12 | 12 | 88.42ms | 86.92ms | 86.92ms | Tie |
| c=10 | 107 | 110 | 110 | 93.40ms | 91.14ms | 90.43ms | Tie |
| c=50 | 502 | 484 | 507 | 98.27ms | 100.97ms | 95.63ms | Tie |
| c=100 | 1015 | 1029 | 1032 | 94.94ms | 93.23ms | 93.47ms | Tie |

### SIMPLE Endpoint

| Concurrency | Netty RPS | Tomcat RPS | MVC RPS | Netty Avg | Tomcat Avg | MVC Avg | Winner |
|-------------|-----------|------------|---------|-----------|------------|---------|--------|
| c=1 | 1273 | 2016 | 1005 | 0.78ms | 0.49ms | 0.98ms | Tomcat (1.6x) |
| c=10 | 4114 | 47 | 48 | 2.40ms | 77.03ms | 55.13ms | **Netty (85.3x)** |
| c=50 | 4230 | 208 | 323 | 11.16ms | 219.25ms | 153.92ms | **Netty (13.1x)** |
| c=100 | 4471 | 139 | 86 | 19.87ms | 716.77ms | 429.44ms | **Netty (32.2x)** |

## Tail Latency Analysis

High percentile latencies reveal performance under stress.

### SIMPLE at c=50

| Server | p50 | p95 | p99 | Max |
|--------|-----|-----|-----|-----|
| Netty | 9.81ms | 24.57ms | 35.57ms | 39.95ms |
| Tomcat | 15.93ms | 1135.19ms | 1156.04ms | 1162.99ms |
| Spring MVC | 13.42ms | 1114.87ms | 1139.04ms | 1149.71ms |

### SIMPLE at c=100

| Server | p50 | p95 | p99 | Max |
|--------|-----|-----|-----|-----|
| Netty | 18.03ms | 37.68ms | 47.97ms | 66.66ms |
| Tomcat | 19.02ms | 5881.68ms | 5894.22ms | 5914.04ms |
| Spring MVC | 15.30ms | 2042.54ms | 5877.10ms | 5884.64ms |

### DB-QUERY at c=50

| Server | p50 | p95 | p99 | Max |
|--------|-----|-----|-----|-----|
| Netty | 58.63ms | 66.37ms | 70.88ms | 76.86ms |
| Tomcat | 71.01ms | 84.98ms | 92.28ms | 102.73ms |
| Spring MVC | 59.44ms | 1133.16ms | 1155.26ms | 1159.05ms |

### DB-QUERY at c=100

| Server | p50 | p95 | p99 | Max |
|--------|-----|-----|-----|-----|
| Netty | 54.62ms | 65.65ms | 72.71ms | 78.99ms |
| Tomcat | 65.31ms | 80.55ms | 84.65ms | 87.51ms |
| Spring MVC | 63.04ms | 96.47ms | 102.99ms | 114.78ms |

## Stability Analysis

Coefficient of Variation (CV) = StdDev / Mean
Lower CV = more stable/predictable performance

| Endpoint | Concurrency | Netty CV | Tomcat CV | MVC CV | Most Stable |
|----------|-------------|----------|-----------|--------|-------------|
| simple | c=10 | 1.304 | 4.659 | 0.220 | **MVC** |
| simple | c=50 | 1.323 | 5.105 | 7.156 | **Netty** |
| simple | c=100 | 0.989 | 8.179 | 4.721 | **Netty** |
| db-query | c=10 | 0.094 | 0.093 | 0.129 | **Tomcat** |
| db-query | c=50 | 0.131 | 0.195 | 6.423 | **Netty** |
| db-query | c=100 | 0.198 | 0.231 | 0.509 | **Netty** |
| external-api | c=10 | 0.052 | 0.037 | 0.047 | **Tomcat** |
| external-api | c=50 | 0.183 | 0.144 | 0.091 | **MVC** |
| external-api | c=100 | 0.093 | 0.127 | 0.091 | **MVC** |

## Overall Performance Summary

### Average Throughput Across All Tests

| Server | Average RPS | Relative Performance |
|--------|-------------|---------------------|
| Netty | 1066.44 | 1.0x (baseline) |
| Tomcat | 436.55 | 0.41x |
| Spring MVC | 411.87 | 0.39x |

## Recommendations

Based on the benchmark results:

- **Netty is significantly faster** (2.4x) - recommended for high-performance applications
- **Spring MVC is much slower** (2.6x) - use WebFlux for I/O-bound workloads

---

*Report auto-generated by analyze_results.py*