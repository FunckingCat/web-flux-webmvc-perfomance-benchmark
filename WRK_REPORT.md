# WRK Benchmark Results

**Professional HTTP load testing with wrk**


---


## Test Configuration


- **Tool**: wrk (HTTP benchmarking tool)
- **Scenarios**: 4 load levels
- **Endpoints**: 5 different operations
- **Servers**: 3 implementations

### Load Scenarios

- **Low load - 10 connections**: 2 threads, 10 connections, 30s duration
- **Medium load - 50 connections**: 4 threads, 50 connections, 30s duration
- **High load - 100 connections**: 8 threads, 100 connections, 30s duration
- **Very high load - 200 connections**: 16 threads, 200 connections, 30s duration

## Performance Comparison


### Low load - 10 connections


#### SIMPLE - Instant response


| Server | RPS | Latency (avg) | p50 | p95 | p99 | Errors |
|--------|-----|---------------|-----|-----|-----|--------|
| WebFlux on Netty | 77032 | 118.51us |  | N/A |  | 0 |
| WebFlux on Tomcat | 15977 | 157.87us |  | N/A |  | 20 |
| Spring MVC (blocking) | 15337 | 177.40us |  | N/A |  | 10 |


#### DB-QUERY - 50ms I/O delay


| Server | RPS | Latency (avg) | p50 | p95 | p99 | Errors |
|--------|-----|---------------|-----|-----|-----|--------|
| WebFlux on Netty | 182 | 54.80ms |  | N/A |  | 0 |
| WebFlux on Tomcat | 171 | 58.26ms |  | N/A |  | 0 |
| Spring MVC (blocking) | 174 | 57.20ms |  | N/A |  | 0 |


#### EXTERNAL-API - 100ms I/O delay


| Server | RPS | Latency (avg) | p50 | p95 | p99 | Errors |
|--------|-----|---------------|-----|-----|-----|--------|
| WebFlux on Netty | 95 | 105.08ms |  | N/A |  | 0 |
| WebFlux on Tomcat | 92 | 108.47ms |  | N/A |  | 0 |
| Spring MVC (blocking) | 93 | 107.51ms |  | N/A |  | 0 |


#### COMBINED - Multiple operations


| Server | RPS | Latency (avg) | p50 | p95 | p99 | Errors |
|--------|-----|---------------|-----|-----|-----|--------|
| WebFlux on Netty | 230 | 43.27ms |  | N/A |  | 0 |
| WebFlux on Tomcat | 219 | 45.50ms |  | N/A |  | 0 |
| Spring MVC (blocking) | 119 | 83.60ms |  | N/A |  | 0 |


#### FILE-READ - 80ms I/O delay


| Server | RPS | Latency (avg) | p50 | p95 | p99 | Errors |
|--------|-----|---------------|-----|-----|-----|--------|
| WebFlux on Netty | 118 | 84.78ms |  | N/A |  | 0 |
| WebFlux on Tomcat | 113 | 88.02ms |  | N/A |  | 0 |
| Spring MVC (blocking) | 119 | 84.07ms |  | N/A |  | 0 |


### Medium load - 50 connections


#### SIMPLE - Instant response


| Server | RPS | Latency (avg) | p50 | p95 | p99 | Errors |
|--------|-----|---------------|-----|-----|-----|--------|
| WebFlux on Netty | 78999 | 593.45us |  | N/A |  | 0 |
| WebFlux on Tomcat | 16304 | 660.51us |  | N/A |  | 48 |
| Spring MVC (blocking) | 15708 | 798.17us |  | N/A |  | 48 |


#### DB-QUERY - 50ms I/O delay


| Server | RPS | Latency (avg) | p50 | p95 | p99 | Errors |
|--------|-----|---------------|-----|-----|-----|--------|
| WebFlux on Netty | 866 | 55.23ms |  | N/A |  | 0 |
| WebFlux on Tomcat | 808 | 59.07ms |  | N/A |  | 0 |
| Spring MVC (blocking) | 826 | 57.97ms |  | N/A |  | 0 |


#### EXTERNAL-API - 100ms I/O delay


| Server | RPS | Latency (avg) | p50 | p95 | p99 | Errors |
|--------|-----|---------------|-----|-----|-----|--------|
| WebFlux on Netty | 449 | 106.42ms |  | N/A |  | 0 |
| WebFlux on Tomcat | 436 | 109.59ms |  | N/A |  | 0 |
| Spring MVC (blocking) | 442 | 108.25ms |  | N/A |  | 0 |


#### COMBINED - Multiple operations


| Server | RPS | Latency (avg) | p50 | p95 | p99 | Errors |
|--------|-----|---------------|-----|-----|-----|--------|
| WebFlux on Netty | 1102 | 43.47ms |  | N/A |  | 0 |
| WebFlux on Tomcat | 1026 | 46.67ms |  | N/A |  | 0 |
| Spring MVC (blocking) | 578 | 82.84ms |  | N/A |  | 0 |


#### FILE-READ - 80ms I/O delay


| Server | RPS | Latency (avg) | p50 | p95 | p99 | Errors |
|--------|-----|---------------|-----|-----|-----|--------|
| WebFlux on Netty | 558 | 85.66ms |  | N/A |  | 0 |
| WebFlux on Tomcat | 534 | 89.61ms |  | N/A |  | 0 |
| Spring MVC (blocking) | 568 | 84.29ms |  | N/A |  | 0 |


