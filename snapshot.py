#!/usr/bin/env python3
"""Exit Door: Solana launchpad survival + exit snapshot pipeline.

Samples Solana launchpad token cohorts (age 1/3/7/14/30 days) from the
CoinGecko onchain megafilter, reads each token's current top pool, and
classifies survival (alive/zombie/dead) plus an exit-door test: could a
$10 / $100 / $1,000 position still be sold within 10% estimated price
impact, with at least 10 unique traders in 24h?

Stdlib only. Auth: CG_API_KEY env var (Analyst plan or above), or the
registered Muse CoinGecko connector when running inside Muse.
The key is never written to disk or into the snapshot.

Usage:  CG_API_KEY=... python3 snapshot.py [--slices 24] [--out data/snapshot.json]
        (or put CG_API_KEY in a local .env file; it is read if present)
"""
import argparse, html, json, math, os, statistics, sys, time, urllib.error, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

BASE = "https://pro-api.coingecko.com/api/v3/onchain"
RPC = os.environ.get("SOLANA_RPC", "https://api.mainnet-beta.solana.com")
LAUNCHPADS = ["pump-fun", "meteora-dbc", "raydium-launchlab", "moonshot", "letsbonk-fun"]
COHORTS = {"1d": 24, "3d": 72, "7d": 168, "14d": 336, "30d": 720}  # age hours; window +24h
SIZES = [10, 100, 1000]
MAX_IMPACT = 0.10
MIN_TRADERS = 10
MIN_RESERVE = 1000.0     # alive/liquid threshold, USD
MIN_VOLUME_24H = 100.0   # alive threshold, USD
MIN_N = 30
MIN_COVERAGE = 0.90
# pump.fun bonding curve constants (published curve state at launch):
# virtual token reserves 1,073,000,000, real token reserves 793,100,000.
# The difference is the virtual token offset that sets effective depth.
PUMP_VIRTUAL_TOKEN_OFFSET = 279_900_000
PUMP_REAL_TOKEN_MAX = 793_100_000
BONDING_DEXES = set(LAUNCHPADS)  # top pool still on its launchpad curve
# Non-pump curves: CoinGecko does not expose their virtual depth and the
# token-side proxy understated impact in cross-validation, so exit is
# unknown (not pass, not fail) while the top pool is one of these curves.
NONPUMP_BONDING_DEXES = BONDING_DEXES - {"pump-fun"}


def _env_file_key(path=".env"):
    try:
        for line in open(path):
            line = line.strip()
            if line.startswith("CG_API_KEY="):
                return line.split("=", 1)[1].strip().strip("'\"") or None
    except OSError:
        pass
    return None


class Client:
    """CoinGecko GET client. Uses CG_API_KEY if set, else Muse connector surrogate."""

    def __init__(self, key=None):
        self.key = key or os.environ.get("CG_API_KEY") or _env_file_key()
        self.calls = 0
        self._surrogate = None
        if not self.key:
            sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
            from dynamic_credentials import add_surrogate_to_request, read_json_response
            self._surrogate = (add_surrogate_to_request, read_json_response)

    def get(self, path, **params):
        url = BASE + path + ("?" + urllib.parse.urlencode(params) if params else "")
        headers = {"accept": "application/json", "user-agent": "exit-door/1.0"}
        if self.key:
            headers["x-cg-pro-api-key"] = self.key
        for attempt in range(5):
            req = urllib.request.Request(url, headers=headers)
            try:
                if self._surrogate:
                    add, read = self._surrogate
                    add(req, "custom.coingecko", allowed_hosts=["pro-api.coingecko.com"])
                    with urllib.request.urlopen(req, timeout=30) as r:
                        data = read(r)
                else:
                    with urllib.request.urlopen(req, timeout=30) as r:
                        data = json.load(r)
                self.calls += 1
                return data
            except urllib.error.HTTPError as e:
                if e.code == 429:
                    raise RuntimeError(f"HTTP 429 rate limit on {path}; stop and wait") from None
                if e.code not in (500, 502, 503, 504) or attempt == 4:
                    raise RuntimeError(f"HTTP {e.code} on {path}") from None
            except (urllib.error.URLError, TimeoutError):
                if attempt == 4:
                    raise RuntimeError(f"network error on {path}") from None
            time.sleep(2 ** attempt)


