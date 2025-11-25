#!/usr/bin/env python3

"""
Advanced benchmarking using wrk (professional HTTP load testing tool)

wrk advantages over simple HTTP clients:
- Accurate latency measurements with HDR histograms
- Constant request rate mode
- Better handling of high concurrency
- More realistic load patterns
- Detailed percentile reporting
"""

import subprocess
import re
import json
import os
from pathlib import Path

RESULTS_DIR = "wrk-results"
WRK_PATH = "/opt/homebrew/bin/wrk"  # Adjust if different

# Test configuration
SERVERS = [
    {"name": "webflux-netty", "port": 8080, "description": "WebFlux on Netty"},
    {"name": "webflux-tomcat", "port": 8081, "description": "WebFlux on Tomcat"},
    {"name": "spring-mvc", "port": 8082, "description": "Spring MVC (blocking)"},
]

ENDPOINTS = [
    {"path": "/api/simple", "name": "simple", "description": "Instant response"},
    {"path": "/api/db-query", "name": "db-query", "description": "50ms I/O delay"},
    {"path": "/api/external-api", "name": "external-api", "description": "100ms I/O delay"},
    {"path": "/api/combined", "name": "combined", "description": "Multiple operations"},
    {"path": "/api/file-read", "name": "file-read", "description": "80ms I/O delay"},
]

# Benchmark scenarios
SCENARIOS = [
    # (threads, connections, duration, description)
    (2, 10, "30s", "Low load - 10 connections"),
    (4, 50, "30s", "Medium load - 50 connections"),
    (8, 100, "30s", "High load - 100 connections"),
    (16, 200, "30s", "Very high load - 200 connections"),
]

