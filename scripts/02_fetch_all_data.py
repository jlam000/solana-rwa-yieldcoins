"""
Step 2 (Paper #10 / Option 2): Fetch comprehensive daily historical data for
Solana Tokenized RWAs, On-Chain Treasuries, Institutional Credit Funds, & Yieldcoins:
  1. DeFiLlama Protocol Solana TVL histories (huma, onre, blackrock-buidl, hastra,
     ondo-yield-assets, ethena-usdtb, maple, kamino-lend, jupiter-lend)
  2. DeFiLlama Yields historical charts across ~20 Solana RWA / yieldcoin / borrowing pools
  3. DeFiLlama Stablecoin Solana circulation histories (USDC, PYUSD, USDG, USDe, USDTB, USDS)
  4. Yahoo Finance U.S. 3M T-Bill (^IRX), SGOV, SHV, and Binance SOLUSDT daily series
  5. DexScreener secondary Solana DEX liquidity & price snapshots for RWA token mints
"""
from __future__ import annotations

import json
import time
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"

SESS = requests.Session()
SESS.headers.update({"User-Agent": "SolanaRWAResearch/1.0", "Accept": "application/json"})


# Key Solana RWA / Treasury / Credit / Yieldcoin pools verified in 01_probe_rwa_feeds
CORE_POOLS = [
    ("onre", "ONYC", "7083d6a5-e3cb-4eeb-8204-f1b735e4ecbb", "Private Credit / Reinsurance"),
    ("kamino-lend", "ONYC_coll", "f3d99b7b-1691-48b6-b3b0-87838e231a51", "Kamino Collateral"),
    ("blackrock-buidl", "BUIDL", "590d770e-ed5d-4c8d-ad96-5178c2072295", "Tokenized Treasury"),
    ("ondo-yield-assets", "USDY", "00b83068-9f87-4411-b5d7-5d2ff48c40c4", "Tokenized Treasury"),
    ("hastra", "PRIME", "76bb34c2-e68a-4398-9fba-d8a14c0caa44", "Institutional Credit"),
    ("kamino-lend", "PRIME_coll", "1eba52a9-e5d4-43d0-9758-31628204eba3", "Kamino Collateral"),
    ("kamino-lend", "SYRUPUSDC_coll", "c71103c1-773a-4cee-a813-3177fa7770de", "Kamino Collateral"),
    ("orca-dex", "SYRUPUSDC-USDC", "e1c57765-701f-49ba-810c-0785a51d3764", "DEX Secondary Pool"),
    ("orca-dex", "PYUSD-PRIME", "2896d802-ab4c-4b5b-96e9-9dd1c01a7255", "DEX Secondary Pool"),
    ("jupiter-lend", "PYUSD", "1183ffb5-0049-5e11-859c-c1bf2788214c", "Institutional Stablecoin"),
    ("kamino-lend", "PYUSD", "36f636df-3783-5b1b-b1c9-493e72cc51f4", "Institutional Stablecoin"),
    ("kamino-lend", "USDG", "c21ad4e2-bec0-5aed-9588-fc3be164d7f8", "Institutional Stablecoin"),
    ("jupiter-lend", "USDG", "c4d22a9b-a5e3-414e-92d9-76493e1ab239", "Institutional Stablecoin"),
    ("jupiter-lend", "USDE", "3ede2f4c-7fc8-5e56-9b0e-f5cd6fa8fb22", "Synthetic Dollar"),
    ("kamino-lend", "PST_coll", "c7abb8f0-d403-5d37-9b50-708cd580ddfb", "Kamino Collateral (PayFi)"),
    ("orca-dex", "USDG-USDC", "ac225670-41bc-48fa-b8d7-32011abc58fe", "DEX Secondary Pool"),
    ("orca-dex", "PYUSD-USDC", "99203560-4a69-4a67-9dbc-70b78a68a2b9", "DEX Secondary Pool"),
    # Native USDC borrow benchmarks on Kamino & Jupiter Lend
    ("kamino-lend", "USDC_ref", "d2141a59-c199-4be7-8d4b-c8223954836b", "DeFi Benchmark"),
]


def fetch_protocol_histories() -> pd.DataFrame:
    slugs = [
        "huma", "onre", "blackrock-buidl", "hastra", "ondo-yield-assets",
        "ethena-usdtb", "maple", "kamino-lend", "jupiter-lend",
    ]
    rows = []
    meta = {}
    for slug in slugs:
        try:
            r = SESS.get(f"https://api.llama.fi/protocol/{slug}", timeout=25)
            if not r.ok:
                print(f"  Protocol {slug}: HTTP {r.status_code}")
                continue
            j = r.json()
            chain_tvls = j.get("chainTvls") or {}
            # Prefer Solana chain series; also record Ethereum for cross-chain reference on maple/buidl/ondo
            for ch in ["Solana", "Ethereum"]:
                ch_obj = chain_tvls.get(ch) or {}
                tvl_hist = ch_obj.get("tvl") or []
                if tvl_hist:
                    for pt in tvl_hist:
                        rows.append({
                            "date": datetime.fromtimestamp(int(pt["date"]), tz=timezone.utc).strftime("%Y-%m-%d"),
                            "slug": slug,
                            "chain": ch,
                            "tvl_usd": float(pt.get("totalLiquidityUSD") or 0.0),
                        })
                    meta[f"{slug}:{ch}"] = len(tvl_hist)
            print(f"  Protocol {slug:18s}: Solana={meta.get(slug+':Solana', 0)}d, Eth={meta.get(slug+':Ethereum', 0)}d")
        except Exception as e:
            print(f"  Protocol {slug} ERR: {e}")
        time.sleep(0.1)
    df = pd.DataFrame(rows).drop_duplicates(subset=["date", "slug", "chain"]).sort_values(["slug", "chain", "date"])
    df.to_csv(DATA_DIR / "rwa_protocol_tvl_daily.csv", index=False)
    return df