def num(x):
    """Parse API number strings; None stays None (missing is NOT zero)."""
    try:
        v = float(x)
        return v if math.isfinite(v) else None
    except (TypeError, ValueError):
        return None


def rel_id(obj, name):
    return (((obj.get("relationships") or {}).get(name) or {}).get("data") or {}).get("id")


def validate_launchpads(client):
    known = set()
    for page in range(1, 6):
        data = client.get("/networks/solana/dexes", page=page).get("data") or []
        if not data:
            break
        known |= {d["id"] for d in data}
        if all(x in known for x in LAUNCHPADS):
            break
    missing = [x for x in LAUNCHPADS if x not in known]
    if missing:
        raise SystemExit(f"Unknown DEX id(s) {missing}. Available: {sorted(known)}")
    return sorted(known)


def collect_cohort(client, dex, start_h, slices, now):
    """Sample evenly spaced 1-hour slices across a 24h birth window."""
    step = max(1, 24 // slices)
    offsets = list(range(0, 24, step))[:slices]

    def one(h):
        return client.get("/pools/megafilter", networks="solana", dexes=dex,
                          sort="pool_created_at_desc", page=1,
                          pool_created_hour_min=start_h + h,
                          pool_created_hour_max=start_h + h + 1).get("data") or []

    seen = {}
    with ThreadPoolExecutor(max_workers=6) as ex:
        for data in ex.map(one, offsets):
            for p in data:
                a = p.get("attributes") or {}
                token = rel_id(p, "base_token")
                if not token or not a.get("pool_created_at"):
                    continue
                born = datetime.fromisoformat(a["pool_created_at"].replace("Z", "+00:00"))
                age = (now - born).total_seconds() / 3600
                if start_h - 1 <= age <= start_h + 25:
                    seen[token.split("_", 1)[1]] = {"pool": a.get("address"), "age_h": round(age, 1)}
    return seen


def fetch_tokens(client, addresses):
    """Token-level status via top pool, so graduated tokens follow to their new AMM."""
    batches = [addresses[i:i + 50] for i in range(0, len(addresses), 50)]

    def one(batch):
        return client.get("/networks/solana/tokens/multi/" + ",".join(batch),
                          include="top_pools", include_composition="true",
                          include_inactive_source="true")

    out = {}
    with ThreadPoolExecutor(max_workers=6) as ex:
        for res in ex.map(one, batches):
            pools = {p["id"]: p for p in res.get("included") or []}
            for t in res.get("data") or []:
                ref = ((t.get("relationships") or {}).get("top_pools") or {}).get("data") or []
                pool = pools.get(ref[0]["id"]) if ref else None
                out[t["attributes"]["address"]] = parse_token(t, pool)
    return out


def parse_token(token, pool):
    ta = token.get("attributes") or {}
    # CoinGecko returns some symbols/names HTML-escaped ("L&amp;C"); store raw text.
    row = {"symbol": html.unescape(ta.get("symbol") or "") or None,
           "name": html.unescape(ta.get("name") or "") or None,
           "graduated": bool((ta.get("launchpad_details") or {}).get("completed")),
           "last_trade": num(ta.get("last_trade_timestamp")),
           "price_usd": num(ta.get("price_usd")), "decimals": ta.get("decimals"),
           "supply": num(ta.get("normalized_total_supply")),
           "reserve": None, "counter_liq": None, "token_side_liq": None,
           "effective_liq": None, "depth_method": None, "traders": None,
           "volume_24h": None, "top_pool": None, "top_dex": None}
    if not pool:
        return row
    pa = pool.get("attributes") or {}
    row["reserve"] = num(pa.get("reserve_in_usd"))
    row["volume_24h"] = num((pa.get("volume_usd") or {}).get("h24"))
    row["last_trade"] = num(pa.get("last_trade_timestamp")) or row["last_trade"]
    row["traders"] = num(((pa.get("transactions") or {}).get("h24") or {}).get("unique_traders"))
    row["top_pool"] = pa.get("address")
    row["top_dex"] = rel_id(pool, "dex")
    # Liquidity you receive when selling is the OTHER side of the pair (real
    # reserves). Your own side is the token inventory priced at spot.
    if rel_id(pool, "base_token") == token.get("id"):
        row["counter_liq"] = num(pa.get("quote_token_liquidity_usd"))
        row["token_side_liq"] = num(pa.get("base_token_liquidity_usd"))
        own_balance = num(pa.get("base_token_balance"))
    elif rel_id(pool, "quote_token") == token.get("id"):
        row["counter_liq"] = num(pa.get("base_token_liquidity_usd"))
        row["token_side_liq"] = num(pa.get("quote_token_liquidity_usd"))
        own_balance = num(pa.get("quote_token_balance"))
    else:
        own_balance = None
    row["effective_liq"], row["depth_method"] = effective_liquidity(row, own_balance)
    return row


def effective_liquidity(row, own_balance):
    """Effective depth L for the impact estimate S/(L+S).

    Bonding curves price trades off virtual reserves, not the real other-side
    balance, so L must be the virtual depth in USD:
    - pump.fun standard curve (supply ~1B, real token balance within the
      published 793.1M sale allocation): virtual token reserves are
      real_token_balance + 279.9M offset, and L = price x virtual tokens,
      which equals the virtual quote reserve in USD.
    - Other launchpad curves (Meteora DBC, LaunchLab, Moonshot, LetsBonk):
      unknown. CoinGecko does not expose their virtual depth, and the
      token-side proxy understated impact in cross-validation
      (qa/round2-cross-validation.md), so no exit verdict is issued while
      the top pool is still a non-pump curve, whatever the graduated flag
      says.
    - AMM pools (top pool is not a bonding curve, e.g. a graduated token
      followed to Raydium/Meteora DAMM/PumpSwap): L is the real other-side
      liquidity, the same model as graduated pump.fun tokens, validated
      against aggregator quotes.
    The real other-side balance still caps the payout in classify(): a curve
    cannot pay out more than its real reserves, whatever the quote says.
    """
    counter, token_side = row["counter_liq"], row["token_side_liq"]
    if row["top_dex"] in NONPUMP_BONDING_DEXES:
        return None, "unknown_nonpump_curve"
    if row["top_dex"] == "pump-fun":  # still on the curve, graduated flag or not
        if (row["top_dex"] == "pump-fun" and row["price_usd"] and own_balance is not None
                and own_balance <= PUMP_REAL_TOKEN_MAX * 1.01
                and row["supply"] and 0.9e9 <= row["supply"] <= 1.1e9):
            return row["price_usd"] * (own_balance + PUMP_VIRTUAL_TOKEN_OFFSET), "pump_virtual_reserve"
        if token_side is not None:
            return max(token_side, counter or 0.0), "token_side_proxy"
        return None, None
    return counter, "counter_liquidity" if counter is not None else None


def impact(size, effective_liq):
    """Constant-product estimate: selling $size into effective depth $L."""
    return size / (effective_liq + size)


def proceeds(size, effective_liq):
    """Gross USD received selling a $size position at spot, before fees."""
    return size * effective_liq / (effective_liq + size)


def status(row):
    """Brief definition. None = unknown, never silently counted as dead."""
    if row["reserve"] is not None and row["reserve"] < MIN_RESERVE:
        return "dead"  # certain even if volume is missing
    if row["reserve"] is None or row["volume_24h"] is None:
        return None
    if row["reserve"] >= MIN_RESERVE and row["volume_24h"] >= MIN_VOLUME_24H:
        return "alive"
    if row["reserve"] >= MIN_RESERVE:
        return "zombie"
    return "dead"


def classify(row, now_ts):
    if row["last_trade"] is None:
        return {k: None for k in ["traded", "liquid"] + [f"exit_{s}" for s in SIZES]}
    traded = now_ts - row["last_trade"] <= 86400

    def gate(value, test):
        if not traded:
            return False
        return None if value is None else test(value)

    out = {"traded": traded, "liquid": gate(row["reserve"], lambda r: r >= MIN_RESERVE)}
    for s in SIZES:
        # Two gates: price impact from virtual/effective depth, and the payout
        # must fit inside real other-side reserves (a bonding curve reverts a
        # sell it cannot pay, even when an aggregator quotes it).
        if not traded:
            liq = False
        elif row.get("effective_liq") is None or row["counter_liq"] is None:
            liq = None
        else:
            liq = (impact(s, row["effective_liq"]) <= MAX_IMPACT + 1e-12
                   and proceeds(s, row["effective_liq"]) <= row["counter_liq"])
        crowd = gate(row["traders"], lambda n: n >= MIN_TRADERS)
        if row.get("top_dex") in NONPUMP_BONDING_DEXES:
            # Depth unknown on non-pump curves, but a failed traded/trader
            # gate is a certain fail whatever the depth. Only tokens passing
            # both gates are unknown; they are excluded from the rate.
            out[f"exit_{s}"] = False if (not traded or crowd is False) else None
            continue
        out[f"exit_{s}"] = False if False in (liq, crowd) else None if None in (liq, crowd) else True
    return out


def failure_reason(row, now_ts, size):
    """First failing exit gate for a position size, or pass/unknown.

    Gate order matches classify(): traded, trader crowd, then liquidity
    (impact + real-reserve payout cap). Non-pump curve tokens passing the
    first two gates are unknown, never a guessed liquidity verdict.
    """
    if row["last_trade"] is None:
        return "unknown"
    if now_ts - row["last_trade"] > 86400:
        return "not_traded"
    if row["traders"] is None:
        return "unknown"
    if row["traders"] < MIN_TRADERS:
        return "too_few_traders"
    if row.get("top_dex") in NONPUMP_BONDING_DEXES:
        return "unknown"
    if row.get("effective_liq") is None or row["counter_liq"] is None:
        return "unknown"
    if (impact(size, row["effective_liq"]) <= MAX_IMPACT + 1e-12
            and proceeds(size, row["effective_liq"]) <= row["counter_liq"]):
        return "pass"
    return "liquidity_too_thin"


def wilson(k, n, z=1.96):
    if n == 0:
        return None
    p, d = k / n, 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [max(0.0, c - h), min(1.0, c + h)]


def summarize(sample, tokens, now_ts):
    found = [tokens[a] for a in sample if a in tokens]
    flags = [classify(r, now_ts) for r in found]
    statuses = [status(r) for r in found]
    cell = {"sampled": len(sample), "found": len(found),
            "coverage": len(found) / len(sample) if sample else 0.0,
            "graduated": sum(r["graduated"] for r in found), "levels": {}, "status": {}}
    for level in ["traded", "liquid"] + [f"exit_{s}" for s in SIZES]:
        known = [f[level] for f in flags if f[level] is not None]
        k, n = sum(known), len(known)
        unknown = len(sample) - n
        cell["levels"][level] = {
            "alive": k, "n": n, "unknown": unknown,
            "rate": k / n if n else None, "ci95": wilson(k, n),
            "bounds": [k / len(sample), (k + unknown) / len(sample)] if sample else None}
    known_status = [s for s in statuses if s is not None]
    for s in ["alive", "zombie", "dead"]:
        k = known_status.count(s)
        cell["status"][s] = {"count": k, "n": len(known_status),
                             "rate": k / len(known_status) if known_status else None,
                             "ci95": wilson(k, len(known_status))}
    loose_known = [r for r in found if r["reserve"] is not None and r["volume_24h"] is not None]
    loose_k = sum(r["reserve"] >= MIN_RESERVE and r["volume_24h"] > 0 for r in loose_known)
    cell["alive_loose"] = {"count": loose_k, "n": len(loose_known),
                           "rate": loose_k / len(loose_known) if loose_known else None,
                           "ci95": wilson(loose_k, len(loose_known))}
    survivors = [r["reserve"] for r, s in zip(found, statuses) if s == "alive" and r["reserve"] is not None]
    cell["median_reserve_alive"] = statistics.median(survivors) if survivors else None
    # Exit-failure taxonomy by first failing gate. Counts plus the
    # not-found remainder always sum to sampled.
    cell["taxonomy"] = {}
    for s in SIZES:
        reasons = [failure_reason(r, now_ts, s) for r in found]
        cell["taxonomy"][f"exit_{s}"] = {
            k: reasons.count(k) for k in
            ("pass", "not_traded", "too_few_traders", "liquidity_too_thin", "unknown")}
        cell["taxonomy"][f"exit_{s}"]["unknown"] += len(sample) - len(found)
    return cell


def quality(cells):
    errors, warnings = [], []
    for c in cells:
        tag = f"{c['launchpad']} {c['cohort']}"
        if c["sampled"] and c["coverage"] < MIN_COVERAGE:
            errors.append(f"{tag}: coverage {c['coverage']:.0%} below {MIN_COVERAGE:.0%}")
        if c["sampled"] < MIN_N:
            warnings.append(f"{tag}: only {c['sampled']} tokens sampled, shown as insufficient data")
            continue
        for level, v in c["levels"].items():
            if level.startswith("exit_"):
                continue  # non-pump curve unknowns are by design; summarised below
            if v["n"] < c["sampled"] * MIN_COVERAGE:
                warnings.append(f"{tag} {level}: {c['sampled'] - v['n']} unknown values")
        e = c["levels"]["exit_100"]
        if e["unknown"]:
            if e["n"] < MIN_N or e["unknown"] > c["sampled"] / 2:
                warnings.append(f"{tag} exit: only {e['n']} of {c['sampled']} assessed "
                                f"({e['unknown']} unknown, non-pump curve or missing data); "
                                f"exit rate shown as unknown/insufficient data")
            else:
                warnings.append(f"{tag} exit: {e['unknown']} of {c['sampled']} unknown "
                                f"(non-pump curve or missing data); rate is over {e['n']} assessed")
        t = c["levels"]["traded"]["rate"]
        if t is not None and t > 0.95:
            warnings.append(f"{tag}: {t:.0%} still trading, check survivorship bias in the index")
    if not any(c["sampled"] >= MIN_N for c in cells):
        errors.append("no cell has enough data")
    return {"passed": not errors, "errors": errors, "warnings": warnings}


def _reportable(cell):
    e = cell["levels"]["exit_100"]
    return e["n"] >= MIN_N and e.get("unknown", 0) <= cell["sampled"] / 2


def insights(cells):
    out = []
    ok = [c for c in cells if c["sampled"] >= MIN_N and c["coverage"] >= MIN_COVERAGE]
    for c in ok:
        if c["cohort"] not in ("7d", "30d"):
            continue
        t, e = c["levels"]["traded"], c["levels"]["exit_100"]
        if t["rate"] is not None and e["rate"] is not None and _reportable(c):
            unk = f", {e['unknown']} unknown" if e.get("unknown") else ""
            basis = "of assessed tokens" if e.get("unknown") else "of sampled tokens"
            out.append(f"{c['launchpad']}, {c['cohort']}: {t['rate']:.1%} of sampled tokens traded in the "
                       f"last 24h, but {e['rate']:.1%} {basis} passed the $100 exit test "
                       f"(n={e['n']} assessed{unk}).")
    for cohort in ("7d", "30d"):
        reportable = [c["launchpad"] for c in ok if c["cohort"] == cohort and _reportable(c)]
        others = [c["launchpad"] for c in ok if c["cohort"] == cohort and not _reportable(c)]
        if reportable and others:
            out.append(f"At {cohort}, a $100 exit rate is reportable only for "
                       f"{', '.join(reportable)} (at least {MIN_N} assessed tokens and "
                       f"unknowns not in the majority); {', '.join(others)} are "
                       f"unknown/insufficient.")
        group = [c for c in ok if c["cohort"] == cohort and c["levels"]["exit_100"]["ci95"]
                 and _reportable(c)]
        group.sort(key=lambda c: c["levels"]["exit_100"]["rate"], reverse=True)
        if len(group) > 1:
            a, b = group[0], group[1]
            if a["levels"]["exit_100"]["ci95"][0] > b["levels"]["exit_100"]["ci95"][1]:
                out.append(f"At {cohort}, {a['launchpad']} had the highest $100 exit rate; "
                           f"its 95% interval does not overlap the runner-up ({b['launchpad']}).")
            else:
                out.append(f"At {cohort}, no launchpad is clearly ahead on the $100 exit test.")
    return out


def rpc_check(addresses):
    addresses = [a for a in addresses if a][:100]
    if not addresses:
        return {"checked": 0, "exist": 0}
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "getMultipleAccounts",
                       "params": [addresses, {"dataSlice": {"offset": 0, "length": 0},
                                              "encoding": "base64"}]}).encode()
    try:
        req = urllib.request.Request(RPC, body, {"content-type": "application/json"})
        with urllib.request.urlopen(req, timeout=30) as r:
            value = json.load(r)["result"]["value"]
        return {"checked": len(addresses), "exist": sum(v is not None for v in value)}
    except Exception as e:
        return {"checked": 0, "exist": 0, "error": type(e).__name__}


