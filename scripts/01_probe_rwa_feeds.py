"""
Step 1 (Option 2 / Paper #10): Probe live & historical feeds for Solana Tokenized RWAs,
On-Chain Treasuries, Institutional Credit Funds, and Yield-Bearing Stablecoins:
  - DeFiLlama Stablecoins & RWA Protocols (USDY, OUSG, syrupUSDC, BUIDL, ONYC, PRIME, USDe, USDG, USD1, PYUSD)
  - DeFiLlama Yields API (Solana RWA / private-credit / Treasury vault APY & TVL histories)
  - DexScreener Secondary DEX Pools on Solana (secondary price vs $1.00 / underlying NAV & pool liquidity)
  - Yahoo Finance TradFi Benchmarks (^IRX 3M T-Bill, SGOV / SHV Treasury ETF NAVs)
"""
from __future__ import annotations

import requests

SESS = requests.Session()
SESS.headers.update({"User-Agent": "SolanaRWAResearch/1.0", "Accept": "application/json"})


def main():
    print("=== 1. DeFiLlama Solana RWA / Treasury / Credit Protocols ===")
    prots = SESS.get("https://api.llama.fi/protocols", timeout=20).json()
    sol_rwa = []
    for p in prots:
        cats = (p.get("category") or "").lower()
        chains = p.get("chains") or []
        name = p.get("name", "")
        slug = p.get("slug", "")
        if "Solana" in chains and ("rwa" in cats or any(k in slug for k in ["ondo", "maple", "securitize", "buidl", "figure", "onre", "superstate", "hashnote", "etherfuse", "wisdomtree", "back"])):
            ctv = (p.get("chainTvls") or {}).get("Solana", 0.0) or 0.0
            sol_rwa.append((ctv, slug, name, p.get("category"), p.get("tvl")))
    sol_rwa.sort(reverse=True)
    for ctv, slug, name, cat, tot in sol_rwa[:25]:
        print(f"  {slug:28s} | {cat:16s} | SolanaTVL=${ctv/1e6:8.2f}M | Total=${(tot or 0)/1e6:8.2f}M | {name}")

    print("\n=== 2. DeFiLlama Yields Pools on Solana (RWA / Yieldcoin / Credit) ===")
    pools = SESS.get("https://yields.llama.fi/pools", timeout=25).json().get("data", [])
    target_syms = {"USDY", "OUSG", "SYRUPUSDC", "SYRUP", "ONYC", "PRIME", "BUIDL", "USDE", "SUSDE", "USDG", "PYUSD", "USD1", "JLP", "PST", "CASH", "USX", "USDS", "SUSDS", "OUSDT"}
    cand = []
    for x in pools:
        if x.get("chain") != "Solana":
            continue
        sym = (x.get("symbol") or "").upper()
        proj = (x.get("project") or "").lower()
        if any(ts in sym for ts in target_syms) or any(k in proj for k in ["ondo", "maple", "figure", "onre", "etherfuse"]):
            cand.append((x.get("tvlUsd") or 0.0, proj, sym, x.get("apy"), x.get("apyBase"), x.get("apyReward"), x.get("pool")))
    cand.sort(reverse=True)
    for tvl, proj, sym, apy, base, rew, pid in cand[:35]:
        print(f"  {proj:22s} | {sym:18s} | TVL=${tvl/1e6:8.2f}M | APY={apy or 0:6.2f}% (base={base or 0:5.2f}, rew={rew or 0:5.2f}) | {pid}")

    print("\n=== 3. DeFiLlama Solana Stablecoins / Yield-Backed Circulation ===")
    sc = SESS.get("https://stablecoins.llama.fi/stablecoins?includePrices=true", timeout=20).json().get("peggedAssets", [])
    sol_sc = []
    for a in sc:
        sol_val = (a.get("chainCirculating") or {}).get("Solana", {}).get("current", {}).get("peggedUSD", 0.0) or 0.0
        if sol_val > 1e6:
            sol_sc.append((sol_val, a.get("id"), a.get("symbol"), a.get("name"), a.get("pegMechanism"), a.get("price")))
    sol_sc.sort(reverse=True)
    for val, aid, sym, nm, mech, px in sol_sc:
        print(f"  {sym:10s} (id={str(aid):4s}) | Solana=${val/1e6:8.2f}M | px={px} | mech={mech} | {nm}")

    print("\n=== 4. DexScreener Top Solana Secondary Pools for Tokenized RWAs ===")
    for q in ["USDY solana", "syrupUSDC solana", "ONYC solana", "sUSDe solana", "BUIDL solana", "PRIME solana"]:
        r = SESS.get("https://api.dexscreener.com/latest/dex/search", params={"q": q}, timeout=15).json()
        pairs = [p for p in r.get("pairs", []) if p.get("chainId") == "solana"]
        pairs.sort(key=lambda x: float((x.get("liquidity") or {}).get("usd") or 0.0), reverse=True)
        top = pairs[0] if pairs else None
        if top:
            print(f"  Query '{q}': {top.get('baseToken',{}).get('symbol')}/{top.get('quoteToken',{}).get('symbol')} on {top.get('dexId')} | px=${top.get('priceUsd')} | liq=${(top.get('liquidity') or {}).get('usd',0)/1e6:.2f}M | vol24=${(top.get('volume') or {}).get('h24',0)/1e6:.2f}M")
        else:
            print(f"  Query '{q}': no solana pair found")


if __name__ == "__main__":
    main()
