# Exit Door — Solana Launchpad Tokens

**Still trading is not the same as being able to leave.**

We sample tokens born on Solana launchpads (pump.fun, Meteora DBC, Raydium
LaunchLab, Moonshot, LetsBonk) at ages 1/3/7/14/30 days and check their
current top pool: how many still trade, how many meet a survival bar, and how
many pass an **exit-door test** — selling a $10 / $100 / $1,000 position within
an estimated 10% price impact, with the payout fitting inside the pool's real
reserves and at least 10 unique traders in 24h on the top pool. Cohort-level exit rates at
retail position sizes, where exit can be assessed at all: non-pump.fun
bonding-curve tokens are unknown (see Method). (Not the only exit test in this
hackathon; the cohort framing is the point.)

Built for the CoinGecko x Superteam Long Tail hackathon (Analytics, Data &
Media track), from 1 Dec 2026. The exit-door test and survival definitions
were designed for this project; the snapshot pipeline and static frontend in
this repo were built during the hackathon window.

## Latest snapshot (11 Dec 2026, 10:47 UTC)

- 3,960 token-cohort observations across 25 launchpad × cohort cells; 825 tokens in the
  7d/30d explorer. Quality gate passed; 88/88 sampled pool accounts verified
  found to exist on Solana mainnet via RPC (existence only, not market-data
  correctness).
- pump.fun age 7d funnel (n=480): 3.5% traded in the last 24h → 1.0% alive
  (reserve ≥ $1,000 and volume ≥ $100) → 0.4% passed the $100 exit test
  (2 tokens). Exit $10: 0.4% (2 tokens). Exit $1,000: 0.
- pump.fun age 30d (n=231): 17.3% traded, 4.3% alive, 1.3% passed $100 exit
  (3 tokens). The higher 30d rates are conditional on pools the index still
  returns — see Limits. They are not evidence that tokens recover with age.
- Why our alive rate reads low: under the looser bar some survival
  dashboards use (reserve ≥ $1,000 and any 24h volume), pump.fun 7d alive
  would be 3.3% (16/480) and 30d 16.9% (39/231), instead of 1.0% and 4.3%.
  Same tokens, stricter bar.
- Non-pump exit at 7d: Meteora DBC 0/50 and Raydium LaunchLab 0/38 assessed
  passed $100 exit (1 Raydium token unknown). Most curve tokens are certain
  fails on the traded/trader gates; only gate-passing curve tokens are
  unknown. The previous snapshot's Raydium 7d "2.4% passed" was one false
  pass from the removed token-side proxy.
- Older cohorts for non-pump.fun launchpads return very few pools from the
  index (e.g. Meteora DBC 30d n=5), so those cells are labelled
  "insufficient data" in the UI and are never ranked.
- Fixing the impact model (virtual depth, below) barely moved the pump.fun
  7d headline: $100 exit stayed 2/480. The binding constraint is the trader
  gate (only 2 of 480 tokens had ≥10 top-pool traders in 24h, and both
  passed), then real reserves, not price impact. That is the finding.

Every number above is in `data/snapshot.json`; rerunning the pipeline below
regenerates the method on live data, so numbers will move. No sample or fabricated data is shipped.

## Run

```bash
cp .env.example .env        # put your CoinGecko Analyst key in CG_API_KEY
export CG_API_KEY=...       # or export it directly; never commit it
python3 -m unittest discover -s tests
python3 snapshot.py --slices 24   # writes data/snapshot.json (~700 API calls)
python3 -m http.server 8000       # open http://localhost:8000
```

The frontend is static and reads `data/snapshot.json`, so the demo works
without an API key. A STALE badge appears when the snapshot is over 12h old.

## Method

| Measure | Rule |
|---|---|
| Alive | top-pool reserve ≥ $1,000 and 24h volume ≥ $100 |
| Zombie | reserve ≥ $1,000 but 24h volume < $100 |
| Dead | reserve < $1,000 |
| Traded | last swap within 24h |
| Exit $S (estimate) | traded + ≥ 10 unique wallets in 24h on the top pool + impact S/(L+S) ≤ 10% + gross proceeds fit real other-side reserves. L = virtual/effective depth (below) |
| Exit unknown | top pool still a non-pump.fun bonding curve (Meteora DBC, Raydium LaunchLab, Moonshot, LetsBonk) and traded/trader gates pass: depth unknown, excluded from exit rates. Gate failures are certain fails. Cells with < 30 assessed or majority unknown show unknown/insufficient |

