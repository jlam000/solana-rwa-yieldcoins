"""Journal-grade deepening module for Paper #10 (Solana RWAs & Yieldcoins).

Produces reproducible summary tables under data/tables/:
  1. table5_cash_etf_crosschain.csv — TradFi T-Bill/ETF parity (SGOV/SHV/^IRX)
     and Solana vs. Ethereum Ondo USDY cross-chain flow synchronization
  2. table6_subsidy_elasticity.csv — Token-incentive elasticity comparing vault TVL
     chasing vs. aggregate circulating stablecoin supply creation (PYUSD, USDG)
  3. table7_full_stack_issuance.csv — Complete 9-issuer Solana stablecoin &
     institutional credit stack (Huma PST, Maple syrupUSDC, USDtb, USD1, USDS, USDe)
  4. table8_looping_backtest.csv & data/rwa_looping_curves.csv — Unlevered (1x) vs.
     Recursive Kamino Looping (2x/3x ONYC, 2x PRIME) carry backtest net of borrow spread
"""
from __future__ import annotations

import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats
from scipy.stats import norm

warnings.filterwarnings("ignore")

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
TAB_DIR = DATA_DIR / "tables"
TAB_DIR.mkdir(parents=True, exist_ok=True)


def ols_hac(df: pd.DataFrame, y_col: str, x_cols: list[str], lags: int = 14) -> dict:
    sub = df[[y_col] + x_cols].replace([np.inf, -np.inf], np.nan).dropna()
    X = sm.add_constant(sub[x_cols].astype(float), has_constant="add")
    res = sm.OLS(sub[y_col].astype(float), X).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    return {
        "n": int(res.nobs),
        "r2": float(res.rsquared),
        "params": {
            k: {"coef": float(res.params[k]), "se": float(res.bse[k]), "t": float(res.tvalues[k]), "p": float(res.pvalues[k])}
            for k in res.params.index
        },
    }


def analyze_cash_etf_crosschain(df: pd.DataFrame) -> None:
    print("=== [1] TRADFI ETF BENCHMARK (SGOV/SHV) & CROSS-CHAIN USDY FLOWS ===")
    df = df.copy()
    df["dlog_usdy_eth_tvl"] = np.log(df["usdy_eth_tvl"] / df["usdy_eth_tvl"].shift(1)) * 100.0
    df["sgov_ret_30d_ann"] = (np.log(df["sgov_close"] / df["sgov_close"].shift(30)) * (365.0 / 30.0) * 100.0)

    # Cross-chain USDY: Solana ($7.44M) vs Ethereum ($1.27B)
    sub_u = df[["usdy_sol_apy", "usdy_eth_apy", "usdy_sol_tvl", "usdy_eth_tvl", "dlog_usdy_sol_tvl", "dlog_usdy_eth_tvl", "tbill_3m_pct", "usdy_spread_tbill", "sgov_close"]].dropna().copy()
    r_flow, p_flow = stats.pearsonr(sub_u["dlog_usdy_sol_tvl"], sub_u["dlog_usdy_eth_tvl"])
    reg_flow = ols_hac(sub_u, "dlog_usdy_sol_tvl", ["dlog_usdy_eth_tvl", "usdy_spread_tbill"], lags=14)

    # Compare yield stability vs SGOV/SHV price range & IRX
    rows = [
        {
            "metric": "Ondo USDY APY Gap (Solana minus Ethereum)",
            "n_obs": len(sub_u),
            "mean_val": float((sub_u["usdy_sol_apy"] - sub_u["usdy_eth_apy"]).mean()),
            "std_or_se": float((sub_u["usdy_sol_apy"] - sub_u["usdy_eth_apy"]).std()),
            "stat_val": 0.0,
            "p_val": 1.0,
            "extra": f"Sol=${sub_u['usdy_sol_tvl'].iloc[-1]/1e6:.2f}M vs Eth=${sub_u['usdy_eth_tvl'].iloc[-1]/1e6:.2f}M",
        },
        {
            "metric": "USDY Daily Log TVL Flow Sync (Solana vs Eth)",
            "n_obs": len(sub_u),
            "mean_val": float(r_flow),
            "std_or_se": float(reg_flow["params"]["dlog_usdy_eth_tvl"]["se"]),
            "stat_val": float(reg_flow["params"]["dlog_usdy_eth_tvl"]["t"]),
            "p_val": float(reg_flow["params"]["dlog_usdy_eth_tvl"]["p"]),
            "extra": f"HAC beta={reg_flow['params']['dlog_usdy_eth_tvl']['coef']:+.3f}, R2={reg_flow['r2']:.4f}",
        },
        {
            "metric": "SGOV ETF Price Stability vs ^IRX (Full Window)",
            "n_obs": int(df["sgov_close"].notna().sum()),
            "mean_val": float(df["sgov_close"].mean()),
            "std_or_se": float(df["sgov_close"].std()),
            "stat_val": float(df["shv_close"].mean()),
            "p_val": float(df["tbill_3m_pct"].mean()),
            "extra": f"SGOV range=${df['sgov_close'].min():.2f}-${df['sgov_close'].max():.2f}",
        },
    ]
    out = pd.DataFrame(rows)
    out.to_csv(TAB_DIR / "table5_cash_etf_crosschain.csv", index=False)
    print(out.to_string(index=False))