def fetch_yield_charts() -> pd.DataFrame:
    # Also find Kamino USDC borrow & Maple SyrupUSDC main pool dynamically from /pools
    pools_all = SESS.get("https://yields.llama.fi/pools", timeout=25).json().get("data", [])
    dynamic_extras = []
    for x in pools_all:
        if x.get("chain") == "Solana" and x.get("project") == "kamino-lend" and (x.get("symbol") or "").upper() == "USDC":
            if (x.get("tvlUsd") or 0) > 1e7:
                dynamic_extras.append(("kamino-lend", "USDC_borrow_ref", x["pool"], "DeFi Benchmark"))
        if x.get("project") == "maple" and "SYRUPUSDC" in (x.get("symbol") or "").upper():
            dynamic_extras.append(("maple", f"SYRUPUSDC_{x.get('chain')}", x["pool"], "Institutional Credit"))
        if x.get("project") == "ondo-yield-assets" and (x.get("symbol") or "").upper() in {"USDY", "OUSG"} and x.get("chain") in {"Solana", "Ethereum"}:
            dynamic_extras.append(("ondo-yield-assets", f"{x.get('symbol')}_{x.get('chain')}", x["pool"], "Tokenized Treasury"))

    seen_ids = set()
    targets = []
    for item in CORE_POOLS + dynamic_extras:
        if item[2] not in seen_ids:
            seen_ids.add(item[2])
            targets.append(item)

    rows = []
    pool_summary = []
    for proj, sym, pid, cls in targets:
        try:
            r = SESS.get(f"https://yields.llama.fi/chart/{pid}", timeout=20)
            if not r.ok:
                continue
            pts = r.json().get("data", [])
            if not pts:
                continue
            for pt in pts:
                rows.append({
                    "date": str(pt["timestamp"])[:10],
                    "pool_id": pid,
                    "project": proj,
                    "symbol": sym,
                    "asset_class": cls,
                    "tvl_usd": float(pt.get("tvlUsd") or 0.0),
                    "apy": float(pt["apy"]) if pt.get("apy") is not None else None,
                    "apy_base": float(pt["apyBase"]) if pt.get("apyBase") is not None else None,
                    "apy_reward": float(pt["apyReward"]) if pt.get("apyReward") is not None else None,
                })
            pool_summary.append((proj, sym, cls, len(pts), pts[-1].get("tvlUsd"), pts[-1].get("apy")))
            print(f"  Pool {proj:18s} {sym:20s} ({cls:26s}): {len(pts):4d}d | latest TVL=${(pts[-1].get('tvlUsd') or 0)/1e6:7.2f}M | APY={pts[-1].get('apy') or 0:5.2f}%")
        except Exception as e:
            print(f"  Pool {pid} ERR: {e}")
        time.sleep(0.06)

    df = pd.DataFrame(rows).drop_duplicates(subset=["date", "pool_id"]).sort_values(["pool_id", "date"])
    df.to_csv(DATA_DIR / "rwa_yield_charts.csv.gz", index=False, compression="gzip")
    return df


def fetch_solana_stablecoin_circulation() -> pd.DataFrame:
    # Target RWA / Institutional / Fiat / Synthetic Dollar tokens on Solana
    ids = [
        (2, "USDC"), (1, "USDT"), (347, "USDGO"), (120, "PYUSD"),
        (262, "USD1"), (286, "USDG"), (146, "USDe"), (221, "USDTB"),
        (316, "CASH"), (213, "M"), (209, "USDS"),
    ]
    rows = []
    for aid, sym in ids:
        try:
            r = SESS.get(f"https://stablecoins.llama.fi/stablecoin/{aid}", timeout=20)
            if not r.ok:
                continue
            j = r.json()
            sol_tokens = (j.get("chainBalances") or {}).get("Solana", {}).get("tokens", [])
            for pt in sol_tokens:
                val = (pt.get("circulating") or {}).get("peggedUSD")
                if val is not None:
                    rows.append({
                        "date": datetime.fromtimestamp(int(pt["date"]), tz=timezone.utc).strftime("%Y-%m-%d"),
                        "symbol": sym,
                        "circulating_usd": float(val),
                    })
            print(f"  SC {sym:7s}: {len(sol_tokens)} daily Solana points")
        except Exception as e:
            print(f"  SC {sym} ERR: {e}")
        time.sleep(0.06)
    df = pd.DataFrame(rows).drop_duplicates(subset=["date", "symbol"]).sort_values(["symbol", "date"])
    df.to_csv(DATA_DIR / "solana_yieldcoin_circ.csv", index=False)
    return df