def check_wrk_available():
    """Check if wrk is installed"""
    # Try the configured path
    try:
        result = subprocess.run([WRK_PATH, "--version"], capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            print(f"✓ wrk found at {WRK_PATH}")
            return True
    except (FileNotFoundError, subprocess.TimeoutExpired):
        pass

    # Try finding wrk in PATH
    try:
        result = subprocess.run(["which", "wrk"], capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            wrk_path = result.stdout.strip()
            print(f"✓ wrk found at {wrk_path}")
            # Update the global WRK_PATH
            globals()['WRK_PATH'] = wrk_path
            return True
    except (FileNotFoundError, subprocess.TimeoutExpired):
        pass

    print("✗ wrk not found. Please install it:")
    print("  brew install wrk")
    return False

def check_server(port):
    """Check if server is responding"""
    import urllib.request
    try:
        urllib.request.urlopen(f"http://localhost:{port}/api/simple", timeout=5)
        return True
    except:
        return False

def parse_wrk_output(output):
    """Parse wrk output and extract metrics"""
    data = {
        'requests_total': 0,
        'duration_sec': 0,
        'requests_per_sec': 0,
        'transfer_per_sec': '',
        'latency_avg': '',
        'latency_stdev': '',
        'latency_max': '',
        'latency_stdev_pct': '',
        'latency_p50': '',
        'latency_p75': '',
        'latency_p90': '',
        'latency_p99': '',
        'errors_connect': 0,
        'errors_read': 0,
        'errors_write': 0,
        'errors_timeout': 0,
    }

    # Extract basic stats
    if match := re.search(r'(\d+) requests in ([\d.]+)([smh])', output):
        data['requests_total'] = int(match.group(1))
        duration_val = float(match.group(2))
        duration_unit = match.group(3)
        if duration_unit == 's':
            data['duration_sec'] = duration_val
        elif duration_unit == 'm':
            data['duration_sec'] = duration_val * 60

    if match := re.search(r'Requests/sec:\s+([\d.]+)', output):
        data['requests_per_sec'] = float(match.group(1))

    if match := re.search(r'Transfer/sec:\s+([\d.]+\w+)', output):
        data['transfer_per_sec'] = match.group(1)

    # Extract latency stats
    if match := re.search(r'Latency\s+([\d.]+)(\w+)\s+([\d.]+)(\w+)\s+([\d.]+)(\w+)\s+([\d.]+)%', output):
        data['latency_avg'] = match.group(1) + match.group(2)
        data['latency_stdev'] = match.group(3) + match.group(4)
        data['latency_max'] = match.group(5) + match.group(6)
        data['latency_stdev_pct'] = match.group(7)

    # Extract percentiles
    percentile_section = re.search(r'Latency Distribution.*?\n(.*?)(?:\n\n|\nThread)', output, re.DOTALL)
    if percentile_section:
        percentiles = percentile_section.group(1)
        if match := re.search(r'50%\s+([\d.]+\w+)', percentiles):
            data['latency_p50'] = match.group(1)
        if match := re.search(r'75%\s+([\d.]+\w+)', percentiles):
            data['latency_p75'] = match.group(1)
        if match := re.search(r'90%\s+([\d.]+\w+)', percentiles):
            data['latency_p90'] = match.group(1)
        if match := re.search(r'99%\s+([\d.]+\w+)', percentiles):
            data['latency_p99'] = match.group(1)

    # Extract errors
    if match := re.search(r'Socket errors: connect (\d+), read (\d+), write (\d+), timeout (\d+)', output):
        data['errors_connect'] = int(match.group(1))
        data['errors_read'] = int(match.group(2))
        data['errors_write'] = int(match.group(3))
        data['errors_timeout'] = int(match.group(4))

    # Extract non-2xx/3xx responses
    if match := re.search(r'Non-2xx or 3xx responses: (\d+)', output):
        data['non_2xx_3xx'] = int(match.group(1))

    return data

def run_wrk_benchmark(url, threads, connections, duration):
    """Run wrk benchmark and return parsed results"""
    cmd = [
        WRK_PATH,
        "-t", str(threads),
        "-c", str(connections),
        "-d", duration,
        "--latency",
        url
    ]

    print(f"  Running: wrk -t{threads} -c{connections} -d{duration} {url}")

    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        if result.returncode == 0:
            return parse_wrk_output(result.stdout)
        else:
            print(f"  ✗ Error: {result.stderr}")
            return None
    except subprocess.TimeoutExpired:
        print(f"  ✗ Timeout after 120s")
        return None
    except Exception as e:
        print(f"  ✗ Exception: {e}")
        return None

def format_comparison_table(results):
    """Create comparison table from results"""
    lines = []
    lines.append("\n## Performance Comparison\n")

    # Group by scenario
    for scenario in SCENARIOS:
        threads, connections, duration, desc = scenario
        lines.append(f"\n### {desc}\n")

        # Group by endpoint
        for endpoint in ENDPOINTS:
            endpoint_name = endpoint['name']
            lines.append(f"\n#### {endpoint_name.upper()} - {endpoint['description']}\n")
            lines.append("\n| Server | RPS | Latency (avg) | p50 | p95 | p99 | Errors |")
            lines.append("|--------|-----|---------------|-----|-----|-----|--------|")

            for server in SERVERS:
                key = f"{server['name']}_{endpoint_name}_t{threads}_c{connections}"
                if key in results:
                    r = results[key]
                    errors = r['errors_connect'] + r['errors_read'] + r['errors_write'] + r['errors_timeout']
                    lines.append(
                        f"| {server['description']} | {r['requests_per_sec']:.0f} | "
                        f"{r['latency_avg']} | {r['latency_p50']} | "
                        f"{r.get('latency_p95', 'N/A')} | {r['latency_p99']} | {errors} |"
                    )
            lines.append("")

    return '\n'.join(lines)

def save_results(results, summary_stats):
    """Save results to files"""
    os.makedirs(RESULTS_DIR, exist_ok=True)

    # Save raw JSON
    with open(f"{RESULTS_DIR}/raw_results.json", 'w') as f:
        json.dump(results, f, indent=2)

    # Save summary stats
    with open(f"{RESULTS_DIR}/summary.json", 'w') as f:
        json.dump(summary_stats, f, indent=2)

    # Generate markdown report
    report = []
    report.append("# WRK Benchmark Results\n")
    report.append("**Professional HTTP load testing with wrk**\n")
    report.append("\n---\n")

    report.append("\n## Test Configuration\n")
    report.append(f"\n- **Tool**: wrk (HTTP benchmarking tool)")
    report.append(f"- **Scenarios**: {len(SCENARIOS)} load levels")
    report.append(f"- **Endpoints**: {len(ENDPOINTS)} different operations")
    report.append(f"- **Servers**: {len(SERVERS)} implementations")
    report.append("\n### Load Scenarios\n")
    for threads, connections, duration, desc in SCENARIOS:
        report.append(f"- **{desc}**: {threads} threads, {connections} connections, {duration} duration")

    # Add comparison tables
    report.append(format_comparison_table(results))

    # Summary statistics
    report.append("\n## Summary Statistics\n")
    for server in SERVERS:
        server_name = server['name']
        if server_name in summary_stats:
            stats = summary_stats[server_name]
            report.append(f"\n### {server['description']}\n")
            report.append(f"- Average RPS: {stats['avg_rps']:.0f}")
            report.append(f"- Total Requests: {stats['total_requests']:,}")
            report.append(f"- Total Errors: {stats['total_errors']}")
            report.append(f"- Error Rate: {stats['error_rate']:.2f}%")

    report.append("\n---\n")
    report.append("\n*Generated by wrk_benchmark.py*\n")

    with open(f"{RESULTS_DIR}/WRK_REPORT.md", 'w') as f:
        f.write('\n'.join(report))

    print(f"\n✓ Results saved to {RESULTS_DIR}/")
    print(f"  - raw_results.json (detailed data)")
    print(f"  - summary.json (aggregated stats)")
    print(f"  - WRK_REPORT.md (formatted report)")

def main():
    print("="*60)
    print("WRK Benchmark - Professional HTTP Load Testing")
    print("="*60)

    # Check prerequisites
    if not check_wrk_available():
        return 1

    print("\nChecking servers...")
    for server in SERVERS:
        if check_server(server['port']):
            print(f"  ✓ {server['description']} (port {server['port']})")
        else:
            print(f"  ✗ {server['description']} (port {server['port']}) NOT RESPONDING")
            return 1

    # Run benchmarks
    results = {}
    total_tests = len(SERVERS) * len(ENDPOINTS) * len(SCENARIOS)
    current_test = 0

    print(f"\nRunning {total_tests} benchmark tests...")
    print("This will take approximately 15-20 minutes.\n")

    for server in SERVERS:
        print(f"\n{'='*60}")
        print(f"Benchmarking: {server['description']}")
        print(f"{'='*60}\n")

        for endpoint in ENDPOINTS:
            print(f"\nEndpoint: {endpoint['name']} - {endpoint['description']}")
            url = f"http://localhost:{server['port']}{endpoint['path']}"

            for threads, connections, duration, desc in SCENARIOS:
                current_test += 1
                print(f"[{current_test}/{total_tests}] {desc}...", end=" ")

                result = run_wrk_benchmark(url, threads, connections, duration)
                if result:
                    key = f"{server['name']}_{endpoint['name']}_t{threads}_c{connections}"
                    results[key] = result
                    print(f"✓ {result['requests_per_sec']:.0f} req/s")
                else:
                    print("✗ Failed")

                # Brief pause between tests
                import time
                time.sleep(2)

    # Calculate summary statistics
    print("\nCalculating summary statistics...")
    summary_stats = {}

    for server in SERVERS:
        server_name = server['name']
        server_results = [v for k, v in results.items() if k.startswith(server_name)]

        if server_results:
            summary_stats[server_name] = {
                'avg_rps': sum(r['requests_per_sec'] for r in server_results) / len(server_results),
                'total_requests': sum(r['requests_total'] for r in server_results),
                'total_errors': sum(
                    r['errors_connect'] + r['errors_read'] + r['errors_write'] + r['errors_timeout']
                    for r in server_results
                ),
            }
            total_req = summary_stats[server_name]['total_requests']
            total_err = summary_stats[server_name]['total_errors']
            summary_stats[server_name]['error_rate'] = (total_err / total_req * 100) if total_req > 0 else 0

    # Save results
    save_results(results, summary_stats)

    # Print summary
    print("\n" + "="*60)
    print("Benchmark Complete!")
    print("="*60)
    for server in SERVERS:
        if server['name'] in summary_stats:
            stats = summary_stats[server['name']]
            print(f"\n{server['description']}:")
            print(f"  Average RPS: {stats['avg_rps']:.0f}")
            print(f"  Total Errors: {stats['total_errors']} ({stats['error_rate']:.2f}%)")

    print(f"\nDetailed report: {RESULTS_DIR}/WRK_REPORT.md")

    return 0

if __name__ == "__main__":
    exit(main())