- Cohorts: pools born in a 24h window starting 1/3/7/14/30 days before the
  snapshot (the 7d cohort is 7–8 days old), sampled in 24 one-hour slices
  (first page per slice, 20 pools in this snapshot).
- Status is read per **token** from its current top pool, so graduated tokens
  are followed to their new AMM pool instead of being counted dead at the
  bonding curve.
- 95% Wilson intervals on alive and exit rates; cells with n < 30 are shown
  as insufficient data. Unknown values are never counted as dead or as exit
  passes; best/worst bounds are stored per level.
- Effective depth L: bonding curves price off virtual reserves. For
  pump.fun, L = price × (real token balance + 279.9M), where 279.9M is the
  published virtual token offset (1,073M virtual − 793.1M real at launch),
  so L is the virtual quote reserve in USD (pump.fun tokens whose
  supply/balance do not fit the published constants fall back to token-side
  value). For other launchpad curves
  (Meteora DBC, Raydium LaunchLab, Moonshot, LetsBonk) exit is **unknown**:
  CoinGecko does not expose their virtual depth and the token-side proxy
  understated impact in cross-validation, so those tokens count as neither
  pass nor fail and are excluded from exit rates (numerator and
  denominator); board cells with fewer than 30 assessed tokens show
  unknown/insufficient instead of a rate. A non-pump token is assessed only
  once its top pool is an AMM pool with real other-side liquidity, under
  the same model as a graduated pump.fun token (L = real other-side
  liquidity); a graduated flag alone is not enough if the top pool is
  still the curve. The payout gate is separate: proceeds
  must fit real other-side reserves, because a curve cannot pay out more
  than it holds.
- A run that fails the quality gate (coverage < 90% on a reportable cell)
  does not overwrite the snapshot.

## Why exits fail, traced tokens, downloads

- **Failure taxonomy** (first failing gate, counts sum to n sampled):
  pump.fun 7d at $100 exit — pass 2, not traded 463, too few traders 15,
  liquidity too thin 0, unknown 0 (n=480). At $1,000 the same cohort is
  pass 0, not traded 463, too few traders 15, liquidity too thin 2.
  The binding constraint at 7d is the trader gate, not price impact.
  pump.fun 30d at $100: pass 3, not traded 191, too few traders 35,
  liquidity too thin 2, unknown 0 (n=231).
- **Sensitivity**: the 5%/10%/20% impact toggle recomputes verdicts in the
  browser from snapshot depth, real other-side reserves, and trader counts.
  At 10% it reproduces the pipeline verdicts for every explorer token.
  pump.fun 7d $100 pass count is 2 at all three thresholds; 30d moves
  2 → 3 → 4. Headline rates stay at 10%.
- **Three traced tokens**, picked by rule from the snapshot (alive but
  fails $100 despite the trader gate; deepest $100 passer; graduated
  zombie), with Solscan links. No explorer token passes $1,000 exit.
- **Downloads**: cohort cells CSV, explorer tokens CSV, and the full
  snapshot JSON from the page, each carrying the snapshot timestamp and
  CoinGecko attribution. A copy-share-text button generates the funnel
  post from the snapshot numbers.

## Limits

- A sample, not a census. Each hourly slice takes the first page of pools in
  that hour (20 in this snapshot). Busy cells hit the cap exactly
  (480 = 24×20), so those samples cluster near hour
  boundaries, while small launchpads in older cohorts are whatever pools
  the index still returns. Cross-launchpad comparison mixes two sampling
  regimes and favours small launchpads. Wilson intervals assume random
  sampling, so true uncertainty is wider than shown.
- Age cohorts are separate birth days, not one cohort tracked over time.
  Traded share rises again at 14d/30d (pump.fun 17.0%/17.3% vs 3.5% at 7d)
  because the index returns far fewer, mostly still-active old pools.
  That is index thinning plus birth-day conditions, not recovery.
- Funnel stages are separate tests, not nested subsets: exit does not
  require alive, and alive does not require a trade in the last 24h.