def fetch_macro_and_sol() -> pd.DataFrame:
    frames = {}
    for sym, col in [("^IRX", "tbill_3m_pct"), ("SGOV", "sgov_close"), ("SHV", "shv_close")]:
        r = SESS.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range=5y&interval=1d", timeout=20)
        r.raise_for_status()
        res = r.json()["chart"]["result"][0]
        ts = res["timestamp"]
        cl = res["indicators"]["quote"][0]["close"]
        s = pd.DataFrame({"date": pd.to_datetime(ts, unit="s", utc=True).strftime("%Y-%m-%d"), col: cl}).dropna().drop_duplicates("date")
        frames[col] = s.set_index("date")[col]

    # Binance SOLUSDT daily
    r = SESS.get("https://api.binance.com/api/v3/klines", params={"symbol": "SOLUSDT", "interval": "1d", "limit": 1000}, timeout=20)
    r.raise_for_status()
    sol_rows = []
    for k in r.json():
        sol_rows.append({
            "date": datetime.fromtimestamp(int(k[0]) / 1000, tz=timezone.utc).strftime("%Y-%m-%d"),
            "sol_close": float(k[4]),
            "sol_range_pct": 100.0 * (float(k[2]) - float(k[3])) / float(k[4]),
        })
    sol = pd.DataFrame(sol_rows).drop_duplicates("date").set_index("date")
    macro = pd.DataFrame(frames).join(sol, how="outer").sort_index().ffill().reset_index().rename(columns={"index": "date"})
    macro.to_csv(DATA_DIR / "macro_benchmarks.csv", index=False)
    print(f"  Macro & SOL benchmarks: {len(macro)} days")
    return macro


def fetch_dexscreener_rwa_mints() -> pd.DataFrame:
    # Exact verified Solana mints for institutional RWAs & yieldcoins:
    mints = {
        "USDY": "A1KLoBrKBde8Ty9qtNQUtq3C2ortoC3u7twggz7sEto6",
        "PYUSD": "2b1kV6DkPAnxd5ixfnxCpjxmKwqjjaYmCZfHsFu24GXo",
        "USDG": "2u1tszSeqZ3qBWF3uNGPFc8TzMk2tdiwknnRMWGWjGWH",
        "USDe": "DEkqYWAsc713sQ827vM3247J4N47qLw39M55mY7oV2J",  # probe token endpoint cleanly
        "syrupUSDC": "AvZZF1YaZDziPY2RCK4oJrRVrbN3mTD9NL24hPeaZeUj",
        "USD1": "USD1ttGY1N17NEEHLmELoaybftRBUSErhqYiQzvEmuB",
    }
    rows = []
    for sym, mint in mints.items():
        try:
            r = SESS.get(f"https://api.dexscreener.com/token-pairs/v1/solana/{mint}", timeout=15)
            if not r.ok:
                continue
            pairs = r.json()
            if not isinstance(pairs, list):
                continue
            pairs.sort(key=lambda x: float((x.get("liquidity") or {}).get("usd") or 0.0), reverse=True)
            for p in pairs[:3]:
                rows.append({
                    "token": sym,
                    "mint": mint,
                    "dex": p.get("dexId"),
                    "pair": f"{p.get('baseToken',{}).get('symbol')}/{p.get('quoteToken',{}).get('symbol')}",
                    "pair_address": p.get("pairAddress"),
                    "price_usd": float(p["priceUsd"]) if p.get("priceUsd") else None,
                    "liq_usd": float((p.get("liquidity") or {}).get("usd") or 0.0),
                    "vol_24h": float((p.get("volume") or {}).get("h24") or 0.0),
                    "chg_24h_pct": float((p.get("priceChange") or {}).get("h24") or 0.0),
                })
        except Exception as e:
            print(f"  DexScreener {sym} ERR: {e}")
    df = pd.DataFrame(rows)
    df.to_csv(DATA_DIR / "rwa_dex_secondary_pools.csv", index=False)
    print(f"  DexScreener exact mint pools: {len(df)} pairs captured")
    return df


def main():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    print("1. Fetching Solana RWA protocol TVLs...")
    fetch_protocol_histories()
    print("2. Fetching Solana RWA & lending yield histories...")
    fetch_yield_charts()
    print("3. Fetching Solana yieldcoin/stablecoin circulation...")
    fetch_solana_stablecoin_circulation()
    print("4. Fetching Macro T-Bill / SGOV / SHV / SOL benchmarks...")
    fetch_macro_and_sol()
    print("5. Capturing exact RWA token-mint secondary DEX pools...")
    fetch_dexscreener_rwa_mints()


if __name__ == "__main__":
    main()
