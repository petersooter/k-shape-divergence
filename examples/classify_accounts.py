"""
Example: classify account trajectories from a YAML file.

Usage:
  python examples/classify_accounts.py
  python examples/classify_accounts.py --input data/sample_accounts.yaml
"""

import argparse
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    print("Install PyYAML: pip install pyyaml")
    sys.exit(1)

sys.path.insert(0, str(Path(__file__).parent.parent))

from kshape import classify_accounts

COLORS = {
    "stalling":     "\033[91m",
    "neutral":      "\033[93m",
    "accelerating": "\033[92m",
    "implemented":  "\033[94m",
}
RESET = "\033[0m"
BOLD  = "\033[1m"

ICONS = {
    "stalling":     "↓ STALLING",
    "neutral":      "→ NEUTRAL",
    "accelerating": "↑ ACCELERATING",
    "implemented":  "✓ IMPLEMENTED",
}


def print_results(results: list) -> None:
    print(f"\n{BOLD}{'='*60}{RESET}")
    print(f"{BOLD}  K-SHAPE TRAJECTORY SCAN{RESET}")
    print(f"{'='*60}")

    stalling     = sum(1 for r in results if r.trajectory == "stalling")
    accelerating = sum(1 for r in results if r.trajectory == "accelerating")
    print(f"  {len(results)} accounts  |  {BOLD}{stalling} stalling{RESET}  |  {accelerating} accelerating\n")

    for r in results:
        color = COLORS.get(r.trajectory, "")
        icon  = ICONS.get(r.trajectory, r.trajectory)
        print(f"  {BOLD}{r.account_name:<28}{RESET} {color}{icon:<18}{RESET}  net:{r.net_score:+d}  (stall:{r.stall_score} accel:{r.accel_score})")
        if r.stall_drivers:
            print(f"    Stall drivers:  {', '.join(r.stall_drivers)}")
        if r.accel_drivers:
            print(f"    Accel drivers:  {', '.join(r.accel_drivers)}")
        if r.intervention:
            print(f"    Intervention:   {r.intervention}")
        print()

    print(f"{'='*60}\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Classify K-Shape trajectory for a list of accounts.")
    parser.add_argument("--input", default="data/sample_accounts.yaml")
    args = parser.parse_args()

    with open(args.input) as f:
        data = yaml.safe_load(f)

    results = classify_accounts(data["accounts"])
    print_results(results)
