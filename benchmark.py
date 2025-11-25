#!/usr/bin/env python3

import time
import statistics
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
import urllib.request
import urllib.error

RESULTS_DIR = "benchmark-results"

# Configuration
WARMUP_REQUESTS = 100
TEST_REQUESTS = 1000
CONCURRENCY_LEVELS = [1, 10, 50, 100]

ENDPOINTS = [
    "simple",
    "db-query",
    "external-api",
    "combined",
    "file-read"
]

def make_request(url, timeout=30):
    """Make a single HTTP request and return response time in ms"""
    start = time.time()
    try:
        with urllib.request.urlopen(url, timeout=timeout) as response:
            response.read()
        end = time.time()
        return (end - start) * 1000  # Convert to ms
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return None

def run_concurrent_requests(url, num_requests, concurrency):
    """Run concurrent requests and collect timing data"""
    times = []

    with ThreadPoolExecutor(max_workers=concurrency) as executor:
        futures = [executor.submit(make_request, url) for _ in range(num_requests)]

        for future in as_completed(futures):
            result = future.result()
            if result is not None:
                times.append(result)

    return times

def calculate_metrics(times):
    """Calculate performance metrics from timing data"""
    if not times:
        return {
            'count': 0,
            'mean': 0,
            'median': 0,
            'p95': 0,
            'p99': 0,
            'min': 0,
            'max': 0
        }

    times_sorted = sorted(times)
    return {
        'count': len(times),
        'mean': statistics.mean(times),
        'median': statistics.median(times),
        'p95': times_sorted[int(len(times_sorted) * 0.95)] if len(times_sorted) > 0 else 0,
        'p99': times_sorted[int(len(times_sorted) * 0.99)] if len(times_sorted) > 0 else 0,
        'min': min(times),
        'max': max(times)
    }

def benchmark_endpoint(port, endpoint, concurrency, num_requests):
    """Benchmark a single endpoint with given concurrency"""
    url = f"http://localhost:{port}/api/{endpoint}"

    print(f"  Testing /{endpoint} [c={concurrency}, n={num_requests}]", end="", flush=True)

    start_time = time.time()
    times = run_concurrent_requests(url, num_requests, concurrency)
    total_time = time.time() - start_time

    metrics = calculate_metrics(times)

    successful_requests = len(times)
    rps = successful_requests / total_time if total_time > 0 else 0

    print(f" - {rps:.2f} req/s, avg: {metrics['mean']:.2f}ms")

    return {
        'endpoint': endpoint,
        'concurrency': concurrency,
        'requests': num_requests,
        'successful': successful_requests,
        'total_time': total_time,
        'rps': rps,
        'mean_ms': metrics['mean'],
        'median_ms': metrics['median'],
        'p95_ms': metrics['p95'],
        'p99_ms': metrics['p99'],
        'min_ms': metrics['min'],
        'max_ms': metrics['max']
    }

def benchmark_server(server_name, port):
    """Run all benchmarks for a server"""
    print(f"\n{'='*50}")
    print(f"Benchmarking {server_name} (port {port})")
    print(f"{'='*50}")

    # Check if server is ready
    try:
        make_request(f"http://localhost:{port}/api/simple", timeout=5)
        print("Server ready!")
    except:
        print(f"ERROR: Server not responding on port {port}")
        return []

    # Warmup
    print(f"Warming up ({WARMUP_REQUESTS} requests)...")
    run_concurrent_requests(f"http://localhost:{port}/api/simple", WARMUP_REQUESTS, 10)
    time.sleep(2)

    # Run benchmarks
    results = []
    for endpoint in ENDPOINTS:
        print(f"\nEndpoint: {endpoint}")
        for concurrency in CONCURRENCY_LEVELS:
            result = benchmark_endpoint(port, endpoint, concurrency, TEST_REQUESTS)
            results.append(result)
            time.sleep(1)

    print(f"\n{server_name} benchmarking complete!")
    return results

def save_results(server_name, results):
    """Save benchmark results to CSV"""
    filename = f"{RESULTS_DIR}/{server_name}_results.csv"

    with open(filename, 'w') as f:
        # Header
        f.write("endpoint,concurrency,requests,successful,total_time_sec,rps,mean_ms,median_ms,p95_ms,p99_ms,min_ms,max_ms\n")

        # Data
        for r in results:
            f.write(f"{r['endpoint']},{r['concurrency']},{r['requests']},{r['successful']},"
                   f"{r['total_time']:.2f},{r['rps']:.2f},{r['mean_ms']:.2f},{r['median_ms']:.2f},"
                   f"{r['p95_ms']:.2f},{r['p99_ms']:.2f},{r['min_ms']:.2f},{r['max_ms']:.2f}\n")

