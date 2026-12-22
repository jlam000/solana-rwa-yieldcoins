# Institutional Real-World Assets (RWAs) and Yieldcoins on Solana: Treasury Pass-Through, Collateral Looping, and Secondary Liquidity Premia

[![CI Tests](https://github.com/jlam000/solana-rwa-yieldcoins/actions/workflows/ci.yml/badge.svg)](https://github.com/jlam000/solana-rwa-yieldcoins/actions/workflows/ci.yml)

**Author:** Dr. Tsz Leung Lam (Independent Researcher, Hong Kong)  
**JEL Classification:** G12, G21, G23, E43  
**Data Sample:** `2023-11-18` to `2026-12-22` ($N = 1,131$ daily macro days; `264–329` daily RWA histories; `205` Kamino looping days; `15` secondary DEX pools)

## Key Empirical Findings

1. **Three-Tier Institutional Dollar Structure (H1):** Tokenized U.S. Treasuries (`BlackRock BUIDL` \$249.56M, `Ondo USDY` \$7.44M Solana) trade **-31.7 bps** and **-17.5 bps** below 3-month T-Bills with minimal volatility (`USDY std = 0.08%`). Structured credit/reinsurance RWAs (`OnRe ONYC` \$259.49M @ `11.30%`, `Hastra PRIME` \$107.90M @ `6.49%`) deliver **+747.0 bps** and **+266.3 bps** spreads over T-Bills at 7–10x lower volatility than `Kamino USDC` (`std = 5.24%`), whereas `Kamino PYUSD` (`7.39%`) derives **47.4%** of yield from token rewards (`+3.50%`).
2. **Treasury Pass-Through vs. Credit Decoupling (H2):** `Ondo USDY` tracks U.S. 3-month T-Bills (`^IRX`) at $R^2 = 0.836$ ($t = +11.02$), while `ONYC` and `PRIME` decouple from daily Fed rate movements ($t = -1.21$ and $-0.02$).
3. **Kamino Collateral Looping Dominates RWA Demand (H3):** **56.9% of `ONYC` (\$147.84M)** and **76.7% of `PRIME` (\$74.45M)** sit pledged as collateral inside Kamino Lend, with lagged net carry spread predicting next-day `ONYC` collateral expansion ($\beta = +0.1245$, $t = +1.94$, $p = 0.052$).
4. **Crash Resilience & Secondary Liquidity (H4):** Across `36` severe crash days ($\mathrm{SOL} \le -5\%$), `ONYC` collateral trims only `-0.51%`, `PYUSD`/`USDG` circulate near-par (`$1.00003`/`$1.00022` on `$15.9M–$17.1M` Orca pools), and `Orca syrupUSDC-USDC` liquidity grows `+0.23%`.

## Quickstart

```bash
pip install -r requirements.txt
python run_all.py --skip-fetch
pytest -v
```
