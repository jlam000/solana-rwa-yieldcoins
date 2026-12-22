"""Verification suite for Solana RWAs & Yieldcoins replication artifacts."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def test_panel_integrity():
    df = pd.read_csv(ROOT / "data" / "rwa_daily_panel.csv")
    assert len(df) >= 1100
    for c in ["date", "tbill_3m_pct", "onyc_apy", "prime_apy", "buidl_apy", "usdy_sol_apy", "onyc_loop_pct", "prime_loop_pct"]:
        assert c in df.columns
    assert df["onyc_loop_pct"].dropna().mean() > 30.0
    assert df["prime_loop_pct"].dropna().mean() > 50.0


def test_econometric_outputs():
    res = json.loads((ROOT / "data" / "econometric_results.json").read_text(encoding="utf-8"))
    assert res["t2_models"]["USDY_Sol_APY"]["r2"] > 0.70
    assert res["t2_models"]["USDY_Sol_APY"]["params"]["tbill_3m_pct"]["t"] > 5.0


def test_rerun_econometrics():
    subprocess.run([sys.executable, str(ROOT / "scripts" / "04_econometrics.py")], check=True)
    for fn in [
        "table1_rwa_taxonomy.csv",
        "table2_tbill_passthrough.csv",
        "table3_collateral_looping.csv",
        "table4_stress_resilience.csv",
    ]:
        assert (ROOT / "data" / "tables" / fn).exists(), f"Missing {fn}"
