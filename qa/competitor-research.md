# Competitor research — Superteam Long Tail, Analytics track

Checked: 11 Dec 2026 (WIB), public sources only. No login, no bypass, no
competitor code run.

Research question: among publicly visible Long Tail Analytics projects, which
themes are crowded, how crowded is the exit/slippage angle, and where can
Solana Launchpad Survival Atlas + exit-door test ($10/$100/$1,000, static
snapshot, 3,989 tokens, pump.fun 7d alive 1.0%) differentiate before
15 Dec 2026?

## Answer first

1. **Survival is crowded and the name collides.** At least four publicly
   visible Analytics projects do launchpad/liquidity survival, and one is
   literally named "Launchpad Survival Atlas". Survival alone will read as
   idea #1 from the listing, executed like everyone else.
2. **Exit is not unique in the hackathon, but the cohort version looks open
   in Analytics.** No publicly found Analytics project headlines "what share
   of a launch cohort can still exit $10/$100/$1,000". Exit checks do exist
   in other tracks as per-token tools (AI Agents, Seeker), with larger sizes
   ($100–$10,000). So: never claim "only exit test"; claim the cohort-level,
   small-position, by-launchpad-by-age framing.
3. **Breadth is the other arms race** (narrative + wallet lens + embeds +
   share cards in one app). Do not chase breadth. Win on one sharp funnel:
   traded → alive → can actually exit, with failure reasons, downloadable
   data, and three traced tokens.

## Evidence boundary (read before quoting)

- The listing page text fetched 11 Dec 2026 contains the track description,
  five starter ideas, judging criteria, and submission requirements, but
  **no public submission list and no submission count** in the readable text.
  The brief's "351 submissions" figure could not be re-verified from the
  public page text. Source:
  https://superteam.fun/earn/listing/long-tail-analytics-data-and-media-with-coingecko-data/
- Everything below is therefore a **public-web sample**: GitHub repos and
  project pages that self-declare Long Tail / Analytics and are indexed by
  search. Repos may never be submitted, may switch tracks, or may have
  changed since the search crawl (crawls were 15 hours to 8 days old at
  check time). Private, unindexed, or not-yet-pushed submissions are
  invisible to this method — with hundreds of claimed submissions, the true
  field is much larger than this sample.
- X search (`site:x.com coingecko_api superteam "Long Tail"`) returned no
  results, so build-in-public posts could not be mapped. That is a search
  limitation, not proof nobody posted.
- Competitor features are as stated in their READMEs/pages. I did not run
  their code or verify their live demos end to end (one project page,
  AfterLaunch, was read directly). Treat feature claims as self-reported.
- Judging lens from the listing: usefulness, CoinGecko data at work,
  execution/README runnability, Solana integration, design/demo, and for
  this track "is the insight original and accurate, and would people share
  it?" The five starter ideas (survival, narrative rotation, chart embeds,
  treasury risk, daily recap) predict where the crowd goes.

## Theme map (public Analytics sample, 11 Dec 2026)

Counts are distinct publicly found projects mentioning the theme; projects
often span several themes. This is a sample, not a census.

| Theme | Public examples found | Crowding |
|---|---|---|
| Launchpad / liquidity survival | 4 (gitgit-ui, spotlesssoul, SolAtlas, AfterLaunch) | High — direct collision |
| Narrative / sector rotation | 5 (AlfaX, Auroar, SolAtlas, SolPulse, Solana Garden) | High |
| Daily recap / shareable media (X thread, PNG/SVG card, Markdown) | 4 (Long Tail Daily, AlfaX, SolPulse, SolAtlas) | High |
| Trending pools / movers pulse | 3+ (Long Tail Daily, AlfaX, SolPulse) | High, usually a section not the headline |
| Holder concentration / security drilldown | 2 (SolPulse, SolAtlas) | Medium |
| Wallet lens (paste wallet → exposure) | 3 (AlfaX, Auroar, SolAtlas) | Medium-high |
| Embeds for writers | 1 strong (SolAtlas) + listing idea #3 | Medium, likely more unindexed |
| Tokenized stocks spotlight | 2 (Long Tail Daily, PotBot/Solana Garden) | Medium |
| Treasury company risk | 0 dedicated found (only a secondary "Treasury Pot" mention in PotBot) | Low in sample — but off our concept |
| Cohort exit-door test ($10/$100/$1,000 by launchpad × age) | 0 found in Analytics sample | **Open in sample** |
| Per-token exit/slippage check (other tracks) | 3 (xgbtxy AI Agents, Bagcheck Seeker, Gecko Sentinel alerts) | Crowded outside Analytics |

## Closest competitors

### Survival (direct)

- **gitgit-ui/launchpad-survival-atlas** — same name, same headline question.
  763-token recorded cohort; Dec 1 cohort 2.3% alive at 7d (11/474) with
  alive = liquidity ≥ $1,000 and 24h volume > $0; Pump.fun 2.5% (10/394) at
  7d. Strengths to respect: sensitivity at $100/$10,000 liquidity, three
  hand-traced launches (survivor / graduate / dead), CSV+JSON download,
  hand-verification table, honest index-thinning limits, screenshots, demo
  script. No exit test.
  https://github.com/gitgit-ui/launchpad-survival-atlas
