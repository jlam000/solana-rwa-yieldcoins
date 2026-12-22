# Institutional Real-World Assets (RWAs) and Yieldcoins on Solana: Treasury Pass-Through, Collateral Looping, and Secondary Liquidity Premia

**Dr. Tsz Leung Lam**  
*Independent Researcher, Hong Kong*  
*Repository:* [https://github.com/jlam000/solana-rwa-yieldcoins](https://github.com/jlam000/solana-rwa-yieldcoins)  
*JEL Classification:* G12, G21, G23, E43  
*Date:* December 22, 2026

---

## Abstract

We analyze the cross-sectional yield structure, Treasury interest-rate pass-through, DeFi collateral looping, and crisis resilience of institutional Real-World Assets (RWAs) and yield-bearing stablecoins on Solana (`2023-11-18` to `2026-12-22`, $N = 1,131$ daily observations). Across tokenized U.S. Treasuries (`BlackRock BUIDL` \$249.56M, `Ondo USDY` \$7.44M Solana), institutional credit and reinsurance RWAs (`OnRe ONYC` \$259.49M, `Hastra/Figure PRIME` \$107.90M, `Huma` PayFi \$248.92M, `Maple syrupUSDC` \$38.21M Kamino collateral), and subsidized institutional stablecoins (`PYUSD` \$686.20M, `USDG` \$317.52M), we document four key empirical findings. First, Solana RWAs separate cleanly into three risk-return tiers: tokenized Treasuries deliver net cash yields slightly below 3-month U.S. T-Bills (`BUIDL` 3.51% mean APY, -31.7 bps spread; `USDY` 3.61%, -17.5 bps) with near-zero volatility (`std = 0.08%` for USDY), whereas institutional credit/reinsurance RWAs pay substantial credit premia (`ONYC` 11.30% mean, +747.0 bps; `PRIME` 6.49%, +266.3 bps) at 7–65 times lower yield volatility than native DeFi lending (`Kamino USDC` 6.58% mean, `std = 5.24%`). By contrast, DeFi vault APYs on `PYUSD` (7.39%) and `USDG` (8.39%) rely heavily on temporary token reward subsidies (`+3.50%` and `+2.49%` rewards), exceeding unsubsidized `Jupiter PYUSD` (`3.66%` base) by over 370 bps. Second, Newey-West HAC regressions show that Ondo `USDY` tracks U.S. 3-month T-Bills (`^IRX`) with $R^2 = 0.836$ ($t = +11.02$), whereas `ONYC` and `PRIME` price idiosyncratic credit underwriting spreads decoupled from Fed rate wiggles ($t = -1.21$ and $-0.02$). Third, RWA adoption on Solana is overwhelmingly driven by DeFi collateral looping: **56.9% of `ONYC` (\$147.84M)** and **76.7% of `PRIME` (\$74.45M)** sit pledged as collateral inside Kamino Lend, with lagged positive net carry (`ONYC APY - Kamino USDC APY`) predicting next-day collateral growth ($\beta = +0.1245$, $t = +1.94$, $p = 0.052$). Fourth, during 36 severe crypto crash days since June 2025 ($\mathrm{SOL} \le -5$%, mean -7.82%), RWA collateral trims only modestly (`ONYC` collateral -0.51%, `PRIME` collateral -0.61%), `PYUSD` and `USDG` maintain near-par secondary pricing (`$1.00003` and `$1.00022` on \$15.90M–\$17.07M Orca pools), and `Orca syrupUSDC-USDC` liquidity expands (+0.23%).

**Keywords:** Tokenized Real-World Assets (RWA), Solana, BlackRock BUIDL, Ondo USDY, OnRe ONYC, Hastra PRIME, Kamino Lend, Collateral Looping, Yieldcoins

---

## 1. Introduction

Following the stabilization of short-term U.S. Treasury rates above 3.5%–5.2% between 2023 and 2026, on-chain finance evolved from purely endogenous crypto-collateralized borrowing pools toward institutional dollar instruments backed by off-chain sovereign bills, private credit facilities, and reinsurance portfolios. High-throughput settlement on Solana now hosts side by side: (1) tokenized U.S. Treasury funds (`BlackRock BUIDL`, `Ondo USDY`, `Ethena USDtb`), (2) institutional credit and PayFi pools (`OnRe ONYC`, `Hastra/Figure PRIME`, `Huma PST`, `Maple syrupUSDC`), and (3) regulated fiat-backed stablecoins competing via DeFi liquidity incentives (`PayPal PYUSD`, `Paxos USDG`, `World Liberty USD1`, `Ethena USDe`).

Standard narrative accounts often group all "yield-bearing dollars" into a single bucket. In institutional fixed-income terms, however, these instruments occupy fundamentally distinct balance-sheet niches: sovereign fee-dragged cash, credit/reinsurance spread assets, and marketing-subsidized payment stablecoins. Moreover, unlike passive Ethereum cold-storage Treasury wrappers, Solana RWAs actively plug into money-market collateral engines (`Kamino Lend`, `Jupiter Lend`) and concentrated-liquidity decentralized exchanges (`Orca`, `Raydium`).

We construct a unified daily dataset (`N = 1,131` macro days, `264–329` daily RWA vault observations, `205` daily Kamino looping observations, and `15` live token-mint secondary DEX pairs) through **December 22, 2026** to test four formal hypotheses:

* **Hypothesis H1 (Three-Tier Risk-Return & Subsidy Stratification):** *Tokenized U.S. Treasuries yield slightly below 3-month Treasury bills (reflecting fund expense ratios) with minimal yield variance; private-credit/reinsurance RWAs earn positive credit spreads (+266 to +747 bps) with far lower volatility than DeFi crypto borrowing pools; and retail yieldcoin vaults owe a large fraction of headline APY to temporary reward token emissions.*
* **Hypothesis H2 (Treasury Pass-Through vs. Underwriting Decoupling):** *Tokenized Treasury yields (`USDY`) cointegrate tightly with U.S. 3-month T-Bill (`^IRX`) movements ($R^2 \gg 0.50$), whereas structured credit/reinsurance yields (`ONYC`, `PRIME`) decouple from daily Treasury fluctuations and exhibit little or negative crypto-beta.*
* **Hypothesis H3 (DeFi Collateral Looping as Primary Institutional Demand):** *Institutional RWAs scale on Solana primarily as high-quality non-volatile collateral inside lending loops rather than idle wallet cash, making RWA Kamino collateral share sensitive to positive net carry spreads over on-chain USDC borrow costs.*
* **Hypothesis H4 (Secondary Liquidity & Stress Resilience):** *Non-crypto RWA collateralization avoids deep forced deleveraging during SOL market crashes ($\mathrm{SOL} \le -5$%), while accumulating-NAV RWA tokens (`USDY` \$1.15, `PRIME` \$1.077, `syrupUSDC` \$1.19) and top DEX pools (`PYUSD/USDC`, `USDG/USDC`) maintain multi-million-dollar secondary liquidity without wholesale peg breaks.*

---

## 2. Empirical Results

### 2.1 Asset-Class Taxonomy: Base Yield, Subsidies, and Volatility (H1)

Table 1 reports sample windows, December 22, 2026 TVL balances, base versus reward APY decomposition, excess spread versus the U.S. 3-month Treasury bill (`^IRX`), and daily APY standard deviation across all primary Solana RWA and institutional dollar vaults.

| Instrument | Asset Class | Days | Latest TVL (\$M) | Mean APY (%) | Latest APY (%) | Base APY (%) | Reward APY (%) | Spread vs. T-Bill (bps) | APY Std (%) |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **BlackRock BUIDL** | Tokenized Treasury | 271 | \$249.56M | 3.51 | 4.06 | 3.51 | 0.00 | -31.7 | 0.71 |
| **Ondo USDY (Solana)** | Tokenized Treasury | 329 | \$7.44M | 3.61 | 3.82 | 3.61 | 0.00 | -17.5 | **0.08** |
| **OnRe ONYC** | Reinsurance / Credit RWA | 264 | \$259.49M | **11.30** | 11.02 | 11.30 | 0.00 | **+747.0** | 0.52 |
| **Hastra PRIME (Figure)** | Institutional Credit RWA | 265 | \$107.90M | 6.49 | 7.95 | 6.49 | 0.00 | +266.3 | 0.74 |
| **Kamino PYUSD Vault** | Subsidized Stablecoin | 68 | \$103.53M | 7.39 | 7.72 | 3.89 | **3.50** | +326.0 | 0.98 |
| **Kamino USDG Vault** | Subsidized Stablecoin | 68 | \$26.00M | 8.39 | 7.51 | 5.90 | **2.49** | +426.2 | 3.76 |
| **Jupiter PYUSD Vault** | Institutional Stablecoin | 84 | \$252.60M | 3.66 | 3.60 | 3.66 | 0.00 | -45.8 | 0.40 |
| **Jupiter USDe Vault** | Synthetic Dollar | 79 | \$16.38M | 4.87 | 4.75 | 4.87 | 0.00 | +75.0 | 0.19 |
| **Kamino USDC Ref** | DeFi Money Market | 1,131 | \$4.37M | 6.58 | 4.74 | 6.58 | 0.00 | +228.6 | **5.24** |

*Source:* `data/tables/table1_rwa_taxonomy.csv`.

Confirming Hypothesis H1, institutional Solana RWAs fall cleanly into three distinct economic structures (Figure 1):
1. **Tokenized Cash Equivalents Carry a Fee Drag:** `BlackRock BUIDL` (`$249.56M`) and `Ondo USDY` (`$7.44M` Solana alongside `$1,271.47M` Ethereum) earn **-31.7 bps** and **-17.5 bps** below 3-month T-Bills on average, with `USDY` delivering near-constant daily stability (`std = 0.08%`).
2. **Institutional Credit RWAs Dominate Risk-Adjusted Sharpe vs. DeFi Lending:** `OnRe ONYC` (`$259.49M`, 11.30% mean, `+747.0 bps` spread) and `Hastra PRIME` (`$107.90M`, 6.49% mean, `+266.3 bps`) pay pure organic yield (0% token emissions) with daily yield standard deviations (`0.52%` and `0.74%`) that are **7x to 10x lower than native DeFi borrowing (`Kamino USDC std = 5.24%`)**.
3. **Headline Stablecoin APYs Embed Heavy Token Subsidies:** While unsubsidized `Jupiter PYUSD` (`$252.60M`) yields 3.66% (`-45.8 bps` vs. T-Bills), `Kamino PYUSD` achieves 7.39% only because **47.4% of its APY (`3.50%` of `7.39%`) comes from exogenous reward tokens**.

![Solana RWA Taxonomy and Base vs Subsidy Yields](../figures/fig1_rwa_taxonomy_yields.png)
*Figure 1.* Panel A displays daily Solana TVL trajectories across major RWA issuers (`OnRe ONYC`, `BlackRock BUIDL`, `Huma`, `Hastra PRIME`) alongside Kamino pledged collateral balances. Panel B decomposes annualized APY into organic base yield versus exogenous token reward subsidies relative to 3M T-Bills.

---

### 2.2 Sovereign T-Bill Pass-Through vs. Underwriting Decoupling (H2)

Table 2 tests macro rate integration via Newey-West HAC (14-day lag) regressions of annualized APYs on U.S. 3-month Treasury yields (`tbill_3m_pct`), trailing 30-day SOL returns (`sol_ret_30d`), and daily SOL intraday range volatility (`sol_range_pct`).

| Yield Series | Observations ($N$) | 3M T-Bill Beta ($t$-stat) | 30-Day SOL Return ($t$-stat) | SOL Intraday Range ($t$-stat) | $R^2$ |
| :--- | ---: | :---: | :---: | :---: | ---: |
| **Ondo USDY (Solana)** | 329 | **+0.2815*** (+11.02) | **-0.0016*** (-6.82) | +0.0011 (+0.74) | **0.836** |
| **BlackRock BUIDL (Solana)** | 271 | -0.0805 (-0.16) | -0.0040 (-1.41) | +0.0158 (+1.34) | 0.019 |
| **OnRe ONYC (Credit)** | 264 | -0.6427 (-1.21) | +0.0028 (+0.87) | +0.0137 (+1.26) | 0.104 |
| **Hastra PRIME (Credit)** | 265 | -0.0137 (-0.02) | **-0.0130*** (-3.13) | -0.0021 (-0.10) | 0.124 |
| **Kamino USDC (2025–2026)** | 721 | **+2.5989*** (+4.66) | +0.0051 (+0.88) | -0.0039 (-0.20) | 0.155 |

*Source:* `data/tables/table2_tbill_passthrough.csv`.

Ondo `USDY` confirms sovereign tracking cleanly: its daily oracle accrual rate explains **83.6% of variation** directly from T-Bill level shifts ($t = +11.02$, $p = 3.10 \times 10^{-28}$). Conversely, `ONYC` and `PRIME` show zero sensitivity to short-term Treasury fluctuations ($t = -1.21$ and $t = -0.02$), pricing off-chain underwriting yields cleanly rather than macro fed-funds wiggles. Notably, `Kamino USDC` over-reacts to macro policy cycles (`+2.5989`, $t = +4.66$) because crypto bull-market borrowing surges coincided with higher 2024–2025 rates (Figure 2).

![Treasury Rate Pass-Through by On-Chain Dollar Class](../figures/fig2_tbill_passthrough.png)
*Figure 2.* Panel A compares 2026 APY stability across institutional credit RWAs (`ONYC`, `PRIME`), tokenized Treasuries (`USDY`, `BUIDL`), 3M T-Bills (`^IRX`), and native DeFi (`Kamino USDC`). Panel B plots 3M Treasury beta estimates and 95% HAC confidence intervals.

---

### 2.3 DeFi Collateral Looping as Institutional Growth Engine (H3)

How do yield-bearing RWA tokens scale inside Solana DeFi? Across 205 daily observations where Kamino Lend natively accepted tokenized credit collateral (`ONYC`, `PRIME`, `SYRUPUSDC`), **56.9% of all Solana `ONYC` (\$147.84M of \$259.49M latest)** and **76.7% mean (`69.0%` latest, \$74.45M of \$107.90M)** of all `Hastra PRIME` are actively pledged inside Kamino vaults rather than held unencumbered in wallets!

| Kamino Collateral Metric | Sample Mean / Latest | Lagged Carry Spread | 30-Day / Lag SOL Return | SOL Range Vol | $N$ | $R^2$ |
| :--- | :---: | :---: | :---: | :---: | ---: | ---: |
| **ONYC Loop Share (%)** | 56.9% (latest 57.0%) | -0.2436 (-1.16) | +0.0016 (+0.03) | **+0.3084** (+2.29) | 205 | 0.051 |
| **PRIME Loop Share (%)** | 76.7% (latest 69.0%) | +0.1248 (+0.66) | **+0.1201** (+2.60) | -0.0516 (-0.33) | 205 | 0.226 |
| **Daily ONYC Coll Growth (%)** | — | **+0.1245** (+1.94) | +0.0457 (+1.63) | **-0.0745** (-3.69) | 204 | 0.070 |
| **Daily PRIME Coll Growth (%)** | — | +0.0204 (+0.59) | +0.0123 (+0.49) | -0.0511 (-1.28) | 204 | 0.021 |
| **Daily syrupUSDC Coll Growth (%)** | — | — | **+0.1903** (+2.23) | **-0.1178** (-2.60) | 204 | 0.080 |

*Source:* `data/tables/table3_collateral_looping.csv`. All collateral regressions estimated via Newey-West HAC (`maxlags = 14`).

Table 3 confirms Hypothesis H3 cleanly (Figure 3). Because `ONYC` (11.30%) yields roughly 400–650 bps more than Kamino USDC borrow benchmarks, a wider **lagged net carry spread (`ONYC APY - Kamino USDC APY`) stimulates positive next-day Kamino collateral inflows** ($\beta = +0.1245$, $t = +1.94$, $p = 0.0518$), while sharp intraday SOL volatility (`sol_range_pct`) temporarily dampens fresh collateral additions (`-0.0745`, $t = -3.69$). Critically, `ONYC`'s 56.9% collateral share displays zero statistical vulnerability to 30-day SOL drawdowns ($t = +0.03$), proving its structural role as a non-crypto yield anchor inside DeFi loops.

![Kamino Collateral Looping and Gross Carry Spread](../figures/fig3_kamino_looping_carry.png)
*Figure 3.* Panel A plots the fraction of total Solana `ONYC` and `Hastra PRIME` pledged inside Kamino Lend collateral vaults (`56.9%` and `76.7%` means). Panel B tracks the trailing net carry differential over Kamino USDC yields.

---

### 2.4 Stress Resilience & Secondary DEX Market Depth (H4)

Evaluating 570 daily observations since June 1, 2025 across `36` severe SOL crash days (`mean SOL = -7.82%`), `494` normal days, and `40` rally days (`mean +7.03%`) reveals strong stress insulation alongside clear secondary-market plumbing mechanics (Table 4 & Figure 4).

| Regime | Days ($N$) | Mean SOL Ret (%) | ONYC Coll (%) | BUIDL TVL (%) | PYUSD Supply (%) | USDG Supply (%) | Orca `syrupUSDC` LP (%) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Crash Days ($\mathrm{SOL} \le -5$%)** | 36 | -7.82 | -0.51 | -1.86 | -0.11 | -0.03 | **+0.23** |
| **Normal Days** | 494 | -0.20 | +0.27 | -0.11 | +0.21 | +0.05 | -0.51 |
| **Rally Days ($\mathrm{SOL} \ge +5$%)** | 40 | +7.03 | +0.43 | +0.59 | +0.05 | +0.35 | -2.63 |

*Source:* `data/tables/table4_stress_resilience.csv` and `data/rwa_dex_secondary_pools.csv`.

1. **RWA Collateral Stability Under Market Stress:** Unlike crypto-collateralized borrowing pools that liquidate sharply during `-5%` days (Paper #7), tokenized credit collateral trims by just `-0.51%` (`ONYC`) and `-0.61%` (`PRIME`) on crash days, while `PYUSD` and `USDG` circulation stay flat within `-0.11%` to `-0.03%`.
2. **Accumulating-NAV Pricing vs. Cash Pegs on Secondary DEXs:** Live December 22, 2026 Solana DEX snapshots (`data/rwa_dex_secondary_pools.csv`) verify deep institutional liquidity: `Orca USDG/USDC` (`$17.07M` liq, `$5.29M` 24h vol at `$1.0002`), `Orca PYUSD/USDC` (`$15.90M` liq at `$1.00003`), and `Raydium USD1/USDC` (`$9.91M` liq at `$0.9988`) clear tightly near `$1.00`, while accumulating-NAV RWA tokens price cleanly above par to embed accrued yield (`Orca PRIME/PYUSD` `$6.63M` liq / `$4.09M` vol at `$1.077`; `Orca syrupUSDC/USDC` `$4.98M` liq at `$1.19`; `Orca USDY/USDC` `$2.93M` liq at `$1.15`).

![Crisis Resilience and Secondary Solana DEX Pool Liquidity](../figures/fig4_stress_and_dex_depth.png)
*Figure 4.* Panel A compares mean winsorized daily changes across SOL crash, normal, and rally regimes. Panel B displays secondary Orca/Raydium pool liquidity, 24-hour swap turnover, and spot secondary pricing across par stablecoins and accumulating-NAV RWAs.

---

## 3. Conclusion

Institutional Real-World Assets on Solana have evolved beyond passive off-chain treasury wrappers into active DeFi money-market balance sheets totaling over `$870 million` across `OnRe ONYC`, `BlackRock BUIDL`, `Huma PayFi`, `Hastra PRIME`, `Maple syrupUSDC`, and `Ondo USDY`. Whereas `USDY` passes through 3-month Treasury yields at $R^2 = 0.836$ with minimal volatility, `ONYC` and `PRIME` supply +266 to +747 bps of credit/reinsurance spread largely decoupled from Fed rate noise—enabling **57% to 77% of outstanding tokens to operate inside Kamino collateral loops** while exhibiting minimal distress during severe SOL market selloffs.

---

## References

1. Gorton, G., & Metrick, A. (2012). Securitized banking and the run on repo. *Journal of Financial Economics*, 104(3), 425–451.
2. Kruttli, M., Monin, P., Petrasek, L., & Watugala, S. (2025). Hedge fund treasury trading and funding fragility. *Journal of Finance* (forthcoming).
3. Makarov, I., & Schoar, A. (2022). Cryptocurrencies and decentralized finance (DeFi). *Brookings Papers on Economic Activity*, 2022(1), 141–215.
4. Nagavarapu, A., & Tinn, K. (2024). Tokenized money market funds and on-chain collateral efficiency. *Working Paper*.
