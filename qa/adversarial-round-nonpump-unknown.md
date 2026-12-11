# Adversarial round after non-pump unknown (11 Dec 2026)

Scope: judge-angle attack after marking non-pump bonding-curve exit unknown
and rerunning the snapshot (10:41 UTC, 694 API calls). Fixes applied where a
claim was proven misleading or ambiguous; no deploy/commit/push/submit.

## Found and fixed

1. Intro (UI + README) promised "cohort-level exit rates by launchpad and
   age" although non-pump curve exit is now unknown. Qualified: rates only
   where exit can be assessed.
2. Assessed-subset selection bias was not disclosed. Where a non-pump exit
   rate exists (younger Meteora DBC cohorts), the denominator is mostly
   graduated AMM tokens, a selected subset, not comparable with the pump.fun
   cohort rate. Added to UI Limits and README Limits.
3. Pump.fun nonstandard-supply fallback to token-side value was not
   disclosed in UI/README method. Added.
4. Cohort age ambiguity: "age 7d" is a 24h birth window, tokens are 7-8
   days old. Disclosed in UI sampling and README cohorts.
5. Median reserve (alive) displayed a $1,014,353 "median" from n=1
   (Meteora DBC 7d). Board now suppresses the median below 5 alive tokens.
6. "Graduated" column counted the launchpad flag (13) while only 11 were
   assessable, inviting a mismatch attack. Header renamed "Graduated
   (flag)"; method already states the flag alone does not assess.
7. README method table had no unknown row. Added.
8. Insights said nothing about non-pump cells. Pipeline now states exit is
   reportable only for launchpads with at least 30 assessed tokens
   (pump.fun at 7d and 30d in this snapshot). Snapshot insights regenerated
   from existing cells, no API rerun.

## Checked and clean

- Every cell: rate = k/n, unknown = sampled - n, bounds arithmetic, status
  counts/rates sum, found <= sampled. No errors.
- Explorer (7d/30d) recomputed against cells: exit k/n and status counts
  match for every launchpad/cohort; no duplicate token addresses; no
  unknown status in explorer.
- No non-pump curve token in explorer carries an exit verdict.
- Hero/board/insights/README numbers agree with the 10:41 UTC snapshot
  (pump.fun 7d 2.7% traded, 1.0% alive, 0.4% exit $100, 2/480; 30d 17.5%,
  4.4%, 1.3%, 3/229).
- UI interactions (headless Chrome, desktop 1440 + mobile 390): cohort and
  size toggles, launchpad filter, search; no page errors, no horizontal
  overflow. Screenshots: nonpump-unknown-desktop-1440.png,
  nonpump-unknown-mobile-390.png.
- Attribution present in UI footer, freshness line, README, and snapshot
  metadata. No API key pattern in repo files.
- 24 unit tests pass, including 6 new non-pump unknown tests.

## Known, not fixed here

- README screenshots section still a placeholder for the live demo
  (pre-submit task, stated honestly in README).
- Quality warnings list in the UI is long (20 items); accurate but noisy.
- Snapshot ages: refresh close to submission as planned.

## Independent audit findings, then fixed (same day)

An independent read-only audit found the biggest remaining error: blanket
unknown swallowed certain fails. 96 of 99 unknown explorer tokens had
traders < 10, so they fail the exit test whatever the depth. Fixed:
non-pump curve tokens failing the traded/trader gates are counted as fails;
only gate-passing curve tokens are unknown (3 in the final explorer).
Snapshot rerun again (10:47 UTC, 694 calls). Meteora DBC 7d exit is now a
determined 0/50 and Raydium LaunchLab 0/38 assessed with 1 unknown, instead
of unknown/insufficient. Bounds are consistent with the gates again.

Also fixed from that audit: reportable threshold now also requires unknowns
not in the majority; insights denominator wording; pump.fun fallback
magnitude disclosed (113/711 explorer tokens, none passes $100); validation
gap quoted from both rounds (1.7-2.3 and 1.9-4.5 points, model optimistic),
ICEBOX attributed to round 2; "Wilson intervals everywhere" softened to
alive/exit; Run instructions now work (.env is read, default --slices 24);
hardcoded 480 and "newest 20" wording removed; graduated flag defined and
pump.fun tokens still on the curve use the curve model even if the flag is
set; top-pool qualifier on trader gate; token-cohort observations wording;
RPC existence-only wording; trader gate named the binding constraint;
coverage checked for small cells too; dead status certain when reserve is
below the bar even if volume is missing; dead code removed.

Not fixed: megafilter default filters are undocumented by the API response
we receive (unknown risk); JSON level count field is still named "alive"
for every level; README screenshots placeholder remains for the live demo.