- **spotlesssoul/solana-launch-survival** — Analytics survival dashboard,
  free APIs (CoinGecko Demo + GeckoTerminal), daily snapshot pipeline,
  liquidity tiers, prevalence by age with Wilson CIs, cohort comparison,
  generated insights with method+limitation, token/pool explorers. Honest
  caveat: true 7d liquidity survival only measurable 12 Dec, 30d on 4 Jan.
  CoinGecko is market context; pool data is GeckoTerminal. No exit test.
  https://github.com/spotlesssoul/solana-launch-survival
- **SolAtlas (narcospedllar011/solatlas)** — breadth play: survival cohort
  study + narrative rotation + wallet story + writer embeds/PNG/Markdown,
  live demo and walkthrough video already linked. Survival sampling is
  live new/trending/top-reserve pools (35–55 mints cross-audited), not a
  large birth cohort. No exit test.
  https://github.com/narcospedllar011/solatlas
- **AfterLaunch** — survival leaderboard per launchpad, survival curves
  days 0–30, liquidity half-life, per-token drill-down with day of death,
  weekly Survival Report generator, megafilter cohort intake. Alive =
  ≥ $1,000 liquidity and ≥ 1 trade that day. No exit test.
  https://wandicavtiaa-eng.github.io/afterlaunch/

### Narrative / recap / media (adjacent, shareability benchmark)

- **AlfaX Solana Narrative Radar** — 12 narratives, rotation board, movers,
  onchain pulse, daily recap PNG + X thread + Markdown, wallet lens, live
  demo. https://github.com/alfaxblackhat826-cpu/solana-narrative-radar
- **Auroar Solana Narrative Rotation — Weekly** — 12 baskets, 35-day share
  chart, auto weekly brief with endpoint-traced figures, wallet lens, live
  demo + 53s captioned video.
  https://github.com/Auroar917519/solana-narrative-rotation-weekly
- **Long Tail Daily** — daily recap generator: movers, volume shifts,
  tokenized-stocks spotlight, auto X thread. Idea #5 executed plainly.
  https://github.com/azkaanugrah30-debug/long-tail-daily
- **SolPulse Atlas** — liquidity rotation + holder concentration (top-5/10,
  HHI) + shareable SVG cards + CSV/JSON export, demo video in repo.
  https://github.com/joyy28879-netizen/solpulse-analytics
- **Solana Garden (YD811/potbot-v2)** — narratives as plants, each narrative
  buyable as a basket; existing product with new Long Tail features, judges
  page. Strong design/story, different game.
  https://github.com/YD811/potbot-v2

### Exit angle outside Analytics (why "unique" is unsafe)

- **xgbtxy/coingecko-longtail-agent** (AI Agents) — 3-tier exit depth
  $500/$2,500/$10,000 via Jupiter quotes, maxSafeExitUsd, paper-vs-real
  ratio. https://github.com/xgbtxy/coingecko-longtail-agent
- **Bagcheck** (Seeker) — "Can you actually sell it?": price impact of
  selling $100/$1K/$10K, constant-product estimate across DEX liquidity,
  plus freeze/mint/holder checks. Closest method cousin; per-token, mobile.
  https://github.com/Mattbusel/bagcheck
- **Gecko Sentinel** (AI Agents) — wallet watcher with thin-liquidity /
  exit-risk alerts. https://github.com/AkiraRyukyuu/gecko-sentinel

## Where we actually differ (vs the public sample)

- **Cohort exit funnel**: traded 3.8% → alive 1.0% → $100-exit 0.4% for
  pump.fun 7d (n=480) is a sharper, more shareable story than alive% alone,
  and nobody in the Analytics sample tells it.
- **Small-position sizes** ($10/$100/$1,000) fit retail reality; other-track
  exit tools start at $100–$500 and go to $10,000.
- **Stricter alive bar** (volume ≥ $100, not > $0 / ≥ 1 trade) plus a
  ≥10 unique-trader gate on exit. Must be stated loudly, or judges compare
  our 1.0% with gitgit-ui's 2.3% and read ours as "wrong".
- **Sample size**: 3,989 tokens / 25 cells vs 763 (gitgit-ui) and ~35–55
  mints (SolAtlas cohort audit). Say n everywhere; it is a real edge.
- **Statistical honesty**: Wilson intervals, n<30 = insufficient data, no
  launchpad ranking when intervals overlap, index-thinning limits. Matches
  the best competitors; keep it, it is table stakes at the top.
- **Graduation-aware**: status from current top pool, so graduated tokens
  are not counted dead at the bonding curve. gitgit-ui does this too;
  prevalence-style dashboards may not.

Weak spots vs sample: no traced token stories yet, no data download, no
share card/copy, no screenshots in README, static snapshot vs rivals'
"live" framing, single-question depth vs SolAtlas/AlfaX breadth, and the
name collision with gitgit-ui.

