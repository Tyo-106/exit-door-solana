import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import snapshot as s

NOW = 1_800_000_000

def row(**kw):
    base = {"last_trade": NOW - 60, "reserve": 5000.0, "volume_24h": 500.0,
            "counter_liq": 5000.0, "effective_liq": 5000.0, "traders": 50, "graduated": False}
    base.update(kw)
    return base

class TestStatus(unittest.TestCase):
    def test_alive(self):
        self.assertEqual(s.status(row()), "alive")
    def test_zombie(self):
        self.assertEqual(s.status(row(volume_24h=10.0)), "zombie")
    def test_dead(self):
        self.assertEqual(s.status(row(reserve=10.0, volume_24h=0.0)), "dead")
    def test_unknown_not_dead(self):
        self.assertIsNone(s.status(row(reserve=None)))
        self.assertIsNone(s.status(row(volume_24h=None)))

class TestClassify(unittest.TestCase):
    def test_exit_passes_with_deep_liquidity(self):
        f = s.classify(row(counter_liq=100_000.0, effective_liq=100_000.0), NOW)
        self.assertTrue(f["exit_1000"])
    def test_exit_100_fails_thin_liquidity(self):
        # impact 100/(500+100) = 16.7% > 10%
        f = s.classify(row(counter_liq=500.0, effective_liq=500.0), NOW)
        self.assertFalse(f["exit_100"])
        self.assertTrue(f["exit_10"])  # 10/510 = 2%
    def test_no_recent_trade_fails_all(self):
        f = s.classify(row(last_trade=NOW - 90000, counter_liq=100_000.0, effective_liq=100_000.0), NOW)
        self.assertFalse(f["traded"]); self.assertFalse(f["exit_10"])
    def test_missing_last_trade_unknown(self):
        f = s.classify(row(last_trade=None), NOW)
        self.assertIsNone(f["traded"]); self.assertIsNone(f["exit_100"])
    def test_few_traders_blocks_exit(self):
        f = s.classify(row(counter_liq=100_000.0, effective_liq=100_000.0, traders=3), NOW)
        self.assertFalse(f["exit_10"])

class TestVirtualDepth(unittest.TestCase):
    def test_pump_virtual_reserve_derivation(self):
        # notch-like curve: price x (real tokens + 279.9M offset) = virtual depth
        r = row(top_dex="pump-fun", price_usd=1.683580339e-6, supply=998_017_540.0,
                counter_liq=39.44, token_side_liq=1291.80)
        depth, method = s.effective_liquidity(r, 769_081_899.0)
        self.assertEqual(method, "pump_virtual_reserve")
        self.assertAlmostEqual(depth, 1766.0, delta=2.0)
        self.assertAlmostEqual(s.impact(100, depth), 0.0536, delta=0.001)
    def test_real_reserve_cap_blocks_unpayable_exit(self):
        # Impact passes on virtual depth, but $100 proceeds exceed real reserves.
        f = s.classify(row(counter_liq=39.44, effective_liq=1766.0), NOW)
        self.assertTrue(f["exit_10"]); self.assertFalse(f["exit_100"])
    def test_virtual_depth_passes_when_real_reserves_cover(self):
        f = s.classify(row(counter_liq=150.0, effective_liq=1766.0), NOW)
        self.assertTrue(f["exit_100"])
    def test_nonstandard_supply_falls_back_to_token_side(self):
        r = row(top_dex="pump-fun", price_usd=1.35e-6, supply=2.0e9,
                counter_liq=0.0, token_side_liq=955.69)
        depth, method = s.effective_liquidity(r, 790_834_139.0)
        self.assertEqual((depth, method), (955.69, "token_side_proxy"))
    def test_amm_uses_counter_liquidity(self):
        r = row(top_dex="pumpswap", graduated=True, counter_liq=3852.0, token_side_liq=4815.0)
        self.assertEqual(s.effective_liquidity(r, 208_000_000.0), (3852.0, "counter_liquidity"))
    def test_symbol_html_unescaped_at_source(self):
        token = {"id": "solana_X", "attributes": {"symbol": "L&amp;C", "name": "Bacon Egg &amp; Cheese"}}
        r = s.parse_token(token, None)
        self.assertEqual(r["symbol"], "L&C"); self.assertEqual(r["name"], "Bacon Egg & Cheese")
    def test_loose_alive_bar(self):
        sample = {"a": {}, "b": {}, "c": {}}
        tokens = {k: row() for k in sample}
        tokens["b"].update(volume_24h=5.0)    # loose alive, strict zombie
        tokens["c"].update(volume_24h=0.0)    # neither
        cell = s.summarize(sample, tokens, NOW)
        self.assertEqual(cell["alive_loose"]["count"], 2)
        self.assertEqual(cell["status"]["alive"]["count"], 1)

class TestStats(unittest.TestCase):
    def test_wilson_bounds(self):
        lo, hi = s.wilson(0, 100)
        self.assertEqual(lo, 0.0); self.assertGreater(hi, 0.0); self.assertLess(hi, 0.1)
    def test_num(self):
        self.assertEqual(s.num("12.5"), 12.5)
        self.assertIsNone(s.num(None)); self.assertIsNone(s.num("x"))

