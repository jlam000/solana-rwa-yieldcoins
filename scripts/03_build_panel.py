"""
Step 3 (Paper #10 / Option 2): Build unified daily panel (rwa_daily_panel.csv)
combining Solana tokenized Treasuries (BUIDL, USDY, USDtb), institutional credit
(OnRe ONYC, Hastra PRIME, Huma PayFi), Kamino looping collateral, subsidized yieldcoins
(PYUSD, USDG, USDe), DEX secondary pools (Orca), and U.S. 3-Month T-Bills (^IRX) + SOL.
"""
from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"


def main():
    yc = pd.read_csv(DATA_DIR / "rwa_yield_charts.csv.gz")
    pt = pd.read_csv(DATA_DIR / "rwa_protocol_tvl_daily.csv")
    sc = pd.read_csv(DATA_DIR / "solana_yieldcoin_circ.csv")
    mc = pd.read_csv(DATA_DIR / "macro_benchmarks.csv")

    # Pivot key RWA / Yieldcoin APY, Base APY, Reward APY, and TVL series by (project, symbol)
    yc["key"] = yc["project"].str.replace("-", "_") + "__" + yc["symbol"]
    piv_apy = yc.pivot_table(index="date", columns="key", values="apy", aggfunc="first")
    piv_base = yc.pivot_table(index="date", columns="key", values="apy_base", aggfunc="first")
    piv_rew = yc.pivot_table(index="date", columns="key", values="apy_reward", aggfunc="first")
    piv_tvl = yc.pivot_table(index="date", columns="key", values="tvl_usd", aggfunc="first")

    # Clean unified panel indexed from earliest RWA yield observation or macro window
    dates = sorted(yc["date"].unique())
    df = pd.DataFrame({"date": dates}).set_index("date")

    # Add macro benchmarks (with SOL log returns & 30d rolling return)
    mc = mc.sort_values("date").drop_duplicates("date").set_index("date")
    mc["sol_ret_pct"] = 100.0 * np.log(mc["sol_close"] / mc["sol_close"].shift(1))
    mc["sol_ret_7d"] = 100.0 * np.log(mc["sol_close"] / mc["sol_close"].shift(7))
    mc["sol_ret_30d"] = 100.0 * np.log(mc["sol_close"] / mc["sol_close"].shift(30))
    df = df.join(mc[["tbill_3m_pct", "sgov_close", "shv_close", "sol_close", "sol_ret_pct", "sol_ret_7d", "sol_ret_30d", "sol_range_pct"]], how="left").ffill()

    # Map clean columns
    cols_map = {
        "onre__ONYC": "onyc",
        "kamino_lend__ONYC_coll": "onyc_coll",
        "blackrock_buidl__BUIDL": "buidl",
        "ondo_yield_assets__USDY": "usdy_sol",
        "ondo_yield_assets__USDY_Ethereum": "usdy_eth",
        "hastra__PRIME": "prime",
        "kamino_lend__PRIME_coll": "prime_coll",
        "kamino_lend__SYRUPUSDC_coll": "syrupusdc_coll",
        "orca_dex__SYRUPUSDC-USDC": "dex_syrup",
        "orca_dex__PYUSD-PRIME": "dex_prime",
        "orca_dex__USDG-USDC": "dex_usdg",
        "orca_dex__PYUSD-USDC": "dex_pyusd",
        "jupiter_lend__PYUSD": "jup_pyusd",
        "kamino_lend__PYUSD": "kam_pyusd",
        "kamino_lend__USDG": "kam_usdg",
        "jupiter_lend__USDG": "jup_usdg",
        "jupiter_lend__USDE": "jup_usde",
        "kamino_lend__PST_coll": "pst_coll",
        "kamino_lend__USDC_ref": "kam_usdc",
    }
    for src, nm in cols_map.items():
        if src in piv_tvl.columns:
            df[f"{nm}_tvl"] = piv_tvl[src]
        if src in piv_apy.columns:
            df[f"{nm}_apy"] = piv_apy[src]
        if src in piv_base.columns:
            df[f"{nm}_base"] = piv_base[src]
        if src in piv_rew.columns:
            df[f"{nm}_rew"] = piv_rew[src]

    # Add Protocol TVLs (Huma Solana PayFi, Maple, Kamino, Jupiter)
    sol_pt = pt[pt["chain"] == "Solana"].pivot_table(index="date", columns="slug", values="tvl_usd", aggfunc="first")
    for slug, nm in [("huma", "huma_sol_tvl"), ("ethena-usdtb", "usdtb_prot_tvl")]:
        if slug in sol_pt.columns:
            df[nm] = sol_pt[slug]

    # Add Solana Stablecoin / Yieldcoin Circulation
    piv_sc = sc.pivot_table(index="date", columns="symbol", values="circulating_usd", aggfunc="first")
    for sym in ["USDC", "PYUSD", "USDG", "USDe", "USDTB", "USDS", "USD1", "USDGO", "CASH"]:
        if sym in piv_sc.columns:
            df[f"sc_{sym.lower()}"] = piv_sc[sym]

    # Compute derived spreads & Kamino collateral utilization ratios
    df["onyc_spread_tbill"] = df["onyc_apy"] - df["tbill_3m_pct"]
    df["prime_spread_tbill"] = df["prime_apy"] - df["tbill_3m_pct"]
    df["buidl_spread_tbill"] = df["buidl_apy"] - df["tbill_3m_pct"]
    df["usdy_spread_tbill"] = df["usdy_sol_apy"] - df["tbill_3m_pct"]
    df["kam_usdc_spread_tbill"] = df["kam_usdc_apy"] - df["tbill_3m_pct"]

    df["onyc_loop_pct"] = 100.0 * df["onyc_coll_tvl"] / df["onyc_tvl"].replace(0, np.nan)
    df["prime_loop_pct"] = 100.0 * df["prime_coll_tvl"] / df["prime_tvl"].replace(0, np.nan)
    df["onyc_carry_net_kam"] = df["onyc_apy"] - df["kam_usdc_apy"]
    df["prime_carry_net_kam"] = df["prime_apy"] - df["kam_usdc_apy"]

    # Daily log growth rates (%) for key series
    for c in ["onyc_tvl", "onyc_coll_tvl", "prime_tvl", "prime_coll_tvl", "buidl_tvl", "usdy_sol_tvl",
              "syrupusdc_coll_tvl", "huma_sol_tvl", "sc_pyusd", "sc_usdg", "sc_usde", "sc_usdc", "dex_syrup_tvl", "dex_prime_tvl"]:
        if c in df.columns:
            df[f"dlog_{c}"] = 100.0 * np.log(df[c] / df[c].shift(1))

    df = df.reset_index()
    df.to_csv(DATA_DIR / "rwa_daily_panel.csv", index=False)
    print(f"Saved rwa_daily_panel.csv: {len(df)} days ({df['date'].min()}..{df['date'].max()})")


if __name__ == "__main__":
    main()