## Recommendations, priority order (doable before 15 Dec 2026)

### P0 — positioning (copy, hours not days)

1. **Rename or re-headline so "Exit Door" leads.** A same-named competitor
   exists. Keep Atlas as subtitle if Tyo wants, but the product name,
   page title, README H1, and demo hook should lead with the exit question,
   e.g. "Exit Door: still trading is not the same as being able to leave".
   [Needs Tyo decision: final name]
2. **Hero funnel, one screen**: for pump.fun 7d (and a launchpad/age
   switcher): 480 sampled → 3.8% traded → 1.0% alive → 0.4% pass $100
   exit. One number a judge can repeat. Put the alive definition and n
   directly under it.
3. **Definition comparison strip** in UI + README: our alive bar vs the
   looser common bar (≥$1,000 + any trade), and what our rate would be
   under the looser bar if computable from the snapshot. Pre-empts the
   "why is your number lower" question and turns strictness into rigor.
4. **Never claim unique/first exit test.** Claim: cohort-level exit rates
   by launchpad and age at retail sizes. Accurate against the sample and
   safe against unindexed submissions.

### P1 — features that deepen the one question (1–2 days)

5. **Exit-failure taxonomy**: for each cell, split failures into
   not-traded / too-few-traders / liquidity-too-thin. This is the insight
   layer judges ask for ("show what the numbers mean") and no sampled
   rival shows it. Data already in snapshot fields.
6. **Three traced tokens from our own snapshot**: (a) alive but fails $100
   exit, (b) passes $1,000 exit, (c) graduated yet zombie/dead. Address,
   launchpad, age, reserve, volume, traders, exit verdicts, Solscan link.
   Mirrors gitgit-ui's strongest storytelling move, with our twist.
7. **Downloadable data**: CSV/JSON of cohort cells + explorer rows, plus a
   copy-share-text button (one post, numbers generated from snapshot, with
   attribution). Cheap, matches SolPulse/gitgit-ui, feeds the "would
   people share it" criterion. A static PNG card is optional if time.
8. **Sensitivity toggle**: exit impact threshold 5%/10%/20% recomputed
   client-side from snapshot liquidity, so the headline is not one cutoff.
   (Alive-bar sensitivity if fields allow.)

### P1 — demo/README execution (judging criteria, not decoration)

9. README: 2–4 screenshots, hero funnel numbers, definition table,
   "How CoinGecko API is used" / "How Solana is used" (already drafted),
   limits incl. index thinning and constant-product estimate, run steps
   verified from a clean clone. Remove "screenshots to add" before submit.
10. Demo video ≤3 min structured as: hook funnel (20s) → board + failure
    taxonomy (60s) → traced token alive-but-can't-exit (40s) →
    methodology/download (30s) → who it is for + live link (20s).
    [Needs Tyo decision: voice/face, recording, upload channel]
11. Refresh snapshot as close to submission as practical; keep the STALE
    badge and timestamp. Rivals advertise "live"; our answer is dated,
    reproducible, keyless. Say exactly that.

### P2 — only if P0/P1 done

12. Embeddable headline card (`?embed=1` funnel) for writers — idea #3
    flavour without building a media studio.
13. Weekly report Markdown export generated from snapshot.
14. Jupiter quote cross-check on a handful of explorer tokens to validate
    the constant-product estimate. Valuable but scope/API risk; only with
    Tyo approval and a hard timebox. [Needs Tyo decision]

### Explicitly do not add

- Narrative rotation, trending/movers sections, holder-concentration
  inspector, wallet lens, treasury tracker. All crowded in the sample,
  none sharpen the exit question, each costs demo time.

## Decisions for Tyo

- Final product name (name collision is real).
- Deploy host + live demo URL; submit himself before deadline.
- Demo video voice/face and upload channel; optional X build-in-public
  post tagging @coingecko_api and @superteam (listing suggests it).
- Whether to approve the optional Jupiter cross-check (P2 #14).

## Sources (checked 11 Dec 2026)

- Listing: https://superteam.fun/earn/listing/long-tail-analytics-data-and-media-with-coingecko-data/
- https://github.com/gitgit-ui/launchpad-survival-atlas
- https://github.com/spotlesssoul/solana-launch-survival
- https://github.com/narcospedllar011/solatlas
- https://wandicavtiaa-eng.github.io/afterlaunch/
- https://github.com/alfaxblackhat826-cpu/solana-narrative-radar
- https://github.com/Auroar917519/solana-narrative-rotation-weekly
- https://github.com/azkaanugrah30-debug/long-tail-daily
- https://github.com/joyy28879-netizen/solpulse-analytics
- https://github.com/YD811/potbot-v2
- https://github.com/xgbtxy/coingecko-longtail-agent
- https://github.com/Mattbusel/bagcheck
- https://github.com/AkiraRyukyuu/gecko-sentinel
- Local brief and README: ~/workspace/superteam/long-tail-brief.md,
  ~/workspace/superteam/solana-launchpad-survival-atlas/README.md
