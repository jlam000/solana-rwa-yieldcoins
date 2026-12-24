"""Full replication runner for Paper #10 (Solana RWAs & Yieldcoins)."""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def run_step(name: str) -> None:
    print(f"=== Running {name} ===")
    subprocess.run([sys.executable, str(ROOT / "scripts" / name)], check=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run Paper #10 pipeline.")
    parser.add_argument("--skip-fetch", action="store_true", help="Run panel/econometrics/figures/export from archived data.")
    args = parser.parse_args()
    if not args.skip_fetch:
        run_step("02_fetch_all_data.py")
    run_step("03_build_panel.py")
    run_step("04_econometrics.py")
    run_step("07_deepen_journal_analysis.py")
    run_step("05_make_figures.py")
    run_step("06_export_paper.py")
    print("Pipeline complete.")


if __name__ == "__main__":
    main()
