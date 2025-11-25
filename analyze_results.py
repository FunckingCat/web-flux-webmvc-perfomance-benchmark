#!/usr/bin/env python3

import csv
import os
from pathlib import Path

RESULTS_DIR = "benchmark-results"

def load_csv_results(filename):
    """Load benchmark results from CSV file"""
    results = []
    filepath = f"{RESULTS_DIR}/{filename}"

    if not os.path.exists(filepath):
        print(f"Warning: {filepath} not found")
        return []

    with open(filepath, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            results.append({
                'endpoint': row['endpoint'],
                'concurrency': int(row['concurrency']),
                'requests': int(row['requests']),
                'successful': int(row['successful']),
                'total_time_sec': float(row['total_time_sec']),
                'rps': float(row['rps']),
                'mean_ms': float(row['mean_ms']),
                'median_ms': float(row['median_ms']),
                'p95_ms': float(row['p95_ms']),
                'p99_ms': float(row['p99_ms']),
                'min_ms': float(row['min_ms']),
                'max_ms': float(row['max_ms'])
            })

    return results

def load_resource_usage():
    """Load resource usage data"""
    resources = {}
    filepath = f"{RESULTS_DIR}/resource_usage.csv"

    if not os.path.exists(filepath):
        print(f"Warning: {filepath} not found")
        return {}

    with open(filepath, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            resources[row['server']] = {
                'port': row['port'],
                'pid': row['pid'],
                'memory_mb': float(row['memory_mb']),
                'threads': int(row['threads']),
                'cpu_percent': row['cpu_percent']
            }

    return resources

def compare_servers(server1_data, server2_data, server1_name, server2_name):
    """Compare two servers and return winner/ratio"""
    if server1_data['rps'] > server2_data['rps'] * 1.1:  # 10% threshold
        ratio = server1_data['rps'] / server2_data['rps']
        return f"{server1_name} ({ratio:.1f}x)"
    elif server2_data['rps'] > server1_data['rps'] * 1.1:
        ratio = server2_data['rps'] / server1_data['rps']
        return f"{server2_name} ({ratio:.1f}x)"
    else:
        return "Tie"

def generate_report():
    """Generate comprehensive benchmark report"""

    # Load all results
    netty_results = load_csv_results("webflux-netty_results.csv")
    tomcat_results = load_csv_results("webflux-tomcat_results.csv")
    mvc_results = load_csv_results("spring-mvc_results.csv")
    resources = load_resource_usage()

    if not netty_results or not tomcat_results:
        print("Error: Missing benchmark results!")
        return

    has_mvc = len(mvc_results) > 0

    # Start building the report
    report = []

    report.append("# WebFlux Performance Benchmark: Comprehensive Report")
    report.append("")
    report.append("**Auto-generated from benchmark results**")
    report.append("")
    report.append("---")
    report.append("")

    # Executive Summary
    report.append("## Executive Summary")
    report.append("")

    servers = ["WebFlux/Netty", "WebFlux/Tomcat"]
    if has_mvc:
        servers.append("Spring MVC")

    report.append(f"This benchmark compares: **{', '.join(servers)}**")
    report.append("")

    # Resource Usage
    report.append("## Resource Usage")
    report.append("")
    report.append("| Server | Memory (MB) | Threads | CPU % |")
    report.append("|--------|-------------|---------|-------|")

    for server_key in ['webflux-netty', 'webflux-tomcat', 'spring-mvc']:
        if server_key in resources:
            r = resources[server_key]
            server_name = server_key.replace('-', '/').title()
            report.append(f"| {server_name} | {r['memory_mb']:.2f} | {r['threads']} | {r['cpu_percent']} |")

    report.append("")

    # Performance by Endpoint
    report.append("## Performance Results by Endpoint")
    report.append("")

    endpoints = sorted(set([r['endpoint'] for r in netty_results]))
    concurrency_levels = sorted(set([r['concurrency'] for r in netty_results]))

    for endpoint in endpoints:
        report.append(f"### {endpoint.upper()} Endpoint")
        report.append("")

        # Build comparison table
        if has_mvc:
            report.append("| Concurrency | Netty RPS | Tomcat RPS | MVC RPS | Netty Avg | Tomcat Avg | MVC Avg | Winner |")
            report.append("|-------------|-----------|------------|---------|-----------|------------|---------|--------|")
        else:
            report.append("| Concurrency | Netty RPS | Tomcat RPS | Netty Avg | Tomcat Avg | Winner |")
            report.append("|-------------|-----------|------------|-----------|------------|--------|")

        for c in concurrency_levels:
            netty = next((r for r in netty_results if r['endpoint'] == endpoint and r['concurrency'] == c), None)
            tomcat = next((r for r in tomcat_results if r['endpoint'] == endpoint and r['concurrency'] == c), None)
            mvc = next((r for r in mvc_results if r['endpoint'] == endpoint and r['concurrency'] == c), None) if has_mvc else None

            if netty and tomcat:
                winner = compare_servers(netty, tomcat, "Netty", "Tomcat")

                if has_mvc and mvc:
                    # Three-way comparison
                    if netty['rps'] > tomcat['rps'] and netty['rps'] > mvc['rps']:
                        if netty['rps'] > max(tomcat['rps'], mvc['rps']) * 1.1:
                            ratio = netty['rps'] / max(tomcat['rps'], mvc['rps'])
                            winner = f"**Netty ({ratio:.1f}x)**"
                    elif mvc['rps'] > netty['rps'] and mvc['rps'] > tomcat['rps']:
                        if mvc['rps'] > max(netty['rps'], tomcat['rps']) * 1.1:
                            ratio = mvc['rps'] / max(netty['rps'], tomcat['rps'])
                            winner = f"**MVC ({ratio:.1f}x)**"

                    report.append(f"| c={c} | {netty['rps']:.0f} | {tomcat['rps']:.0f} | {mvc['rps']:.0f} | "
                                f"{netty['mean_ms']:.2f}ms | {tomcat['mean_ms']:.2f}ms | {mvc['mean_ms']:.2f}ms | {winner} |")
                else:
                    report.append(f"| c={c} | {netty['rps']:.0f} | {tomcat['rps']:.0f} | "
                                f"{netty['mean_ms']:.2f}ms | {tomcat['mean_ms']:.2f}ms | {winner} |")

        report.append("")

    # Latency Analysis
    report.append("## Tail Latency Analysis")
    report.append("")
    report.append("High percentile latencies reveal performance under stress.")
    report.append("")

    for endpoint in ['simple', 'db-query']:
        for c in [50, 100]:
            report.append(f"### {endpoint.upper()} at c={c}")
            report.append("")

            if has_mvc:
                report.append("| Server | p50 | p95 | p99 | Max |")
                report.append("|--------|-----|-----|-----|-----|")
            else:
                report.append("| Server | p50 | p95 | p99 | Max |")
                report.append("|--------|-----|-----|-----|-----|")

            netty = next((r for r in netty_results if r['endpoint'] == endpoint and r['concurrency'] == c), None)
            tomcat = next((r for r in tomcat_results if r['endpoint'] == endpoint and r['concurrency'] == c), None)
            mvc = next((r for r in mvc_results if r['endpoint'] == endpoint and r['concurrency'] == c), None) if has_mvc else None

            if netty:
                report.append(f"| Netty | {netty['median_ms']:.2f}ms | {netty['p95_ms']:.2f}ms | "
                            f"{netty['p99_ms']:.2f}ms | {netty['max_ms']:.2f}ms |")
            if tomcat:
                report.append(f"| Tomcat | {tomcat['median_ms']:.2f}ms | {tomcat['p95_ms']:.2f}ms | "
                            f"{tomcat['p99_ms']:.2f}ms | {tomcat['max_ms']:.2f}ms |")
            if mvc:
                report.append(f"| Spring MVC | {mvc['median_ms']:.2f}ms | {mvc['p95_ms']:.2f}ms | "
                            f"{mvc['p99_ms']:.2f}ms | {mvc['max_ms']:.2f}ms |")

            report.append("")

    # Stability Analysis
    report.append("## Stability Analysis")
    report.append("")
    report.append("Coefficient of Variation (CV) = StdDev / Mean")
    report.append("Lower CV = more stable/predictable performance")
    report.append("")

    # Calculate stability metrics
    report.append("| Endpoint | Concurrency | Netty CV | Tomcat CV | MVC CV | Most Stable |")
    report.append("|----------|-------------|----------|-----------|--------|-------------|")

    for endpoint in ['simple', 'db-query', 'external-api']:
        for c in [10, 50, 100]:
            netty = next((r for r in netty_results if r['endpoint'] == endpoint and r['concurrency'] == c), None)
            tomcat = next((r for r in tomcat_results if r['endpoint'] == endpoint and r['concurrency'] == c), None)
            mvc = next((r for r in mvc_results if r['endpoint'] == endpoint and r['concurrency'] == c), None) if has_mvc else None

            if netty and tomcat:
                # Estimate StdDev from percentiles
                netty_cv = (netty['p95_ms'] - netty['median_ms']) / netty['mean_ms'] if netty['mean_ms'] > 0 else 0
                tomcat_cv = (tomcat['p95_ms'] - tomcat['median_ms']) / tomcat['mean_ms'] if tomcat['mean_ms'] > 0 else 0

                most_stable = "Netty" if netty_cv < tomcat_cv else "Tomcat"

                if has_mvc and mvc:
                    mvc_cv = (mvc['p95_ms'] - mvc['median_ms']) / mvc['mean_ms'] if mvc['mean_ms'] > 0 else 0
                    most_stable = min(
                        [("Netty", netty_cv), ("Tomcat", tomcat_cv), ("MVC", mvc_cv)],
                        key=lambda x: x[1]
                    )[0]
                    report.append(f"| {endpoint} | c={c} | {netty_cv:.3f} | {tomcat_cv:.3f} | {mvc_cv:.3f} | **{most_stable}** |")
                else:
                    report.append(f"| {endpoint} | c={c} | {netty_cv:.3f} | {tomcat_cv:.3f} | - | **{most_stable}** |")

    report.append("")

    # Overall Summary
    report.append("## Overall Performance Summary")
    report.append("")

    # Calculate averages across all tests
    netty_avg_rps = sum(r['rps'] for r in netty_results) / len(netty_results)
    tomcat_avg_rps = sum(r['rps'] for r in tomcat_results) / len(tomcat_results)

    report.append("### Average Throughput Across All Tests")
    report.append("")
    report.append("| Server | Average RPS | Relative Performance |")
    report.append("|--------|-------------|---------------------|")
    report.append(f"| Netty | {netty_avg_rps:.2f} | 1.0x (baseline) |")
    report.append(f"| Tomcat | {tomcat_avg_rps:.2f} | {tomcat_avg_rps/netty_avg_rps:.2f}x |")

    if has_mvc:
        mvc_avg_rps = sum(r['rps'] for r in mvc_results) / len(mvc_results)
        report.append(f"| Spring MVC | {mvc_avg_rps:.2f} | {mvc_avg_rps/netty_avg_rps:.2f}x |")

    report.append("")

    # Recommendations
    report.append("## Recommendations")
    report.append("")
    report.append("Based on the benchmark results:")
    report.append("")

    if netty_avg_rps > tomcat_avg_rps * 1.2:
        report.append(f"- **Netty is significantly faster** ({netty_avg_rps/tomcat_avg_rps:.1f}x) - recommended for high-performance applications")
    elif tomcat_avg_rps > netty_avg_rps * 1.2:
        report.append(f"- **Tomcat is significantly faster** ({tomcat_avg_rps/netty_avg_rps:.1f}x) - unexpected result!")
    else:
        report.append("- Performance is similar between Netty and Tomcat for this workload")

    if has_mvc:
        if netty_avg_rps > mvc_avg_rps * 1.5:
            report.append(f"- **Spring MVC is much slower** ({netty_avg_rps/mvc_avg_rps:.1f}x) - use WebFlux for I/O-bound workloads")
        elif mvc_avg_rps > netty_avg_rps:
            report.append("- **Spring MVC performs competitively** - blocking model works for this workload")

    report.append("")
    report.append("---")
    report.append("")
    report.append("*Report auto-generated by analyze_results.py*")

    # Write report
    with open("BENCHMARK_REPORT.md", 'w') as f:
        f.write('\n'.join(report))

    print("✓ Report generated: BENCHMARK_REPORT.md")

    # Return stability info
    return {
        'netty_avg': netty_avg_rps,
        'tomcat_avg': tomcat_avg_rps,
        'mvc_avg': mvc_avg_rps if has_mvc else None
    }

def check_stability():
    """Check if results are stable across runs by examining variance"""
    print("\n" + "="*50)
    print("Stability Analysis")
    print("="*50)

    netty_results = load_csv_results("webflux-netty_results.csv")
    tomcat_results = load_csv_results("webflux-tomcat_results.csv")

    if not netty_results or not tomcat_results:
        print("Cannot perform stability analysis - missing results")
        return

    print("\nVariance indicators (based on current run):")
    print("\nLatency Spread (p99-p50) / Mean - Lower is more stable")
    print("-" * 60)

    for endpoint in ['simple', 'db-query', 'external-api']:
        print(f"\n{endpoint.upper()}:")
        for c in [10, 50, 100]:
            netty = next((r for r in netty_results if r['endpoint'] == endpoint and r['concurrency'] == c), None)
            tomcat = next((r for r in tomcat_results if r['endpoint'] == endpoint and r['concurrency'] == c), None)

            if netty and tomcat:
                netty_spread = (netty['p99_ms'] - netty['median_ms']) / netty['mean_ms']
                tomcat_spread = (tomcat['p99_ms'] - tomcat['median_ms']) / tomcat['mean_ms']

                print(f"  c={c:3d}: Netty={netty_spread:.3f}, Tomcat={tomcat_spread:.3f}", end="")
                if netty_spread < tomcat_spread * 0.8:
                    print(" ← Netty more stable")
                elif tomcat_spread < netty_spread * 0.8:
                    print(" ← Tomcat more stable")
                else:
                    print(" ← Similar")

    print("\n\nNOTE: To truly assess stability across runs, you need to:")
    print("  1. Run benchmarks multiple times")
    print("  2. Save results with timestamps")
    print("  3. Compare variance between runs")
    print("  Current analysis only shows within-run variance")
    print()

if __name__ == "__main__":
    print("Analyzing benchmark results...")
    summary = generate_report()
    check_stability()

    if summary:
        print(f"\nSummary:")
        print(f"  Netty avg:  {summary['netty_avg']:.2f} req/s")
        print(f"  Tomcat avg: {summary['tomcat_avg']:.2f} req/s")
        if summary['mvc_avg']:
            print(f"  MVC avg:    {summary['mvc_avg']:.2f} req/s")