class TestNonPumpUnknown(unittest.TestCase):
    def test_nonpump_curve_depth_unknown(self):
        for dex in ("meteora-dbc", "raydium-launchlab", "moonshot", "letsbonk-fun"):
            r = row(top_dex=dex, price_usd=1e-6, supply=1e9,
                    counter_liq=5000.0, token_side_liq=9000.0)
            self.assertEqual(s.effective_liquidity(r, 500_000_000.0),
                             (None, "unknown_nonpump_curve"), dex)
    def test_nonpump_curve_unknown_even_if_graduated_flag(self):
        # Top pool still on the curve: graduated flag alone does not assess.
        r = row(top_dex="meteora-dbc", graduated=True, counter_liq=100_000.0,
                effective_liq=None, depth_method="unknown_nonpump_curve")
        f = s.classify(r, NOW)
        self.assertIsNone(f["exit_10"]); self.assertIsNone(f["exit_100"])
        self.assertIsNone(f["exit_1000"]); self.assertTrue(f["traded"])
    def test_nonpump_curve_known_fail_when_not_traded(self):
        # Depth is unknown, but no trade in 24h fails the exit test for sure.
        r = row(top_dex="raydium-launchlab", last_trade=NOW - 90000)
        f = s.classify(r, NOW)
        self.assertFalse(f["traded"]); self.assertFalse(f["exit_100"])
    def test_nonpump_curve_known_fail_few_traders(self):
        r = row(top_dex="meteora-dbc", traders=3, effective_liq=None)
        self.assertFalse(s.classify(r, NOW)["exit_100"])
    def test_nonpump_curve_unknown_only_when_gates_pass(self):
        r = row(top_dex="meteora-dbc", traders=50, effective_liq=None)
        self.assertIsNone(s.classify(r, NOW)["exit_100"])
    def test_nonpump_graduated_to_amm_assessed_like_pump(self):
        r = row(top_dex="meteora-damm-v2", graduated=True,
                counter_liq=100_000.0, token_side_liq=120_000.0)
        self.assertEqual(s.effective_liquidity(r, 1.0),
                         (100_000.0, "counter_liquidity"))
        r["effective_liq"] = 100_000.0
        self.assertTrue(s.classify(r, NOW)["exit_1000"])
    def test_unknown_excluded_from_rate(self):
        sample = {"a": {}, "b": {}, "c": {}}
        tokens = {
            "a": row(top_dex="meteora-damm-v2", graduated=True,
                     counter_liq=100_000.0, effective_liq=100_000.0),
            "b": row(top_dex="pumpswap", graduated=True,
                     counter_liq=100.0, effective_liq=100.0),
            "c": row(top_dex="meteora-dbc", effective_liq=None),
        }
        cell = s.summarize(sample, tokens, NOW)
        e = cell["levels"]["exit_100"]
        self.assertEqual((e["alive"], e["n"], e["unknown"]), (1, 2, 1))
        self.assertEqual(e["rate"], 0.5)
        self.assertAlmostEqual(e["bounds"][0], 1 / 3)
        self.assertAlmostEqual(e["bounds"][1], 2 / 3)
    def test_insights_skip_insufficient_assessed(self):
        sample = {str(i): {} for i in range(40)}
        tokens = {k: row(top_dex="meteora-dbc", effective_liq=None) for k in sample}
        cell = {"launchpad": "meteora-dbc", "cohort": "7d",
                **s.summarize(sample, tokens, NOW)}
        self.assertEqual(cell["levels"]["exit_100"]["n"], 0)
        self.assertFalse(any("meteora" in i for i in s.insights([cell])))
        q = s.quality([cell])
        self.assertTrue(any("unknown/insufficient" in w for w in q["warnings"]))


class TestFailureTaxonomy(unittest.TestCase):
    def test_first_failing_gate_order(self):
        self.assertEqual(s.failure_reason(row(last_trade=NOW - 90000, traders=0), NOW, 100),
                         "not_traded")
        self.assertEqual(s.failure_reason(row(traders=3), NOW, 100), "too_few_traders")
        self.assertEqual(s.failure_reason(
            row(counter_liq=500.0, effective_liq=500.0), NOW, 100), "liquidity_too_thin")
        self.assertEqual(s.failure_reason(
            row(counter_liq=100_000.0, effective_liq=100_000.0), NOW, 100), "pass")
        self.assertEqual(s.failure_reason(
            row(top_dex="meteora-dbc", effective_liq=None), NOW, 100), "unknown")
        self.assertEqual(s.failure_reason(row(last_trade=None), NOW, 100), "unknown")
    def test_taxonomy_sums_to_sampled(self):
        sample = {"a": {}, "b": {}, "c": {}, "d": {}}
        tokens = {
            "a": row(counter_liq=100_000.0, effective_liq=100_000.0),
            "b": row(last_trade=NOW - 90000),
            "c": row(traders=2),
            # d missing from tokens: counts as unknown, never dropped
        }
        cell = s.summarize(sample, tokens, NOW)
        tax = cell["taxonomy"]["exit_100"]
        self.assertEqual(sum(tax.values()), 4)
        self.assertEqual((tax["pass"], tax["not_traded"], tax["too_few_traders"],
                          tax["unknown"]), (1, 1, 1, 1))


if __name__ == "__main__":
    unittest.main()