def analyze_subsidy_elasticity(df: pd.DataFrame) -> None:
    print("\n=== [2] SUBSIDY ELASTICITY: MERCENARY VAULT CHURN VS NET SUPPLY ===")
    d = df.copy()
    for col in ["kam_pyusd_tvl", "kam_usdg_tvl", "jup_pyusd_tvl"]:
        lcol = "dlog_" + col
        d[lcol] = np.log(d[col] / d[col].shift(1)) * 100.0
        s = d[lcol].dropna()
        if len(s) > 10:
            lo, hi = s.quantile(0.02), s.quantile(0.98)
            d[lcol + "_w"] = d[lcol].clip(lo, hi)

    for col in ["dlog_sc_pyusd", "dlog_sc_usdg"]:
        s = d[col].dropna()
        if len(s) > 10:
            lo, hi = s.quantile(0.02), s.quantile(0.98)
            d[col + "_w"] = d[col].clip(lo, hi)

    d["kam_pyusd_rew_lag1"] = d["kam_pyusd_rew"].shift(1)
    d["kam_usdg_rew_lag1"] = d["kam_usdg_rew"].shift(1)
    d["kam_pyusd_share_pct"] = (d["kam_pyusd_tvl"] / d["sc_pyusd"]) * 100.0
    d["kam_usdg_share_pct"] = (d["kam_usdg_tvl"] / d["sc_usdg"]) * 100.0

    rows = []
    specs = [
        ("Kamino PYUSD Vault Growth (%)", "dlog_kam_pyusd_tvl_w", ["kam_pyusd_rew_lag1", "kam_pyusd_base", "sol_ret_pct"]),
        ("Solana PYUSD Net Supply Growth (%)", "dlog_sc_pyusd_w", ["kam_pyusd_rew_lag1", "kam_pyusd_base", "sol_ret_pct"]),
        ("Kamino PYUSD Vault Share of Supply (%)", "kam_pyusd_share_pct", ["kam_pyusd_rew_lag1", "tbill_3m_pct"]),
        ("Kamino USDG Vault Growth (%)", "dlog_kam_usdg_tvl_w", ["kam_usdg_rew_lag1", "kam_usdg_base", "sol_ret_pct"]),
        ("Solana USDG Net Supply Growth (%)", "dlog_sc_usdg_w", ["kam_usdg_rew_lag1", "kam_usdg_base", "sol_ret_pct"]),
        ("Kamino USDG Vault Share of Supply (%)", "kam_usdg_share_pct", ["kam_usdg_rew_lag1", "tbill_3m_pct"]),
    ]
    for lbl, y_c, x_cs in specs:
        res = ols_hac(d, y_c, x_cs, lags=7)
        key_rew = x_cs[0]
        st = res["params"][key_rew]
        rows.append({
            "model": lbl,
            "regressor": key_rew,
            "n_days": res["n"],
            "beta_reward": st["coef"],
            "hac_se": st["se"],
            "t_stat": st["t"],
            "p_val": st["p"],
            "r2": res["r2"],
        })
    out = pd.DataFrame(rows)
    out.to_csv(TAB_DIR / "table6_subsidy_elasticity.csv", index=False)
    print(out.to_string(index=False))