- The pool index returns far fewer old pools for some launchpads. Rates are
  conditional on pools still returned, so older-cohort survival is likely
  overstated. Sample sizes are shown on the board for this reason.
- Point-in-time status at each age, not continuous tracking of one cohort.
- Price impact is a constant-product estimate on virtual depth, validated
  twice on 11 Dec 2026 (`qa/exit-door-validation.md`,
  `qa/exit-door-revalidation.md`, script `qa/validate_exit.py`). The first
  version used real other-side liquidity as depth and overstated $100
  impact on bonding curves by 66–91 points versus public Jupiter quotes.
  After the virtual-depth fix, $100 impact on SOL-quoted pump.fun curves
  landed within ~1.7–2.3 points of quoted impact; a second cross-validation
  on 10 fresh tokens found a wider 1.9–4.5 point gap on pump.fun curves, so
  modelled impact reads a few points optimistic (fees not modelled). On a
  graduated AMM pool it was 2.5% vs 2.7%
  quoted. Two caveats judges should know: (1) Jupiter quotes sales whose
  payout exceeds the curve's real reserves (notch/rope $100 quotes pay
  ~1.6 SOL from curves holding 0.69/0.06 SOL on-chain), so a quote is not
  proof of an executable exit; our real-reserve payout gate exists for
  exactly this. (2) Absence of a Jupiter route (`TOKEN_NOT_TRADABLE`) is
  not proof a token cannot be sold on its own curve; our exit flag means
  "passes the model at its top pool", not "has an aggregator route".
  The estimate also excludes fees, does not detect sell restrictions, and
  ignores routing through other pools. It is an estimate, not a trade quote.
- Non-pump curves are the weak spot. A second cross-validation on 10 fresh
  tokens (`qa/round2-cross-validation.md`) found the token-side proxy
  understates LaunchLab/DBC impact: ICEBOX passed our $100 test at 5.6%
  estimated impact but quoted 11.2% on Jupiter, and a Meteora DBC token
  with $1.01M token-side value modelled at ~0% impact versus 24.7% quoted.
  That is why non-pump curve exit is now unknown rather than estimated
  (decision 11 Dec 2026). The pump.fun headline mostly uses the
  virtual-reserve derivation; 113 of 711 pump.fun explorer tokens fall back
  to token-side value (none of them passes $100 exit, so the headline count
  is unaffected). The same round found the opposite error on a
  thin AMM top pool (Bunda: 27.1% modelled vs 8.0% quoted, because the
  aggregator routes through other pools).
- Reserve includes the token side of the pool, so alive/zombie can sit on
  almost no other-side liquidity (in the validation sample, a $91,274
  reserve held $23 on the other side). Alive is a survival bar, not proof
  of sellable liquidity.
- Where a non-pump exit rate exists at all (younger Meteora DBC cohorts),
  its denominator is only the assessed subset, mostly tokens that already
  graduated to an AMM. That subset is selected, not a cohort sample, so the
  rate is conditional and not comparable with the pump.fun cohort rate.
- Unique wallets are not unique people; wash trading can pass the trader gate.
- No claim is made about why a token stopped trading.

## How CoinGecko API is used

- `GET /api/v3/onchain/networks/solana/dexes` — validate launchpad DEX ids
- `GET /api/v3/onchain/networks/solana/new_pools` — endpoint check during build
- `GET /api/v3/onchain/pools/megafilter` — birth cohorts per launchpad
  (`networks=solana`, `dexes=…`, `pool_created_hour_min/max`)
- `GET /api/v3/onchain/networks/solana/tokens/multi/{addresses}` — top pool,
  reserve, other-side liquidity composition, 24h volume/traders, last trade,
  graduation status (`include=top_pools&include_composition=true&include_inactive_source=true`)

## How Solana is used

All market data is Solana onchain pool activity (network `solana`). A sample
of pool accounts is also checked directly on Solana mainnet with
`getMultipleAccounts`; the result is stored in `solana_rpc_check`.

## Screenshots

![Exit Door hero and pump.fun funnel](screenshots/hero-desktop.png)

![Exit Door full dashboard](screenshots/full-desktop.png)

![Exit Door on mobile](screenshots/hero-mobile.png)

Data powered by [CoinGecko API](https://www.coingecko.com/en/api/)