def run(client, slices=8, now=None, rpc=rpc_check):
    now = now or datetime.now(timezone.utc)
    validate_launchpads(client)
    cells, explorer, pools = [], [], []
    for dex in LAUNCHPADS:
        for cohort, start_h in COHORTS.items():
            sample = collect_cohort(client, dex, start_h, slices, now)
            tokens = fetch_tokens(client, list(sample))
            cell = summarize(sample, tokens, now.timestamp())
            cells.append({"launchpad": dex, "cohort": cohort, **cell})
            pools += [v["pool"] for v in list(sample.values())[:4] if v["pool"]]
            if cohort in ("7d", "30d"):
                for addr, meta in sample.items():
                    r = tokens.get(addr)
                    if not r:
                        continue
                    f = classify(r, now.timestamp())
                    explorer.append({
                        "address": addr, "symbol": r["symbol"], "name": r["name"],
                        "launchpad": dex, "cohort": cohort, "age_h": meta["age_h"],
                        "status": status(r), "reserve": r["reserve"],
                        "volume_24h": r["volume_24h"], "traders": r["traders"],
                        "counter_liq": r["counter_liq"], "effective_liq": r["effective_liq"],
                        "depth_method": r["depth_method"], "graduated": r["graduated"],
                        "top_dex": r["top_dex"], "traded": f["traded"],
                        "failure_100": failure_reason(r, now.timestamp(), 100),
                        "exit_10": f["exit_10"], "exit_100": f["exit_100"],
                        "exit_1000": f["exit_1000"]})
            print(f"{dex:20} {cohort:4} sampled={cell['sampled']} found={cell['found']}", file=sys.stderr)
    return {"generated_at": now.isoformat(), "source": "CoinGecko API",
            "attribution": "Data powered by CoinGecko API",
            "rules": {"max_price_impact": MAX_IMPACT, "min_unique_traders_24h": MIN_TRADERS,
                      "min_reserve_usd": MIN_RESERVE, "min_volume_24h_usd": MIN_VOLUME_24H,
                      "sizes_usd": SIZES, "min_sample": MIN_N, "slices_per_cohort": slices,
                      "exit_model": "impact S/(L+S) with L = virtual/effective depth "
                                    "(pump.fun curve: price x (real token balance + 279.9M virtual offset); "
                                    "AMM top pool: real other-side liquidity, same for graduated tokens "
                                    "of any launchpad; pump.fun tokens not fitting the published curve "
                                    "constants fall back to token-side value; non-pump bonding curve: "
                                    "exit unknown unless the traded/trader gate already fails, which is "
                                    "a certain fail; unknowns excluded from numerator and denominator); "
                                    "gross proceeds must also fit "
                                    "real other-side reserves"},
            "cells": cells, "tokens": explorer, "insights": insights(cells),
            "quality": quality(cells), "solana_rpc_check": rpc(pools),
            "api_calls": client.calls}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slices", type=int, default=24, help="1-hour slices sampled per 24h birth window")
    ap.add_argument("--out", default="data/snapshot.json")
    args = ap.parse_args()
    result = run(Client(), args.slices)
    if not result["quality"]["passed"]:
        print(json.dumps(result["quality"], indent=2), file=sys.stderr)
        raise SystemExit("quality gate failed; snapshot not written")
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out + ".tmp", "w") as f:
        json.dump(result, f)
    os.replace(args.out + ".tmp", args.out)
    print("\n".join(result["insights"]))
    print(f"api_calls={result['api_calls']} tokens={len(result['tokens'])}", file=sys.stderr)


if __name__ == "__main__":
    main()
