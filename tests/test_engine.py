"""Engine checks. Run: python3 -m unittest discover tests"""
import random
import unittest

import config as C
from sim import agents, demand, engine, run


def good_levers():
    return agents._base()


class Demand(unittest.TestCase):
    def test_shares_and_phone_sum_to_one(self):
        r = random.Random(1)
        for _ in range(200):
            v = {j: r.uniform(-5, 5) for j in C.FIRMS}
            s, phone = demand.shares(v, r.uniform(-5, 5))
            self.assertAlmostEqual(sum(s.values()) + phone, 1.0, places=9)

    def test_start_matches_jiqian_2025(self):
        firms = {j: engine.new_firm(j) for j in C.FIRMS}
        total = sum(C.TARGET_SHARES_2025.values())
        agg = {j: 0.0 for j in C.FIRMS}
        for s in C.SEGMENTS:
            for z in C.ZONES:
                w = C.SEGMENT_SHARE[s] * (C.US_SHARE if z == "US" else 1 - C.US_SHARE)
                within, _ = demand.shares({j: demand.appeal(firms[j], s, z, engine.XI[j]) for j in C.FIRMS}, -1e9)
                for j in C.FIRMS:
                    agg[j] += w * within[j]
        for j in C.FIRMS:
            self.assertAlmostEqual(agg[j], C.TARGET_SHARES_2025[j] / total, places=3)


class Levers(unittest.TestCase):
    def test_out_of_range_is_clamped_and_logged(self):
        lv = good_levers()
        lv["rd"], lv["price_change"]["EV"] = 0.9, -0.5
        lv["launches"] = {"EV": 3, "AE": 2, "PC": 0}
        clean, fixes = engine.clamp(lv)
        self.assertEqual(clean["rd"], C.LEVERS["rd"][1])
        self.assertEqual(clean["price_change"]["EV"], C.LEVERS["price_change"][0])
        self.assertEqual(sum(clean["launches"].values()), C.LEVERS["launches"][1])
        self.assertEqual(len(fixes), 4)            # rd, price, and two launches dropped

    def test_overspending_is_cut_in_proportion(self):
        g = engine.Game(0, "Status quo", "Alone", engine.SCENARIOS[0])
        g.firms["A"]["cash"] = -600.0              # cash + expected revenue ≈ 50
        lv, _ = engine.clamp({**good_levers(), "rd": 0.35, "marketing": 0.25})
        total, money, note = g._apply("A", lv, 2026)
        self.assertTrue(note.startswith("budget cut"))
        cap = g.firms["A"]["cash"] + g.firms["A"]["revenue"]   # spec §4: cash + expected revenue
        self.assertAlmostEqual(total, cap, places=6)           # cut to exactly the cap


class Luck(unittest.TestCase):
    def test_same_seed_same_game(self):
        a, b = run.build(1), run.build(1)
        run.play(a, "rules")
        run.play(b, "rules")
        self.assertEqual([g.summary() for g in a], [g.summary() for g in b])
        self.assertEqual([g.paths for g in a], [g.paths for g in b])

    def test_game_k_meets_the_same_luck_in_every_cell(self):
        s1 = engine.Game(7, "Status quo", "Alone", engine.SCENARIOS[0]).shocks
        s2 = engine.Game(7, "Data first", "With Starman", engine.SCENARIOS[7]).shocks
        self.assertEqual(s1, s2)
        self.assertNotEqual(s1, engine.Game(8, "Status quo", "Alone", engine.SCENARIOS[0]).shocks)


class Survival(unittest.TestCase):
    def game(self, version="Alone", refinance=False):
        g = engine.Game(0, "Status quo", version, engine.SCENARIOS[0], refinance)
        g.debt = []
        return g

    def test_one_year_below_is_a_warning_two_is_failure(self):
        g = self.game()
        g.firms["A"]["cash"] = 10.0
        g._finance_A(2026)
        self.assertTrue(g.alive)
        g._finance_A(2027)
        self.assertFalse(g.alive)
        self.assertEqual((g.fail_year, g.fail_reason), (2027, "cash"))

    def test_a_year_back_above_resets_the_count(self):
        g = self.game()
        for year, cash in ((2026, 10.0), (2027, 100.0), (2028, 10.0)):
            g.firms["A"]["cash"] = cash
            g._finance_A(year)
        self.assertTrue(g.alive)

    def test_unpaid_debt_fails_at_once(self):
        g = self.game()
        g.debt = [[80.0, 2026]]
        g.firms["A"]["cash"] = 60.0
        g._finance_A(2026)
        self.assertEqual((g.alive, g.fail_reason), (False, "debt"))

    def test_refinance_rolls_debt_over_at_15_percent(self):
        g = self.game(refinance=True)
        g.debt = [[80.0, 2026]]
        g.firms["A"]["cash"] = 60.0
        g._finance_A(2026)
        self.assertTrue(g.alive)
        self.assertEqual(g.debt, [[80.0 * 1.15, 2027]])

    def test_starman_close_clears_debt_and_opens_credit(self):
        g = self.game("With Starman")
        g.debt = [[30.0, 2027]]
        g.firms["A"]["cash"] = 40.0
        g._finance_A(2026)
        self.assertEqual((g.debt, g.firms["A"]["cash"], g.credit_cap), ([], C.STARMAN_CASH_AFTER_CLOSE, C.STARMAN_CREDIT_LINE))
        g.firms["A"]["cash"] = -30.0               # a loss the parent covers
        g._finance_A(2027)
        self.assertEqual((g.firms["A"]["cash"], g.credit_used), (0.0, 30.0))


class WholeRun(unittest.TestCase):
    def test_every_cell_runs_and_outputs_match_mock_columns(self):
        games = run.build(1)
        run.play(games, "rules")
        self.assertEqual(len(games), len(C.STRATEGIES) * len(C.VERSIONS) * 8)
        mock_games = "strategy,version,scenario_id,scenario,ban,memory,ai,game,survived,fail_year,share_2030,cash_2030".split(",")
        mock_paths = "strategy,version,scenario_id,game,year,gopro_share,dji_share,insta_share,gopro_cash".split(",")
        self.assertTrue(set(mock_games) <= set(games[0].summary()))
        self.assertEqual(list(games[0].paths[0]), mock_paths)


if __name__ == "__main__":
    unittest.main()