def analyze_full_stack_issuance(df: pd.DataFrame) -> None:
    print("\n=== [3] COMPLETE 9-ISSUER SOLANA STABLECOIN & CREDIT STACK ===")
    sc_cols = ["sc_usdc", "sc_pyusd", "sc_usd1", "sc_usdg", "sc_usde", "sc_usds", "sc_usdtb", "sc_usdgo", "sc_cash"]
    latest = df.dropna(subset=["sc_usdc"]).iloc[-1]
    tot_sc = sum(float(latest[c]) for c in sc_cols if pd.notna(latest[c]))

    rows = []
    for c in sc_cols:
        sub = df[c].dropna()
        if sub.empty:
            continue
        val_m = float(sub.iloc[-1] / 1e6)
        share_pct = float(sub.iloc[-1] / tot_sc * 100.0) if tot_sc > 0 else np.nan
        # Compare vs 180d ago if available
        val_180 = float(sub.iloc[-180] / 1e6) if len(sub) >= 180 else float(sub.iloc[0] / 1e6)
        rows.append({
            "instrument": c.replace("sc_", "").upper(),
            "category": "Stablecoin / Synthetic Dollar",
            "n_days": len(sub),
            "latest_tvl_or_supply_M": val_m,
            "share_of_stack_pct": share_pct,
            "prior_180d_M": val_180,
            "growth_180d_pct": ((val_m / val_180) - 1.0) * 100.0 if val_180 > 0 else np.nan,
        })

    # Add credit RWAs (Huma PayFi + PST loop, Maple syrupUSDC coll, OnRe ONYC + coll, Hastra PRIME + coll, USDtb prot)
    for col, nm, cat in [
        ("huma_sol_tvl", "HUMA PayFi Total Solana", "Institutional Credit RWA"),
        ("pst_coll_tvl", "Huma PST (Kamino Collateral)", "Kamino Looped Collateral"),
        ("syrupusdc_coll_tvl", "Maple syrupUSDC (Kamino Coll.)", "Kamino Looped Collateral"),
        ("usdtb_prot_tvl", "Ethena USDtb Solana", "Tokenized Treasury / Repo"),
    ]:
        sub = df[col].dropna()
        if sub.empty:
            continue
        rows.append({
            "instrument": nm,
            "category": cat,
            "n_days": len(sub),
            "latest_tvl_or_supply_M": float(sub.iloc[-1] / 1e6),
            "share_of_stack_pct": float(sub.iloc[-1] / df["huma_sol_tvl"].dropna().iloc[-1] * 100.0) if col == "pst_coll_tvl" else np.nan,
            "prior_180d_M": float(sub.iloc[0] / 1e6),
            "growth_180d_pct": ((float(sub.iloc[-1]) / float(sub.iloc[0])) - 1.0) * 100.0,
        })

    out = pd.DataFrame(rows)
    out.to_csv(TAB_DIR / "table7_full_stack_issuance.csv", index=False)
    print(f"Total 9-issuer Solana stablecoin/yieldcoin supply (Dec 22, 2026): ${tot_sc/1e9:.2f}B")
    print(out.to_string(index=False))


def psr_stat(r: pd.Series) -> float:
    n = len(r)
    if n < 10 or r.std() == 0:
        return np.nan
    sr = r.mean() / r.std()
    sk = float(stats.skew(r))
    ku = float(stats.kurtosis(r, fisher=False))
    denom = np.sqrt(max(1.0 - sk * sr + ((ku - 1.0) / 4.0) * (sr ** 2), 1e-8))
    return float(norm.cdf(sr * np.sqrt(n - 1) / denom))


