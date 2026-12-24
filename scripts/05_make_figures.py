"""
Step 5 (Paper #10 / Option 2): Generate 4 publication-grade 300-DPI figures for
Solana Institutional RWAs, Tokenized Treasuries, and Yieldcoins.
"""
from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
TAB_DIR = DATA_DIR / "tables"
FIG_DIR = ROOT / "figures"

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["DejaVu Sans", "Arial"],
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.alpha": 0.22,
    "grid.linestyle": "--",
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "font.size": 9.5,
})


def make_fig1(df: pd.DataFrame) -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.7))

    # Panel A: RWA & Yieldcoin TVLs over time (BUIDL, ONYC, PRIME, Huma PayFi, Kamino ONYC/PRIME)
    sub = df[df["date"] >= "2025-11-01"].copy()
    dates = pd.to_datetime(sub["date"])
    for col, color, lbl, ls in [
        ("onyc_tvl", "#1d4ed8", "OnRe ONYC (Reinsurance, $259.5M)", "-"),
        ("buidl_tvl", "#0f172a", "BlackRock BUIDL (Treasury, $249.6M)", "-"),
        ("huma_sol_tvl", "#0d9488", "Huma Solana (PayFi RWA, $248.9M)", "--"),
        ("prime_tvl", "#7c3aed", "Hastra PRIME (Credit RWA, $107.9M)", "-"),
        ("onyc_coll_tvl", "#60a5fa", "Kamino ONYC Collateral ($147.8M)", ":"),
        ("prime_coll_tvl", "#c084fc", "Kamino PRIME Collateral ($74.5M)", ":"),
    ]:
        if col in sub.columns:
            ax1.plot(dates, sub[col] / 1e6, color=color, lw=1.7, ls=ls, label=lbl)
    ax1.set_ylabel("Solana TVL / Collateral ($M)", fontweight="bold")
    ax1.legend(loc="upper left", frameon=True, framealpha=0.92, fontsize=7.6)
    ax1.set_title("A. Institutional RWA & Kamino Collateral Scaling (2025–2026)", loc="left", fontweight="bold", fontsize=10.0)
    ax1.xaxis.set_major_locator(mdates.MonthLocator(interval=2))
    ax1.xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m"))

    # Panel B: Stacked Base vs Reward APY + Spread vs T-Bill across Classes
    t1 = pd.read_csv(TAB_DIR / "table1_rwa_taxonomy.csv")
    # Pick top 8 clean series
    keep = ["OnRe ONYC", "Hastra PRIME (Figure)", "Kamino USDG Vault", "Kamino PYUSD Vault",
            "Kamino USDC Ref", "Jupiter USDe Vault", "Jupiter PYUSD Vault", "Ondo USDY (Solana)", "BlackRock BUIDL"]
    t1 = t1[t1["instrument"].isin(keep)].copy()
    t1["order"] = t1["instrument"].map({k: i for i, k in enumerate(keep)})
    t1 = t1.sort_values("order")

    y = np.arange(len(t1))
    base = t1["mean_base_pct"].fillna(t1["mean_apy_pct"]).values
    rew = t1["mean_rew_pct"].fillna(0.0).values
    tbill_mean = float(df["tbill_3m_pct"].iloc[-260:].mean())

    ax2.barh(y, base, height=0.58, color="#1d4ed8", alpha=0.88, label="Organic Base APY (%)")
    ax2.barh(y, rew, left=base, height=0.58, color="#f59e0b", alpha=0.90, label="Token Incentive Reward (%)")
    ax2.axvline(tbill_mean, color="#dc2626", lw=1.6, ls="--", label=f"Recent 3M T-Bill Mean ({tbill_mean:.2f}%)")
    for i, tot in enumerate(base + rew):
        ax2.text(tot + 0.15, i, f"{tot:.2f}%", va="center", fontsize=7.8, fontweight="bold")
    ax2.set_yticks(y)
    ax2.set_yticklabels([n.replace(" (Figure)", "").replace(" Vault", "").replace(" (Solana)", "") for n in t1["instrument"]], fontsize=8.3)
    ax2.invert_yaxis()
    ax2.set_xlim(0, 13.5)
    ax2.set_xlabel("Mean Annualized Yield (%)", fontweight="bold")
    ax2.legend(loc="lower right", frameon=True, framealpha=0.92, fontsize=7.8)
    ax2.set_title("B. Base Cash Carry vs. Token Subsidy Overhang", loc="left", fontweight="bold", fontsize=10.0)

    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig1_rwa_taxonomy_yields.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def make_fig2(df: pd.DataFrame) -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.7))
    sub = df[df["date"] >= "2026-01-01"].copy()
    dates = pd.to_datetime(sub["date"])

    # Panel A: RWA APYs vs T-Bill & DeFi Kamino USDC
    ax1.plot(dates, sub["onyc_apy"], color="#1d4ed8", lw=1.8, label="OnRe ONYC (mean 11.30%, std 0.52%)")
    ax1.plot(dates, sub["prime_apy"], color="#7c3aed", lw=1.7, label="Hastra PRIME (mean 6.49%, std 0.74%)")
    ax1.plot(dates, sub["kam_usdc_apy"].rolling(14, min_periods=3).mean(), color="#0d9488", lw=1.4, ls="-.", alpha=0.85, label="Kamino USDC 14d MA (std 5.24%)")
    ax1.plot(dates, sub["buidl_apy"], color="#f59e0b", lw=1.4, label="BlackRock BUIDL (mean 3.51%)")
    ax1.plot(dates, sub["usdy_sol_apy"], color="#16a34a", lw=1.6, label="Ondo USDY (mean 3.61%, R2=0.84 vs TBill)")
    ax1.plot(dates, sub["tbill_3m_pct"], color="#0f172a", lw=1.6, ls="--", label="U.S. 3M T-Bill (^IRX)")
    ax1.set_ylabel("Annualized APY (%)", fontweight="bold")
    ax1.set_ylim(1.0, 16.0)
    ax1.legend(loc="upper right", frameon=True, framealpha=0.92, fontsize=7.5)
    ax1.set_title("A. Credit RWA Premia vs. Tokenized Treasury & DeFi Rates", loc="left", fontweight="bold", fontsize=10.0)
    ax1.xaxis.set_major_locator(mdates.MonthLocator(interval=2))
    ax1.xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m"))

    # Panel B: T-Bill Pass-Through Comparison (USDY R2=0.84 vs ONYC vs PRIME vs Kamino)
    t2 = pd.read_csv(TAB_DIR / "table2_tbill_passthrough.csv")
    tb = t2[t2["variable"] == "tbill_3m_pct"].copy()
    order = ["USDY_Sol_APY", "BUIDL_Sol_APY", "ONYC_Credit_APY", "PRIME_Credit_APY", "Kamino_USDC_APY"]
    tb["order"] = tb["model"].map({k: i for i, k in enumerate(order)})
    tb = tb.sort_values("order")

    x = np.arange(len(tb))
    colors = ["#16a34a", "#f59e0b", "#1d4ed8", "#7c3aed", "#0d9488"]
    ax2.bar(x, tb["coef"], width=0.52, color=colors, alpha=0.88, yerr=1.96 * tb["se"], capsize=4)
    ax2.axhline(1.0, color="#dc2626", lw=1.0, ls=":", label="Unit 1:1 Treasury Pass-Through")
    ax2.axhline(0.0, color="#0f172a", lw=0.9)
    for i, r in enumerate(tb.itertuples()):
        lbl_y = r.coef + 1.96 * r.se + 0.14 if r.coef >= 0 else r.coef - 1.96 * r.se - 0.35
        ax2.text(i, lbl_y, f"{r.coef:+.2f}\n(t={r.t:+.1f})", ha="center", fontsize=7.6, fontweight="bold")
    ax2.set_xticks(x)
    ax2.set_xticklabels(["Ondo\nUSDY", "BlackRock\nBUIDL", "OnRe\nONYC", "Hastra\nPRIME", "Kamino\nUSDC"], fontsize=8.4)
    ax2.set_ylabel("3M T-Bill Beta (95% HAC CI)", fontweight="bold")
    ax2.set_ylim(-2.2, 4.2)
    ax2.legend(loc="upper left", frameon=True, framealpha=0.92, fontsize=8.0)
    ax2.set_title("B. Sovereign Rate Beta: Treasury Tracking vs. DeFi Amplification", loc="left", fontweight="bold", fontsize=10.0)

    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig2_tbill_passthrough.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def make_fig3(df: pd.DataFrame) -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.7))
    sub = df.dropna(subset=["onyc_loop_pct", "prime_loop_pct"], how="all").copy()
    dates = pd.to_datetime(sub["date"])

    # Panel A: Looping Collateral Share (%) of Total Token TVL on Kamino
    ax1.plot(dates, sub["onyc_loop_pct"], color="#1d4ed8", lw=1.8, label="ONYC Pledged in Kamino (mean 56.9%)")
    ax1.plot(dates, sub["prime_loop_pct"], color="#7c3aed", lw=1.8, label="PRIME Pledged in Kamino (mean 76.7%)")
    ax1.set_ylabel("Fraction Pledged as Kamino Collateral (%)", fontweight="bold")
    ax1.set_ylim(25, 102)
    ax1.legend(loc="lower left", frameon=True, framealpha=0.92, fontsize=8.2)
    ax1.set_title("A. Structural DeFi Collateralization Share (Kamino Loops)", loc="left", fontweight="bold", fontsize=10.0)
    ax1.xaxis.set_major_locator(mdates.MonthLocator(interval=1))
    ax1.xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m"))

    # Panel B: Net Unhedged Carry Spread (RWA Base APY - Kamino USDC Borrow Ref)
    csub = sub.dropna(subset=["onyc_carry_net_kam", "prime_carry_net_kam"]).copy()
    cdates = pd.to_datetime(csub["date"])
    ax2.plot(cdates, csub["onyc_carry_net_kam"].rolling(7, min_periods=1).mean(), color="#1d4ed8", lw=1.8, label="ONYC minus Kamino USDC Yield (7d MA)")
    ax2.plot(cdates, csub["prime_carry_net_kam"].rolling(7, min_periods=1).mean(), color="#7c3aed", lw=1.8, label="PRIME minus Kamino USDC Yield (7d MA)")
    ax2.axhline(0.0, color="#dc2626", lw=1.0, ls="--", label="Zero Net Carry Arbitrage Boundary")
    ax2.fill_between(cdates, 0, csub["onyc_carry_net_kam"].rolling(7, min_periods=1).mean(), alpha=0.14, color="#1d4ed8")
    ax2.set_ylabel("Gross Carry Spread Over DeFi USDC (%)", fontweight="bold")
    ax2.legend(loc="lower left", frameon=True, framealpha=0.92, fontsize=8.0)
    ax2.set_title("B. RWA Looping Carry Buffer vs. Kamino Borrowing Benchmark", loc="left", fontweight="bold", fontsize=10.0)
    ax2.xaxis.set_major_locator(mdates.MonthLocator(interval=1))
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m"))

    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig3_kamino_looping_carry.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def make_fig4() -> None:
    t4 = pd.read_csv(TAB_DIR / "table4_stress_resilience.csv")
    dex = pd.read_csv(DATA_DIR / "rwa_dex_secondary_pools.csv")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.7))

    # Panel A: Crash Day (SOL <= -5%) vs Normal vs Rally % Changes across Instruments
    order = ["Crash Days (SOL <= -5%)", "Normal Days", "Rally Days (SOL >= +5%)"]
    t4["order"] = t4["regime"].map({k: i for i, k in enumerate(order)})
    t4 = t4.sort_values("order")
    x = np.arange(len(t4))
    w = 0.19
    cols = [
        ("dlog_onyc_coll_tvl_w", "#1d4ed8", "ONYC Kamino Coll (%)"),
        ("dlog_buidl_tvl", "#f59e0b", "BlackRock BUIDL TVL (%)"),
        ("dlog_sc_pyusd", "#0d9488", "PYUSD Supply (%)"),
        ("dlog_dex_syrup_tvl", "#dc2626", "Orca syrupUSDC LP (%)"),
    ]
    for i, (col, c, lbl) in enumerate(cols):
        ax1.bar(x + (i - 1.5) * w, t4[col], width=w, color=c, alpha=0.88, label=lbl)
    ax1.axhline(0.0, color="#0f172a", lw=0.9)
    ax1.set_xticks(x)
    ax1.set_xticklabels(["Crash Days\n(SOL <= -5%\nn=36)", "Normal Days\n(|SOL| < 5%\nn=494)", "Rally Days\n(SOL >= +5%\nn=40)"], fontsize=8.4)
    ax1.set_ylabel("Mean Winsorized Daily Log Change (%)", fontweight="bold")
    ax1.legend(loc="lower left", frameon=True, framealpha=0.92, fontsize=7.6)
    ax1.set_title("A. Crisis Flow Resilience: RWA Credit vs. DEX Liquidity", loc="left", fontweight="bold", fontsize=10.0)

    # Panel B: Live Secondary Orca/Raydium Pool Liquidity ($M) & USD Peg Status
    top_pools = dex[dex["pair"].isin(["USDG/USDC", "PYUSD/USDC", "USD1/USDC", "PRIME/PYUSD", "syrupUSDC/USDC", "USDY/USDC"])].copy()
    top_pools = top_pools.sort_values("liq_usd", ascending=True)
    y = np.arange(len(top_pools))
    ax2.barh(y, top_pools["liq_usd"] / 1e6, height=0.55, color="#0d9488", alpha=0.86, label="Pool Liquidity ($M)")
    ax2.barh(y - 0.18, top_pools["vol_24h"] / 1e6, height=0.28, color="#1d4ed8", alpha=0.85, label="24H Swap Volume ($M)")
    for idx, r in enumerate(top_pools.itertuples()):
        ax2.text(r.liq_usd / 1e6 + 0.35, idx, f"USD {r.liq_usd/1e6:.2f}M (px USD {r.price_usd:.4f})", va="center", fontsize=7.6)
    ax2.set_yticks(y)
    ax2.set_yticklabels(top_pools["pair"], fontsize=8.6, fontweight="bold")
    ax2.set_xlim(0, 26.5)
    ax2.set_xlabel("Solana Secondary DEX Liquidity / Volume ($M)", fontweight="bold")
    ax2.legend(loc="lower right", frameon=True, framealpha=0.92, fontsize=8.0)
    ax2.set_title("B. Secondary Pool Depth & Peg / Accumulating NAV Pricing", loc="left", fontweight="bold", fontsize=10.0)

    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig4_stress_and_dex_depth.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def make_fig5() -> None:
    t6_p = TAB_DIR / "table6_subsidy_elasticity.csv"
    curves_p = DATA_DIR / "rwa_looping_curves.csv"
    if not (t6_p.exists() and curves_p.exists()):
        return
    t6 = pd.read_csv(t6_p)
    eq = pd.read_csv(curves_p, index_col=0, parse_dates=True)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.7))

    # Panel A: Mercenary Vault Churn vs Net Circulating Supply Growth (PYUSD & USDG)
    keep = [
        "Kamino PYUSD Vault Growth (%)",
        "Solana PYUSD Net Supply Growth (%)",
        "Kamino USDG Vault Growth (%)",
        "Solana USDG Net Supply Growth (%)",
    ]
    sub = t6.set_index("model").loc[keep].reset_index()
    short_lbl = ["Kamino PYUSD\nVault TVL", "Solana PYUSD\nNet Supply", "Kamino USDG\nVault TVL", "Solana USDG\nNet Supply"]
    clrs = ["#1d4ed8", "#94a3b8", "#0d9488", "#cbd5e1"]
    x = np.arange(len(sub))
    bars = ax1.bar(x, sub["beta_reward"], yerr=1.96 * sub["hac_se"], capsize=4, width=0.52, color=clrs, alpha=0.90)
    for b, r in zip(bars, sub.itertuples()):
        y_pos = r.beta_reward + (1.96 * r.hac_se + 0.55 if r.beta_reward >= 0 else -1.96 * r.hac_se - 1.3)
        sig = "***" if r.p_val < 0.01 else "ns"
        ax1.text(b.get_x() + b.get_width() / 2, y_pos, f"{r.beta_reward:+.2f}{sig}", ha="center", fontsize=8.0, fontweight="bold")
    ax1.axhline(0.0, color="#0f172a", lw=0.9)
    ax1.set_xticks(x)
    ax1.set_xticklabels(short_lbl, fontsize=8.2)
    ax1.set_ylim(-10.5, 17.5)
    ax1.set_ylabel("Daily Flow Beta per +1% Reward APY", fontweight="bold")
    ax1.set_title("A. Subsidy Elasticity: Vault Chasing vs. Net Supply", loc="left", fontweight="bold", fontsize=10.0)

    # Panel B: Recursive Kamino Looping vs Unlevered 264d Cumulative Accrual
    plot_specs = [
        ("Kamino Recursive Loop 3x (OnRe ONYC)", "3x Loop OnRe ONYC (+21.6% CAGR)", "#dc2626", "-"),
        ("Kamino Recursive Loop 2x (OnRe ONYC)", "2x Loop OnRe ONYC (+16.7% CAGR)", "#ea580c", "--"),
        ("Unlevered Credit RWA 1x (OnRe ONYC)", "1x Unlevered ONYC (+12.0% CAGR)", "#1d4ed8", "-"),
        ("Unlevered Credit RWA 1x (Hastra PRIME)", "1x Unlevered PRIME (+6.7% CAGR)", "#0d9488", "-"),
        ("Kamino Recursive Loop 2x (Hastra PRIME)", "2x Loop PRIME (+6.0% CAGR, net < 1x)", "#7c3aed", ":"),
        ("Tokenized Treasury 1x (Ondo USDY)", "1x Tokenized USDY (+3.7% CAGR)", "#475569", "-."),
    ]
    for col, lbl, clr, ls in plot_specs:
        if col in eq.columns:
            ax2.plot(eq.index, (eq[col] - 1.0) * 100.0, color=clr, ls=ls, lw=1.55, label=lbl)
    ax2.set_ylabel("Cumulative Net Strategy Return (%)", fontweight="bold")
    ax2.set_title("B. Recursive Kamino Looping vs. Unlevered Carry (264d)", loc="left", fontweight="bold", fontsize=10.0)
    ax2.legend(loc="upper left", frameon=True, framealpha=0.92, fontsize=7.5)
    ax2.xaxis.set_major_locator(mdates.MonthLocator(interval=2))
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%b %y"))

    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig5_deepened_subsidy_loop_stack.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def main():
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(DATA_DIR / "rwa_daily_panel.csv")
    make_fig1(df)
    make_fig2(df)
    make_fig3(df)
    make_fig4()
    make_fig5()
    print("Generated 5 Paper #10 figures at 300 DPI.")


if __name__ == "__main__":
    main()
