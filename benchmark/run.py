import os
import sys
import argparse
import asyncio

# Ensure workspace root and backend root are in sys.path
WORKSPACE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
BACKEND_ROOT = os.path.join(WORKSPACE_ROOT, "backend")

if WORKSPACE_ROOT not in sys.path:
    sys.path.insert(0, WORKSPACE_ROOT)
if BACKEND_ROOT not in sys.path:
    sys.path.insert(0, BACKEND_ROOT)

from benchmark.runners.runner import BenchmarkRunner


def print_table(baseline, sellable):
    rev_delta = ((sellable.revenue_per_mission_inr - baseline.revenue_per_mission_inr) / (baseline.revenue_per_mission_inr or 1)) * 100
    conv_delta = sellable.conversion_rate_percent - baseline.conversion_rate_percent

    print("\n" + "=" * 70)
    print("  SELLABLE AGENTIC COMMERCE BENCHMARK RESULTS (Track 1)")
    print("=" * 70)
    print(f"{'Metric':<30} | {'Baseline Cart':<15} | {'SELLABLE Layer':<15} | {'Delta':<10}")
    print("-" * 70)
    print(f"{'Revenue / Mission (INR)':<30} | Rs {baseline.revenue_per_mission_inr:<12.2f} | Rs {sellable.revenue_per_mission_inr:<12.2f} | +{rev_delta:.1f}%")
    print(f"{'Conversion Rate (%)':<30} | {baseline.conversion_rate_percent:<14.1f}% | {sellable.conversion_rate_percent:<14.1f}% | +{conv_delta:.1f}%")
    print(f"{'Average Order Value (AOV)':<30} | Rs {baseline.average_aov_inr:<12.2f} | Rs {sellable.average_aov_inr:<12.2f} |")
    print(f"{'Realized Margin (%)':<30} | {baseline.realized_margin_percent:<14.1f}% | {sellable.realized_margin_percent:<14.1f}% |")
    print(f"{'Rescued Abandoned Missions':<30} | {baseline.rescued_missions_count:<15} | {sellable.rescued_missions_count:<15} |")
    print(f"{'Policy / Gate Violations':<30} | {baseline.policy_violations_count:<15} | {sellable.policy_violations_count:<15} | (Strict 0)")
    print("=" * 70 + "\n")


async def main():
    parser = argparse.ArgumentParser(description="SELLABLE Benchmark Runner CLI")
    parser.add_argument(
        "--scenarios",
        default=os.path.join(os.path.dirname(__file__), "data/scenarios/standard_50.json"),
        help="Path to scenarios JSON file",
    )
    parser.add_argument("--mode", default="compare", choices=["baseline", "sellable", "compare"])
    parser.add_argument("--verify-reproducibility", action="store_true")
    args = parser.parse_args()

    baseline, sellable = await BenchmarkRunner.run_suite(args.scenarios)
    print_table(baseline, sellable)


if __name__ == "__main__":
    asyncio.run(main())