def get_resource_usage(port):
    """Get resource usage for process on given port"""
    try:
        # Get PID
        result = subprocess.run(['lsof', '-ti', f':{port}'], capture_output=True, text=True)
        pid = result.stdout.strip()

        if not pid:
            return None

        # Get memory (RSS in KB)
        result = subprocess.run(['ps', '-o', 'rss=', '-p', pid], capture_output=True, text=True)
        mem_kb = int(result.stdout.strip())
        mem_mb = mem_kb / 1024

        # Get thread count
        result = subprocess.run(['ps', '-M', '-p', pid], capture_output=True, text=True)
        threads = len(result.stdout.strip().split('\n')) - 1

        # Get CPU
        result = subprocess.run(['ps', '-o', '%cpu=', '-p', pid], capture_output=True, text=True)
        cpu = result.stdout.strip()

        return {
            'pid': pid,
            'memory_mb': mem_mb,
            'threads': threads,
            'cpu_percent': cpu
        }
    except:
        return None

def main():
    print("="*50)
    print("WebFlux vs Spring MVC Benchmark")
    print("="*50)
    print(f"Warmup: {WARMUP_REQUESTS} requests")
    print(f"Test: {TEST_REQUESTS} requests per endpoint/concurrency")
    print(f"Concurrency levels: {CONCURRENCY_LEVELS}")
    print(f"Endpoints: {ENDPOINTS}")

    # Check servers
    print("\nChecking servers...")
    try:
        make_request("http://localhost:8080/api/simple", timeout=5)
        print("✓ WebFlux/Netty server (8080) is running")
    except:
        print("✗ WebFlux/Netty server (8080) not responding")
        sys.exit(1)

    try:
        make_request("http://localhost:8081/api/simple", timeout=5)
        print("✓ WebFlux/Tomcat server (8081) is running")
    except:
        print("✗ WebFlux/Tomcat server (8081) not responding")
        sys.exit(1)

    try:
        make_request("http://localhost:8082/api/simple", timeout=5)
        print("✓ Spring MVC/Tomcat server (8082) is running")
    except:
        print("✗ Spring MVC/Tomcat server (8082) not responding")
        sys.exit(1)

    # Benchmark Netty
    netty_results = benchmark_server("webflux-netty", 8080)
    save_results("webflux-netty", netty_results)
    netty_resources = get_resource_usage(8080)

    # Small break
    time.sleep(3)

    # Benchmark WebFlux/Tomcat
    tomcat_results = benchmark_server("webflux-tomcat", 8081)
    save_results("webflux-tomcat", tomcat_results)
    tomcat_resources = get_resource_usage(8081)

    # Small break
    time.sleep(3)

    # Benchmark Spring MVC
    mvc_results = benchmark_server("spring-mvc", 8082)
    save_results("spring-mvc", mvc_results)
    mvc_resources = get_resource_usage(8082)

    # Save resource usage
    with open(f"{RESULTS_DIR}/resource_usage.csv", 'w') as f:
        f.write("server,port,pid,memory_mb,threads,cpu_percent\n")

        if netty_resources:
            f.write(f"webflux-netty,8080,{netty_resources['pid']},{netty_resources['memory_mb']:.2f},"
                   f"{netty_resources['threads']},{netty_resources['cpu_percent']}\n")

        if tomcat_resources:
            f.write(f"webflux-tomcat,8081,{tomcat_resources['pid']},{tomcat_resources['memory_mb']:.2f},"
                   f"{tomcat_resources['threads']},{tomcat_resources['cpu_percent']}\n")

        if mvc_resources:
            f.write(f"spring-mvc,8082,{mvc_resources['pid']},{mvc_resources['memory_mb']:.2f},"
                   f"{mvc_resources['threads']},{mvc_resources['cpu_percent']}\n")

    print(f"\n{'='*50}")
    print("Benchmarking Complete!")
    print(f"Results saved in: {RESULTS_DIR}/")
    print(f"{'='*50}")

if __name__ == "__main__":
    main()