### High load - 100 connections


#### SIMPLE - Instant response


| Server | RPS | Latency (avg) | p50 | p95 | p99 | Errors |
|--------|-----|---------------|-----|-----|-----|--------|
| WebFlux on Netty | 76595 | 1.24ms |  | N/A |  | 0 |
| WebFlux on Tomcat | 14355 | 1.15ms |  | N/A |  | 162 |
| Spring MVC (blocking) | 12489 | 1.57ms |  | N/A |  | 155 |


#### DB-QUERY - 50ms I/O delay


| Server | RPS | Latency (avg) | p50 | p95 | p99 | Errors |
|--------|-----|---------------|-----|-----|-----|--------|
| WebFlux on Netty | 1727 | 55.45ms |  | N/A |  | 0 |
| WebFlux on Tomcat | 1609 | 59.44ms |  | N/A |  | 0 |
| Spring MVC (blocking) | 1622 | 59.05ms |  | N/A |  | 0 |


#### EXTERNAL-API - 100ms I/O delay


| Server | RPS | Latency (avg) | p50 | p95 | p99 | Errors |
|--------|-----|---------------|-----|-----|-----|--------|
| WebFlux on Netty | 905 | 105.77ms |  | N/A |  | 0 |
| WebFlux on Tomcat | 872 | 109.65ms |  | N/A |  | 0 |
| Spring MVC (blocking) | 881 | 108.62ms |  | N/A |  | 0 |


#### COMBINED - Multiple operations


| Server | RPS | Latency (avg) | p50 | p95 | p99 | Errors |
|--------|-----|---------------|-----|-----|-----|--------|
| WebFlux on Netty | 2222 | 43.14ms |  | N/A |  | 0 |
| WebFlux on Tomcat | 2035 | 47.04ms |  | N/A |  | 0 |
| Spring MVC (blocking) | 1217 | 78.70ms |  | N/A |  | 0 |


#### FILE-READ - 80ms I/O delay


| Server | RPS | Latency (avg) | p50 | p95 | p99 | Errors |
|--------|-----|---------------|-----|-----|-----|--------|
| WebFlux on Netty | 1120 | 85.39ms |  | N/A |  | 0 |
| WebFlux on Tomcat | 1066 | 89.74ms |  | N/A |  | 0 |
| Spring MVC (blocking) | 1131 | 84.66ms |  | N/A |  | 0 |


### Very high load - 200 connections


#### SIMPLE - Instant response


| Server | RPS | Latency (avg) | p50 | p95 | p99 | Errors |
|--------|-----|---------------|-----|-----|-----|--------|
| WebFlux on Netty | 75742 | 2.52ms |  | N/A |  | 0 |
| WebFlux on Tomcat | 6890 | 0.93ms |  | N/A |  | 442 |
| Spring MVC (blocking) | 13843 | 2.68ms |  | N/A |  | 424 |


#### DB-QUERY - 50ms I/O delay


| Server | RPS | Latency (avg) | p50 | p95 | p99 | Errors |
|--------|-----|---------------|-----|-----|-----|--------|
| WebFlux on Netty | 3411 | 56.02ms |  | N/A |  | 0 |
| WebFlux on Tomcat | 3220 | 59.39ms |  | N/A |  | 0 |
| Spring MVC (blocking) | 3166 | 60.51ms |  | N/A |  | 0 |


#### EXTERNAL-API - 100ms I/O delay


| Server | RPS | Latency (avg) | p50 | p95 | p99 | Errors |
|--------|-----|---------------|-----|-----|-----|--------|
| WebFlux on Netty | 1804 | 106.09ms |  | N/A |  | 0 |
| WebFlux on Tomcat | 1729 | 110.63ms |  | N/A |  | 0 |
| Spring MVC (blocking) | 1744 | 109.69ms |  | N/A |  | 0 |


#### COMBINED - Multiple operations


| Server | RPS | Latency (avg) | p50 | p95 | p99 | Errors |
|--------|-----|---------------|-----|-----|-----|--------|
| WebFlux on Netty | 4425 | 43.30ms |  | N/A |  | 0 |
| WebFlux on Tomcat | 4168 | 45.85ms |  | N/A |  | 0 |
| Spring MVC (blocking) | 2402 | 79.70ms |  | N/A |  | 0 |


#### FILE-READ - 80ms I/O delay


| Server | RPS | Latency (avg) | p50 | p95 | p99 | Errors |
|--------|-----|---------------|-----|-----|-----|--------|
| WebFlux on Netty | 2148 | 89.01ms |  | N/A |  | 0 |
| WebFlux on Tomcat | 2099 | 90.94ms |  | N/A |  | 0 |
| Spring MVC (blocking) | 2233 | 85.77ms |  | N/A |  | 0 |


## Summary Statistics


### WebFlux on Netty

- Average RPS: 16486
- Total Requests: 9,918,711
- Total Errors: 0
- Error Rate: 0.00%

### WebFlux on Tomcat

- Average RPS: 3686
- Total Requests: 2,218,469
- Total Errors: 672
- Error Rate: 0.03%

### Spring MVC (blocking)

- Average RPS: 3735
- Total Requests: 2,247,259
- Total Errors: 637
- Error Rate: 0.03%

---


*Generated by wrk_benchmark.py*
