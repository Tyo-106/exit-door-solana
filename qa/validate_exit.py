#!/usr/bin/env python3
"""Revalidate the exit model on the 10 tokens from exit-door-validation.md.

Compares old impact S/(real_counter+S), new impact S/(effective_depth+S),
gross proceeds vs real other-side reserves, and public Jupiter quotes
(sell to wSOL, no wallet, no signature). Prints a Markdown table.

Usage: python3 qa/validate_exit.py [address ...]   (defaults to the 10 tokens)
Auth: CG_API_KEY env var or the registered Muse CoinGecko connector.
"""
import json, os, sys, urllib.error, urllib.parse, urllib.request
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import snapshot as s

TOKENS = [
    "8nH58gG6D4UXWdEtjp9Vt58y8MQPzSyafYnVPEC3ADBK",  # cncbunni
    "8MAVpMV5C6eVwXH2xLZk6TuG5M9ioE3L3PZL8L8cpump",  # HONE
    "HVfi7UgahU4aGQMZ3BFN5t2WnwVyFWYoSpAkV37Wpump",  # notch
    "B1uaxXjipMbxvfrpiAM6nmUXF61yixHjiKA8gbTKpump",  # rope
    "BhkAm9wRssa6C8fCkJBMy9m7zTi7rWdb8HpYY1Kcpump",  # ALON
    "8N7tywcjWmgt6wvPBinEdnQbNo2t9psgqNprkMNQpump",  # PJ.2.1
    "UyfkHsHiqr3UnJ2kFvzuTRMBdeSAi1TisXdFgz5pump",  # BBC
    "BQpasyeVfg9893867A1uor57kYxZmTuPfsJ15mEzboob",  # PINK
    "HHw6DwCSjgUPUHvTAVeWUUbua7ap7FRG8h7HA6sqpump",  # Rock
    "6tuUKyZzf72LfwSDSzuCuf1845vcNwCzmVuEnCkCpump",  # duneussy
]
WSOL = "So11111111111111111111111111111111111111112"


def jupiter_quote(mint, amount_raw):
    q = urllib.parse.urlencode({"inputMint": mint, "outputMint": WSOL,
                                "amount": amount_raw, "slippageBps": 1000})
    req = urllib.request.Request("https://lite-api.jup.ag/swap/v1/quote?" + q,
                                 headers={"user-agent": "exit-door-validation/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            j = json.load(r)
        route = "+".join(x["swapInfo"]["label"] for x in j.get("routePlan", []))
        return float(j["priceImpactPct"]) * 100, route
    except urllib.error.HTTPError as e:
        try:
            return None, json.load(e).get("errorCode", f"HTTP {e.code}")
        except Exception:
            return None, f"HTTP {e.code}"


def main():
    addresses = sys.argv[1:] or TOKENS
    client = s.Client()
    rows = s.fetch_tokens(client, addresses)
    print("| Token | Top DEX | Real counter $ | Effective depth $ (method) | Size | Old impact | New impact | Proceeds vs real cap | Jupiter impact / route |")
    print("|---|---|---:|---|---:|---:|---:|---|---|")
    for addr in addresses:
        r = rows[addr]
        for size in s.SIZES:
            old = size / (r["counter_liq"] + size) * 100 if r["counter_liq"] is not None else float("nan")
            new = s.impact(size, r["effective_liq"]) * 100
            proc = s.proceeds(size, r["effective_liq"])
            cap = "fits" if proc <= r["counter_liq"] else "EXCEEDS real reserves"
            amount = int(size / r["price_usd"] * 10 ** (r["decimals"] or 6))
            jimp, route = jupiter_quote(addr, amount)
            jtxt = f"{jimp:.2f}% ({route})" if jimp is not None else route
            print(f"| {r['symbol']} | {r['top_dex']} | {r['counter_liq']:,.2f} | "
                  f"{r['effective_liq']:,.0f} ({r['depth_method']}) | ${size:,} | "
                  f"{old:.2f}% | {new:.2f}% | ${proc:,.2f} {cap} | {jtxt} |")


if __name__ == "__main__":
    main()
