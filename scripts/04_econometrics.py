"""
Step 4 (Paper #10 / Option 2): Newey-West HAC econometrics & microstructure tests
for Solana Tokenized Treasuries, Institutional Credit RWAs, and Yieldcoins.
"""
from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import pandas as pd
import statsmodels.api as sm

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
TAB_DIR = DATA_DIR / "tables"


def ols_hac(df: pd.DataFrame, y_col: str, x_cols: list[str], lags: int = 14) -> dict:
    sub = df[[y_col] + x_cols].replace([np.inf, -np.inf], np.nan).dropna().copy()
    y = sub[y_col].astype(float)
    X = sm.add_constant(sub[x_cols].astype(float), has_constant="add")
    res = sm.OLS(y, X).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    params = {}
    for k in res.params.index:
        params[k] = {"coef": float(res.params[k]), "se": float(res.bse[k]), "t": float(res.tvalues[k]), "p": float(res.pvalues[k])}
    return {"n": int(res.nobs), "r2": float(res.rsquared), "adj_r2": float(res.rsquared_adj), "params": params}


def main():
    TAB_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(DATA_DIR / "rwa_daily_panel.csv")
    df["sol_ret_lag1"] = df["sol_ret_pct"].shift(1)
    df["d_tbill"] = df["tbill_3m_pct"].diff()

    # =========================================================================
    # TABLE 1 / H1: Solana RWA & Yieldcoin Taxonomy (Yields, Spreads, Collateral)
    # =========================================================================
    series_specs = [
        ("BlackRock BUIDL", "Tokenized Treasury", "buidl_tvl", "buidl_apy", "buidl_base", "buidl_rew", "buidl_spread_tbill"),
        ("Ondo USDY (Solana)", "Tokenized Treasury", "usdy_sol_tvl", "usdy_sol_apy", "usdy_sol_base", "usdy_sol_rew", "usdy_spread_tbill"),
        ("OnRe ONYC", "Reinsurance / Credit RWA", "onyc_tvl", "onyc_apy", "onyc_base", "onyc_rew", "onyc_spread_tbill"),
        ("Hastra PRIME (Figure)", "Institutional Credit RWA", "prime_tvl", "prime_apy", "prime_base", "prime_rew", "prime_spread_tbill"),
        ("Kamino PYUSD Vault", "Subsidized Stablecoin", "kam_pyusd_tvl", "kam_pyusd_apy", "kam_pyusd_base", "kam_pyusd_rew", None),
        ("Kamino USDG Vault", "Subsidized Stablecoin", "kam_usdg_tvl", "kam_usdg_apy", "kam_usdg_base", "kam_usdg_rew", None),
        ("Jupiter PYUSD Vault", "Institutional Stablecoin", "jup_pyusd_tvl", "jup_pyusd_apy", "jup_pyusd_base", "jup_pyusd_rew", None),
        ("Jupiter USDe Vault", "Synthetic Dollar", "jup_usde_tvl", "jup_usde_apy", "jup_usde_base", "jup_usde_rew", None),
        ("Kamino USDC Ref", "DeFi Money Market", "kam_usdc_tvl", "kam_usdc_apy", "kam_usdc_base", "kam_usdc_rew", "kam_usdc_spread_tbill"),
    ]
    t1_rows = []
    for nm, cls, c_tvl, c_apy, c_base, c_rew, c_spr in series_specs:
        sub = df.dropna(subset=[c_tvl, c_apy]).copy()
        if sub.empty:
            continue
        spr_val = float(sub[c_spr].mean()) if c_spr and c_spr in sub.columns else float((sub[c_apy] - sub["tbill_3m_pct"]).mean())
        t1_rows.append({
            "instrument": nm,
            "asset_class": cls,
            "n_days": len(sub),
            "date_min": sub["date"].min(),
            "date_max": sub["date"].max(),
            "latest_tvl_M": float(sub[c_tvl].iloc[-1] / 1e6),
            "mean_apy_pct": float(sub[c_apy].mean()),
            "latest_apy_pct": float(sub[c_apy].iloc[-1]),
            "mean_base_pct": float(sub[c_base].mean()) if c_base in sub.columns else np.nan,
            "mean_rew_pct": float(sub[c_rew].mean()) if c_rew in sub.columns else 0.0,
            "mean_spread_tbill_bps": spr_val * 100.0,
            "apy_std_pct": float(sub[c_apy].std()),
        })
    t1_df = pd.DataFrame(t1_rows)
    t1_df.to_csv(TAB_DIR / "table1_rwa_taxonomy.csv", index=False)
    print("\n--- Table 1: Solana RWA, Credit & Yieldcoin Taxonomy ---")
    print(t1_df[["instrument", "n_days", "latest_tvl_M", "mean_apy_pct", "mean_base_pct", "mean_rew_pct", "mean_spread_tbill_bps", "apy_std_pct"]].to_string(index=False))

    # =========================================================================
    # TABLE 2 / H2: T-Bill Pass-Through Regressions (Sovereign vs. Credit RWA)
    # =========================================================================
    t2_models = {
        "USDY_Sol_APY": ols_hac(df, "usdy_sol_apy", ["tbill_3m_pct", "sol_ret_30d", "sol_range_pct"], lags=14),
        "BUIDL_Sol_APY": ols_hac(df, "buidl_apy", ["tbill_3m_pct", "sol_ret_30d", "sol_range_pct"], lags=14),
        "ONYC_Credit_APY": ols_hac(df, "onyc_apy", ["tbill_3m_pct", "sol_ret_30d", "sol_range_pct"], lags=14),
        "PRIME_Credit_APY": ols_hac(df, "prime_apy", ["tbill_3m_pct", "sol_ret_30d", "sol_range_pct"], lags=14),
        "Kamino_USDC_APY": ols_hac(df[df["date"] >= "2025-01-01"], "kam_usdc_apy", ["tbill_3m_pct", "sol_ret_30d", "sol_range_pct"], lags=14),
    }
    t2_rows = []
    for nm, res in t2_models.items():
        for v, st in res["params"].items():
            t2_rows.append({"model": nm, "variable": v, **st, "n": res["n"], "r2": res["r2"]})
    pd.DataFrame(t2_rows).to_csv(TAB_DIR / "table2_tbill_passthrough.csv", index=False)
    print("\n--- Table 2: U.S. 3M T-Bill Pass-Through by Asset Class (HAC-14) ---")
    for k, res in t2_models.items():
        p = res["params"]
        print(f"  {k:18s} (n={res['n']:3d}, R2={res['r2']:.3f}): TBill={p['tbill_3m_pct']['coef']:+.4f} (t={p['tbill_3m_pct']['t']:+.2f}), "
              f"SOL30d={p['sol_ret_30d']['coef']:+.4f} (t={p['sol_ret_30d']['t']:+.2f})")

    # =========================================================================
    # TABLE 3 / H3: Kamino Collateral Looping & Carry Spread Drivers
    # =========================================================================
    # Winsorize dlog growth at 1%-99% so launch day jump does not bias slope
    for col in ["dlog_onyc_coll_tvl", "dlog_prime_coll_tvl", "dlog_syrupusdc_coll_tvl", "dlog_onyc_tvl", "dlog_prime_tvl"]:
        sub_c = df[col].dropna()
        if not sub_c.empty:
            df[f"{col}_w"] = df[col].clip(sub_c.quantile(0.01), sub_c.quantile(0.99))

    df["onyc_carry_lag1"] = df["onyc_carry_net_kam"].shift(1)
    df["prime_carry_lag1"] = df["prime_carry_net_kam"].shift(1)
    t3_models = {
        "ONYC_Loop_Ratio_Pct": ols_hac(df, "onyc_loop_pct", ["onyc_carry_net_kam", "sol_ret_30d", "sol_range_pct"], lags=14),
        "PRIME_Loop_Ratio_Pct": ols_hac(df, "prime_loop_pct", ["prime_carry_net_kam", "sol_ret_30d", "sol_range_pct"], lags=14),
        "ONYC_Coll_Growth_w": ols_hac(df, "dlog_onyc_coll_tvl_w", ["onyc_carry_lag1", "sol_ret_lag1", "sol_range_pct"], lags=14),
        "PRIME_Coll_Growth_w": ols_hac(df, "dlog_prime_coll_tvl_w", ["prime_carry_lag1", "sol_ret_lag1", "sol_range_pct"], lags=14),
        "SyrupUSDC_Coll_Growth_w": ols_hac(df, "dlog_syrupusdc_coll_tvl_w", ["sol_ret_lag1", "sol_range_pct", "tbill_3m_pct"], lags=14),
    }
    t3_rows = []
    for nm, res in t3_models.items():
        for v, st in res["params"].items():
            t3_rows.append({"model": nm, "variable": v, **st, "n": res["n"], "r2": res["r2"]})
    pd.DataFrame(t3_rows).to_csv(TAB_DIR / "table3_collateral_looping.csv", index=False)
    print("\n--- Table 3: DeFi Collateral Looping & Non-Crypto Insulation ---")
    for k in ["ONYC_Loop_Ratio_Pct", "PRIME_Loop_Ratio_Pct"]:
        s = df[k.replace("ONYC_Loop_Ratio_Pct", "onyc_loop_pct").replace("PRIME_Loop_Ratio_Pct", "prime_loop_pct")].dropna()
        r = t3_models[k]
        p = r["params"]
        print(f"  {k:22s}: mean={s.mean():.1f}%, latest={s.iloc[-1]:.1f}% | CarryCoef={list(p.values())[1]['coef']:+.3f} (t={list(p.values())[1]['t']:+.2f}), "
              f"SOL30d={p['sol_ret_30d']['coef']:+.3f} (t={p['sol_ret_30d']['t']:+.2f}), R2={r['r2']:.3f}")

    # =========================================================================
    # TABLE 4 / H4: Stress-Day Stability (RWA Collateral vs. Stablecoins vs. DEX LPs)
    # =========================================================================
    stress = df[df["date"] >= "2025-06-01"].dropna(subset=["sol_ret_pct"]).copy()
    stress["regime"] = np.where(stress["sol_ret_pct"] <= -5.0, "Crash Days (SOL <= -5%)",
                                np.where(stress["sol_ret_pct"] >= 5.0, "Rally Days (SOL >= +5%)", "Normal Days"))
    flow_cols = [c for c in ["dlog_onyc_tvl", "dlog_prime_tvl", "dlog_buidl_tvl", "dlog_usdy_sol_tvl",
                             "dlog_onyc_coll_tvl_w", "dlog_prime_coll_tvl_w", "dlog_sc_pyusd", "dlog_sc_usdg",
                             "dlog_sc_usde", "dlog_dex_syrup_tvl", "dlog_dex_prime_tvl"] if c in stress.columns]
    # Winsorize all flow cols 1-99% for clean comparison
    for fc in flow_cols:
        s_ok = stress[fc].dropna()
        if not s_ok.empty:
            stress[fc] = stress[fc].clip(s_ok.quantile(0.01), s_ok.quantile(0.99))
    t4_cells = stress.groupby("regime")[["sol_ret_pct"] + flow_cols].agg(["count", "mean"])
    flat_rows = []
    for reg in ["Crash Days (SOL <= -5%)", "Normal Days", "Rally Days (SOL >= +5%)"]:
        if reg not in t4_cells.index:
            continue
        row = {"regime": reg, "n_days": int(t4_cells.loc[reg, ("sol_ret_pct", "count")]), "mean_sol_ret": float(t4_cells.loc[reg, ("sol_ret_pct", "mean")])}
        for fc in flow_cols:
            row[fc] = float(t4_cells.loc[reg, (fc, "mean")])
        flat_rows.append(row)
    t4_df = pd.DataFrame(flat_rows)
    t4_df.to_csv(TAB_DIR / "table4_stress_resilience.csv", index=False)
    print("\n--- Table 4: Post-2025-06 Stress Regime Flows (% Daily Change) ---")
    print(t4_df[["regime", "n_days", "mean_sol_ret", "dlog_onyc_tvl", "dlog_buidl_tvl", "dlog_onyc_coll_tvl_w", "dlog_sc_pyusd", "dlog_sc_usdg", "dlog_dex_syrup_tvl"]].to_string(index=False))

    summary = {
        "date_min": str(df["date"].min()),
        "date_max": str(df["date"].max()),
        "n_days": int(len(df)),
        "t1_taxonomy": t1_rows,
        "t2_models": t2_models,
        "t3_models": t3_models,
        "t4_stress": flat_rows,
    }
    (DATA_DIR / "econometric_results.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("\nSaved all Paper #10 tables & econometric_results.json.")


if __name__ == "__main__":
    main()