def analyze_looping_backtest(df: pd.DataFrame) -> None:
    print("\n=== [4] RECURSIVE KAMINO RWA LOOPING BACKTEST vs UNLEVERED & T-BILLS ===")
    cols = ["date", "tbill_3m_pct", "buidl_apy", "usdy_sol_apy", "onyc_apy", "prime_apy", "kam_usdc_apy", "dlog_onyc_coll_tvl", "sol_ret_pct"]
    sub = df[cols].dropna(subset=["onyc_apy", "prime_apy", "buidl_apy", "usdy_sol_apy", "kam_usdc_apy", "tbill_3m_pct"]).copy()
    sub = sub.sort_values("date").set_index("date")

    # Daily gross accrual yields; borrow cost = Kamino USDC supply APY + 150 bps utilization/borrow wedge + 50 bps p.a. loop rebalance drag
    rf_d = sub["tbill_3m_pct"] / 100.0 / 365.0
    buidl_d = sub["buidl_apy"] / 100.0 / 365.0
    usdy_d = sub["usdy_sol_apy"] / 100.0 / 365.0
    onyc_d = sub["onyc_apy"] / 100.0 / 365.0
    prime_d = sub["prime_apy"] / 100.0 / 365.0
    # Borrow rate includes +150 bps Kamino borrow spread + 50 bps loop rebalance fee = +200 bps over supply rate
    borrow_d = (sub["kam_usdc_apy"] + 1.50) / 100.0 / 365.0
    drag_d = 0.0050 / 365.0

    # Mark-to-market collateral liquidation/slippage stress on SOL <= -5% crash days (from Table 4 empirical -0.51% ONYC deleveraging trim * 10 bps rebalance cost)
    crash_shock = np.where(sub["sol_ret_pct"] <= -5.0, -0.0005, 0.0)

    strats = {
        "Tokenized Treasury 1x (Ondo USDY)": usdy_d,
        "Tokenized Treasury 1x (BlackRock BUIDL)": buidl_d,
        "Unlevered Credit RWA 1x (Hastra PRIME)": prime_d,
        "Unlevered Credit RWA 1x (OnRe ONYC)": onyc_d,
        "Kamino Recursive Loop 2x (Hastra PRIME)": 2.0 * prime_d - 1.0 * borrow_d - drag_d + crash_shock,
        "Kamino Recursive Loop 2x (OnRe ONYC)": 2.0 * onyc_d - 1.0 * borrow_d - drag_d + crash_shock,
        "Kamino Recursive Loop 3x (OnRe ONYC)": 3.0 * onyc_d - 2.0 * borrow_d - 2.0 * drag_d + 2.0 * crash_shock,
    }

    rows = []
    curves = pd.DataFrame(index=sub.index)
    for name, r in strats.items():
        ex = r - rf_d
        eq = (1.0 + r).cumprod()
        curves[name] = eq
        cagr = (float(eq.iloc[-1]) ** (365.0 / len(r)) - 1.0) * 100.0
        vol = float(r.std() * np.sqrt(365.0) * 100.0)
        es = float((ex.mean() * 365.0) / (ex.std() * np.sqrt(365.0))) if ex.std() > 1e-9 else np.nan
        dd = float((eq / eq.cummax() - 1.0).min() * 100.0)
        rows.append({
            "strategy": name,
            "n_days": len(r),
            "cagr_pct": cagr,
            "ann_vol_pct": vol,
            "excess_sharpe": es,
            "max_dd_pct": dd,
            "pct_days_beat_tbill": float((ex > 0).mean() * 100.0),
            "psr_zero": psr_stat(ex),
        })

    out = pd.DataFrame(rows)
    out.to_csv(TAB_DIR / "table8_looping_backtest.csv", index=False)
    curves.to_csv(DATA_DIR / "rwa_looping_curves.csv")
    print(out.to_string(index=False))


def main() -> None:
    df = pd.read_csv(DATA_DIR / "rwa_daily_panel.csv")
    analyze_cash_etf_crosschain(df)
    analyze_subsidy_elasticity(df)
    analyze_full_stack_issuance(df)
    analyze_looping_backtest(df)
    print("\n[OK] All 4 Paper #10 deepened tables saved to data/tables/.")


if __name__ == "__main__":
    main()
