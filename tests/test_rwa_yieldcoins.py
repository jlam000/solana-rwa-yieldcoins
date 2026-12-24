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
        "table5_cash_etf_crosschain.csv",
        "table6_subsidy_elasticity.csv",
        "table7_full_stack_issuance.csv",
        "table8_looping_backtest.csv",
    ]:
        assert (ROOT / "data" / "tables" / fn).exists(), f"Missing {fn}"


def test_subsidy_elasticity_and_looping_dominance():
    t6 = pd.read_csv(ROOT / "data" / "tables" / "table6_subsidy_elasticity.csv")
    usdg_v = t6[t6["model"] == "Kamino USDG Vault Growth (%)"].iloc[0]
    usdg_s = t6[t6["model"] == "Solana USDG Net Supply Growth (%)"].iloc[0]
    assert float(usdg_v["beta_reward"]) > 5.0 and float(usdg_v["p_val"]) < 1e-4
    assert float(usdg_s["p_val"]) > 0.10

    t8 = pd.read_csv(ROOT / "data" / "tables" / "table8_looping_backtest.csv")
    onyc_3x = float(t8[t8["strategy"] == "Kamino Recursive Loop 3x (OnRe ONYC)"]["cagr_pct"].iloc[0])
    prime_1x = float(t8[t8["strategy"] == "Unlevered Credit RWA 1x (Hastra PRIME)"]["cagr_pct"].iloc[0])
    prime_2x = float(t8[t8["strategy"] == "Kamino Recursive Loop 2x (Hastra PRIME)"]["cagr_pct"].iloc[0])
    assert onyc_3x > 18.0
    assert prime_2x < prime_1x

