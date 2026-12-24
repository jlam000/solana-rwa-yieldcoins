# Institutional Real-World Assets (RWAs) and Yieldcoins on Solana: Treasury Pass-Through, Collateral Looping, and Secondary Liquidity Premia

[![CI Tests](https://github.com/jlam000/solana-rwa-yieldcoins/actions/workflows/ci.yml/badge.svg)](https://github.com/jlam000/solana-rwa-yieldcoins/actions/workflows/ci.yml)

**Author:** Dr. Tsz Leung Lam (Independent Researcher, Hong Kong)  
**JEL Classification:** G12, G21, G23, E43  
**Data Sample:** `2023-11-18` to `2026-12-22` ($N = 1,131$ daily macro days; `$9.17B` across 9 dollar issuers; `264–329` daily RWA histories; `205` Kamino looping days; `15` secondary DEX pools)

## Key Empirical Findings

1. **Three-Tier Stack & Mercenary Subsidy Elasticity (H1):** Tokenized Treasuries (`BUIDL` \$249.56M, `USDY` \$7.44M Solana vs. \$1,271.47M Ethereum) earn `-31.7` / `-17.5 bps` vs. `^IRX` (`USDY std = 0.08%`), while pure-yield credit RWAs (`ONYC` `11.30%`, `+747.0 bps`; `PRIME` `6.49%`, `+266.3 bps`) outperform `Kamino USDC` (`std = 5.24%`). Crucially, `+1%` lagged token rewards trigger **+11.01% daily inflows into `Kamino USDG` ($t = +5.27, p = 1.39 \times 10^{-7}$)** with **zero aggregate `USDG`/`PYUSD` circulating supply growth (`p > 0.17`)**.
2. **Treasury Pass-Through & Cross-Chain Segmentation (H2):** `Ondo USDY` tracks `^IRX` at $R^2 = 0.836$ ($t = +11.02$) with identical APYs across Solana and Ethereum yet near-zero TVL flow sync (`r = 0.004, p = 0.289`), while `ONYC`/`PRIME` decouple ($t = -1.21 / -0.02$).
3. **Kamino Looping & Carry Threshold (`264d` Backtest) (H3):** **56.9% of `ONYC` (\$147.84M)**, **76.7% of `PRIME` (\$74.45M)**, and **10.6% of `Huma` (`PST` \$26.33M)** sit pledged on Kamino. Net of Kamino borrow wedges (`+150 bps`), `2x` looping cuts `PRIME` CAGR (`5.96%` vs. `6.70%` unlevered) whereas `ONYC` compounds from `11.96%` (`1x`) to `16.66%` (`2x`) and **`21.56%` (`3x`, `-0.13%` MaxDD)**.
4. **Crash Resilience & Secondary Liquidity (H4):** Across `36` severe crash days ($\mathrm{SOL} \le -5\%$), `ONYC` collateral trims only `-0.51%`, `PYUSD`/`USDG` clear near par (`$1.00003`/`$1.00022` on `$15.9M–$17.1M` Orca pools), and `Orca syrupUSDC-USDC` liquidity expands `+0.23%`.

## Quickstart

```bash
pip install -r requirements.txt
python run_all.py --skip-fetch
pytest -v
```
