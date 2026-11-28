"""Engine checks. Run: python3 -m unittest discover tests"""
import random
import unittest
from pathlib import Path

import config as C
from sim import agents, demand, engine, llm, run


def good_levers():
    return agents._base()


class Demand(unittest.TestCase):
    def test_shares_and_phone_sum_to_one(self):
        r = random.Random(1)
        for _ in range(200):
            v = {j: r.uniform(-5, 5) for j in C.FIRMS}
            s, phone = demand.shares(v, r.uniform(-5, 5))
            self.assertAlmostEqual(sum(s.values()) + phone, 1.0, places=9)

    def test_start_matches_the_segment_table_and_zone1(self):
        firms = {j: engine.new_firm(j) for j in C.FIRMS}
        units = {}
        for s in C.SEGMENTS:
            for z in C.ZONES:
                w = C.SEGMENT_SHARE[s] * (C.US_SHARE if z == "US" else 1 - C.US_SHARE)
                v = {j: demand.appeal(firms[j], s, z, engine.XI[j, s, z]) for j in C.FIRMS if firms[j]["last_launch"][s] is not None}
                within, _ = demand.shares(v, -1e9)
                units.update({(j, s, z): w * x for j, x in within.items()})
        for s, target in C.TARGET_SEGMENT_SHARES_2025.items():
            total = sum(target.values())
            for j in C.FIRMS:
                got = sum(units.get((j, s, z), 0.0) for z in C.ZONES) / C.SEGMENT_SHARE[s]
                self.assertAlmostEqual(got, target[j] / total, places=3)
        for j, t1 in C.TARGET_ZONE1_SHARES_2025.items():
            mine = {k: v for k, v in units.items() if k[0] == j}
            self.assertAlmostEqual(sum(v for k, v in mine.items() if k[2] == "US") / sum(mine.values()), t1, places=3)

    def test_subscriptions_follow_each_firms_rate(self):
        g = engine.Game(0, "Status quo", "With Starman", engine.SCENARIOS[0])
        g.step(2026, {j: agents._base() for j in C.FIRMS})
        self.assertEqual(g.firms["B"]["subs"], 0.0)                         # no subscription business
        f = engine.new_firm("A")                                            # GoPro's 2025 cameras bring the 10-K's 0.63M
        mix = {s: C.SEGMENT_SHARE[s] * C.TARGET_SEGMENT_SHARES_2025[s]["A"] * C.CAMERA_UNITS_2025 for s in C.SEGMENTS}
        new = sum(C.SUB_ATTACH[s] * u for s, u in mix.items()) * C.gopro["customers"]["subscription_rate"] * (1 + C.SUB_SW_BOOST * min(f["sw"], 100) / 100)
        self.assertAlmostEqual(new, 2.36 - C.SUB_RENEWAL * 2.36 / 0.93, delta=0.01)

    def test_rd_has_diminishing_returns_and_a_ceiling(self):
        g = engine.rd_gain
        self.assertAlmostEqual(g(88.8), 6 * __import__("math").log1p(88.8 / 40), delta=0.05)   # GoPro 2025: as before
        self.assertGreater(g(250) - g(125), g(500) - g(250))                # each doubling buys less
        self.assertLess(g(1e6), C.Q_GAIN + 1e-9)                            # no budget buys more than the ceiling

    def test_2025_levers_hold_every_brand_and_the_markets_quality_without_momentum(self):
        saved = engine.EFF
        engine.EFF = {y: engine.efficiencies(0.0) for y in C.YEARS}
        try:
            g = engine.Game(0, "Status quo", "With Starman", engine.SCENARIOS[0])
            g.shocks["rd"] = {k: 0.0 for k in g.shocks["rd"]}
            g.shocks["growth"][2026] = -C.GROWTH                           # brand is bought per buyer: keep the market's size
            before = {j: (g.firms[j]["q"], dict(g.firms[j]["brand"])) for j in C.FIRMS}
            levers = {}
            for j in C.FIRMS:                                               # each firm's 2025 spending, as a lever
                fin, lv = C.COMPANIES[j]["finances"], agents._base()
                lv.update(rd=fin["rd_spend"] / fin["revenue"], marketing=fin["marketing_spend"] / fin["revenue"], marketing_us=C.US_SHARE)
                lv["launches"] = {s: C.MOVES[C.NAMES[j]]["2025"]["launches"].get(k, 0) for s, k in C.SEGMENT_KEYS.items()}
                levers[j] = lv
            g.step(2026, levers)
            # one quality efficiency for all (27 Nov 2026): the market's quality holds, each firm drifts to what it pays for
            self.assertAlmostEqual(sum(g.firms[j]["q"] for j in C.FIRMS), sum(q for q, _ in before.values()), places=6)
            self.assertLess(g.firms["A"]["q"], before["A"][0])                 # GoPro's legacy quality fades
            for j in C.FIRMS:
                for z in C.ZONES:
                    self.assertAlmostEqual(g.firms[j]["brand"][z], before[j][1][z], places=6, msg=j)
        finally:
            engine.EFF = saved

    def test_launches_come_out_of_rd_and_segments_out_of_overheads(self):
        g = engine.Game(0, "Status quo", "With Starman", engine.SCENARIOS[0])
        lv = agents._base()
        base = g._apply("A", lv, 2026)[0]
        lv2 = dict(lv, launches={"EV": 1, "AE": 1, "PC": 0})
        g2 = engine.Game(0, "Status quo", "With Starman", engine.SCENARIOS[0])
        self.assertAlmostEqual(g2._apply("A", lv2, 2026)[0], base)          # R&D covers them: no extra spending
        self.assertLess(g2.firms["A"]["q"], g.firms["A"]["q"])               # but less R&D is left for quality
        rev = C.gopro["finances"]["revenue"]
        self.assertEqual(g.overheads("A", 2026, rev), C.gopro["finances"]["fixed_cost"])   # 2025 segments already paid
        g.firms["A"]["last_launch"]["AE"] = 2020                             # leaves a segment: saves its cost
        self.assertEqual(g.overheads("A", 2026, rev), C.gopro["finances"]["fixed_cost"] - C.SEGMENT_FIXED_COST)
        self.assertAlmostEqual(g.overheads("A", 2026, rev / 2), C.gopro["finances"]["fixed_cost"] * 0.75 - C.SEGMENT_FIXED_COST)

    def test_buyers_take_at_most_a_fifth_of_the_archive_a_year(self):
        g = engine.Game(0, "Status quo", "With Starman", engine.SCENARIOS[0])
        before = g.firms["A"]["archive"]
        lv = {j: agents._base() for j in C.FIRMS}
        lv["A"]["data"] = C.LEVERS["data"][1]
        g.step(2026, lv)
        self.assertGreaterEqual(g.firms["A"]["archive"], before * (1 - C.ARCHIVE_SOLD_MAX))

    def test_the_average_launch_is_worth_one(self):
        r = __import__("random").Random(3)
        draws = [engine.launch_hit(r.random(), r.gauss(0, 1)) for _ in range(200000)]
        self.assertAlmostEqual(sum(draws) / len(draws), 1.0, delta=0.01)
        self.assertAlmostEqual(engine.launch_hit(*engine.AVERAGE_LAUNCH), 1.0, places=9)   # what the replay uses

    def test_agents_see_their_accounts_and_cash_after_the_close(self):
        g = engine.Game(0, "Status quo", "With Starman", engine.SCENARIOS[0])
        g.step(2026, {j: agents._base() for j in C.FIRMS})
        row = next(r for r in reversed(g.log) if r["firm"] == "A")
        self.assertEqual(row["cash"], round(g.firms["A"]["cash"], 1))          # after the close, not before
        own = agents.view(g, "A")["your_company"]
        acc = own["last_year_accounts"]
        self.assertAlmostEqual(sum(acc["revenue"].values()) - sum(acc["costs"].values()), acc["profit"], delta=0.5)
        self.assertEqual(own["parent_money_used_so_far"], agents.cr(g.credit_used))   # the parent covers every loss
        self.assertIn(f"{agents.cr(C.LAUNCH_COST)} Cr to launch", agents.RULES)

    def test_momentum_fades_towards_the_balanced_start(self):
        steady = engine.steady_efficiencies()
        self.assertEqual(engine.EFF[2026], engine.efficiencies(C.MOMENTUM))   # 2026 keeps the fitted value
        for j in C.FIRMS:
            gaps = [abs(engine.EFF[y][j]["q"] - steady[j]["q"]) for y in C.YEARS]
            self.assertTrue(all(a >= b for a, b in zip(gaps, gaps[1:])), j)   # never further from balanced (all 0 at MOMENTUM 0)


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


    def test_rivals_pay_only_the_camera_share_of_a_group_budget(self):
        g = engine.Game(0, "Status quo", "Alone", engine.SCENARIOS[0])
        f = g.firms["C"]                           # group budget far above its camera revenue
        self.assertGreater(C.COMPANIES["C"]["finances"]["spending_budget"], f["revenue"])
        lv, _ = engine.clamp(good_levers())
        total, money, _ = g._apply("C", lv, 2026)
        share = lv["rd"] + lv["marketing"] + lv["scale"] + lv["data"]
        self.assertAlmostEqual(total, share * f["revenue"], places=6)                 # what the agent was told
        self.assertAlmostEqual(money["rd"], lv["rd"] * C.COMPANIES["C"]["finances"]["spending_budget"], places=6)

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
        g._finance_A(2028)                         # years without new financing: the rule on its own
        self.assertTrue(g.alive)
        g._finance_A(2029)
        self.assertFalse(g.alive)
        self.assertEqual((g.fail_year, g.fail_reason), (2029, "cash"))

    def test_a_year_back_above_resets_the_count(self):
        g = self.game()
        for year, cash in ((2028, 10.0), (2029, 100.0), (2030, 10.0)):
            g.firms["A"]["cash"] = cash
            g._finance_A(year)
        self.assertTrue(g.alive)

    def test_unpaid_debt_fails_at_once(self):
        g = self.game()
        g.debt = [[80.0, 2029]]
        g.firms["A"]["cash"] = 60.0
        g._finance_A(2029)
        self.assertEqual((g.alive, g.fail_reason), (False, "debt"))

    def test_refinance_rolls_debt_over_at_15_percent(self):
        g = self.game(refinance=True)
        g.debt = [[80.0, 2029]]
        g.firms["A"]["cash"] = 60.0
        g._finance_A(2029)
        self.assertTrue(g.alive)
        self.assertEqual(g.debt, [[80.0 * 1.15, 2030]])

    def test_starman_close_clears_debt_and_opens_credit(self):
        g = self.game("With Starman")
        g.debt = [[30.0, 2027]]
        g.firms["A"]["cash"] = 40.0
        g._finance_A(2026)
        self.assertEqual((g.debt, g.firms["A"]["cash"], g.credit_cap), ([], C.STARMAN_CASH_AFTER_CLOSE, C.STARMAN_CREDIT_LINE))
        g.firms["A"]["cash"] = -30.0               # a loss the parent covers
        g._finance_A(2027)
        self.assertEqual((g.firms["A"]["cash"], g.credit_used), (0.0, 30.0))


    def test_starman_closes_before_2026_debts_fall_due(self):
        g = engine.Game(0, "Status quo", "With Starman", engine.SCENARIOS[0])   # real debt: some due in 2026
        g.firms["A"]["cash"] = -80.0               # a bad 2026: the buyer still repays at closing
        g._finance_A(2026)
        self.assertTrue(g.alive)
        self.assertEqual((g.debt, g.firms["A"]["cash"]), ([], C.STARMAN_CASH_AFTER_CLOSE))

    def test_out_of_cash_and_credit_fails_at_once(self):
        g = self.game("With Starman")
        g._finance_A(2026)
        g.credit_cap = 50.0                        # a capped line (sensitivity): a loss bigger than it fails at once
        g.firms["A"]["cash"] = -(g.credit_cap + 30.0)
        g._finance_A(2027)
        self.assertEqual((g.alive, g.fail_year, g.fail_reason), (False, 2027, "empty"))

class WholeRun(unittest.TestCase):
    def test_every_cell_runs_and_outputs_match_mock_columns(self):
        games = run.build(1)
        run.play(games, "rules")
        self.assertEqual(len(games), len(C.STRATEGIES) * len(C.VERSIONS) * 8)
        mock_games = "strategy,version,scenario_id,scenario,ban,memory,ai,game,survived,fail_year,share_2030,cash_2030".split(",")
        mock_paths = "strategy,version,scenario_id,game,year,gopro_share,dji_share,insta_share,gopro_cash".split(",")
        self.assertTrue(set(mock_games) <= set(games[0].summary()))
        self.assertEqual(list(games[0].paths[0]), mock_paths)


class Force(unittest.TestCase):
    def test_forced_levers_leave_the_real_2026_alone(self):    # 27 Nov 2026: they replaced GoPro's real 2026 moves
        from sim import calibrate
        rows = run.play(run.build(1, strategies=("Status quo",), versions=("With Starman",), worlds={1}), "rules", force={"rd": 0.35})
        a = {r["year"]: r["rd"] for r in rows if r["firm"] == "A"}
        self.assertEqual(a[2026], engine.clamp(calibrate.levers("A", 2026))[0]["rd"])
        self.assertEqual(a[C.FIRST_DECISION_YEAR], 0.35)


class BestShot(unittest.TestCase):
    def test_search_never_does_worse_than_its_starting_plans(self):
        from sim import bestshot
        start = {y: agents._base() for y in bestshot.DECIDE}
        _, o = bestshot.search(False, starts=3, steps=10, tried=[start])
        self.assertGreaterEqual(bestshot.score(o), bestshot.score(bestshot.outcome(start)))


if __name__ == "__main__":
    unittest.main()


class AgentView(unittest.TestCase):
    """spec §3, §16: the agent never sees names, real years, countries or real dollar amounts."""
    def test_nothing_identifying_leaks_and_money_is_disguised(self):
        import json
        g = engine.Game(0, "Data first", "With Starman", engine.SCENARIOS[0])
        for _ in range(2):
            for j in C.FIRMS:
                text = json.dumps(agents.view(g, j))
                for word in ("GoPro", "DJI", "Insta360", "Starman", "US", "ROW", "China", "Thailand", "2025", "2026", "2027", "2030", "$"):
                    self.assertNotIn(word, text, f"{word} leaks into company {j}'s view")
                self.assertEqual("survival_rule" in agents.view(g, j), j == "A")
            g.step(g.year + 1, {j: engine.clamp(agents.rule_agent(g, j))[0] for j in C.FIRMS})
        v = agents.view(g, "C")
        self.assertAlmostEqual(v["your_company"]["cash"], round(g.firms["C"]["cash"] * C.MONEY_DISGUISE, 1))
        self.assertEqual(agents.view(g, "A")["rivals"]["Company B"]["last_annual_report"], "private company: not published")


class CompanyFiles(unittest.TestCase):
    def test_files_load_as_the_three_companies(self):
        self.assertEqual((C.gopro["code"], C.dji["code"], C.insta360["code"]), ("A", "B", "C"))
        self.assertEqual(engine.new_firm("A")["cash"], C.gopro["finances"]["cash"])

    def test_every_firm_starts_in_every_segment(self):
        g = engine.Game(0, "Status quo", "Alone", engine.SCENARIOS[0])   # GoPro's MAX2 (360°) is in the pro segment
        self.assertTrue(all(g.active(j, s, 2026) for j in C.FIRMS for s in C.SEGMENTS))

    def test_what_rivals_see(self):
        g = engine.Game(0, "Status quo", "Alone", engine.SCENARIOS[0])
        b_sees_a = agents.view(g, "B")["rivals"]["Company A"]
        self.assertEqual(len(b_sees_a["last_annual_report"]["debt"]), len(C.gopro["finances"]["debt"]))   # listed: debt public
        self.assertEqual(b_sees_a["subscribers_m"], C.gopro["customers"]["subscribers"])                  # announced publicly
        a_sees = agents.view(g, "A")["rivals"]
        self.assertEqual(a_sees["Company B"]["last_annual_report"], "private company: not published")
        self.assertNotIn("subscribers_m", a_sees["Company C"])                                             # not published
        self.assertNotIn(C.gopro["history"]["notes"][0], json_text(agents.view(g, "B")))                   # notes stay private


def json_text(v):
    import json
    return json.dumps(v, ensure_ascii=False)


class FakeApi:
    """Stands in for the Batches API: canned answers, chosen failures, no network, no spend."""
    GOOD = {"price_change": {"everyday": 0.0, "action": -0.05, "pro": 0.0}, "launches": {"everyday": 0, "action": 1, "pro": 0},
            "rd": 0.15, "rd_software": 0.3, "marketing": 0.1, "marketing_zone1": 0.33, "scale": 0.0, "data": 0.02,
            "direct_change": 0.0}

    def __init__(self, fail_first=(), fail_always=()):
        self.batches, self.fail_first, self.fail_always, self.seen = {}, set(fail_first), set(fail_always), set()

    def install(self, budget=10.0):
        from sim import llm
        self.saved = (llm.submit, llm.wait, llm.results, llm.load_env)
        llm.submit, llm.wait, llm.results, llm.load_env = self.submit, (lambda b, poll_seconds=60: None), self.results, (lambda: budget)
        return self

    def remove(self):
        from sim import llm
        llm.submit, llm.wait, llm.results, llm.load_env = self.saved

    def submit(self, requests):
        bid = f"batch{len(self.batches)}"
        self.batches[bid] = requests
        return bid

    def results(self, bid):
        out = {}
        for c, p in self.batches[bid].items():
            first = c not in self.seen
            self.seen.add(c)
            if c in self.fail_always or (first and c in self.fail_first):
                out[c] = {"answer": None, "usage": None, "error": "errored"}
                continue
            answer = dict(self.GOOD)
            if "reason" in p["output_config"]["format"]["schema"]["required"]:
                answer |= {"reason": "test reason", "other_ideas": "test idea"}
            out[c] = {"answer": answer, "usage": {"input_tokens": 1000, "output_tokens": 100}, "error": None}
        return out


class AiAgents(unittest.TestCase):
    def setUp(self):
        import tempfile
        self.dir = Path(tempfile.mkdtemp())

    def run_ai(self, api, games=None):
        games = games or run.build(1)
        api.install()
        try:
            ai = run.AiRun(self.dir, games, C.MODEL)
            return games, run.play(games, "ai", ai), ai
        finally:
            api.remove()

    def test_failed_answers_retry_once_then_fall_back(self):
        g0 = next(g for g in run.build(1) if g.version == "With Starman")   # alone can run out of funds in 2026
        y = C.FIRST_DECISION_YEAR                                           # 2026 is played with the real moves
        first, always = run.cid(g0, y, "B"), run.cid(g0, y, "C")
        api = FakeApi(fail_first=[first], fail_always=[always])
        games, decisions, ai = self.run_ai(api)
        self.assertEqual(sum(first in b for b in api.batches.values()), 2)                     # asked again in a recovery batch
        row = lambda j: next(r for r in decisions if r["year"] == y and r["firm"] == j and r["game"] == 1
                             and r["strategy"] == g0.strategy and r["version"] == g0.version and r["scenario_id"] == 1)
        self.assertNotIn("fallback", row("B")["corrections"])                                # recovered
        self.assertIn("fallback", row("C")["corrections"])                                   # failed twice
        self.assertTrue(any(r["reason"] == "test reason" for r in decisions))                # 1 game in 10 explains itself

    def test_resume_never_pays_twice(self):
        games, decisions, _ = self.run_ai(FakeApi())
        again = FakeApi()
        games2, decisions2, ai2 = self.run_ai(again)
        self.assertEqual(again.batches, {})                                                  # nothing resubmitted
        self.assertEqual([g.summary() for g in games], [g.summary() for g in games2])

    def test_budget_stops_before_spending(self):
        api = FakeApi().install(budget=0.0001)
        try:
            with self.assertRaises(SystemExit):
                run.AiRun(self.dir, run.build(1), C.MODEL).year(2026, run.build(1))
            self.assertEqual(api.batches, {})
        finally:
            api.remove()

    def test_cached_part_is_identical_and_prompts_are_short(self):
        texts = set()
        for s in C.STRATEGIES:
            g = engine.Game(3, s, "With Starman", engine.SCENARIOS[5])
            for j in C.FIRMS:
                system, user, schema, max_tokens = agents.prompt(g, j, with_reason=(j == "B"))
                texts.add(system[0]["text"])
                self.assertEqual(system[0]["cache_control"], {"type": "ephemeral"})
                self.assertLess(len(system[0]["text"]) + len(user), 4000 * 3)                # well under 4,000 tokens
        self.assertEqual(len(texts), 1)
        for word in ("GoPro", "DJI", "Insta360", "2026", "US", "China"):
            self.assertNotIn(word, agents.RULES)


class RealFinancing(unittest.TestCase):
    def test_2026_loans_bring_cash_and_debt(self):
        g = engine.Game(0, "Status quo", "Alone", engine.SCENARIOS[0])
        g.debt, g.firms["A"]["cash"] = [], 100.0
        g._finance_A(2026)
        self.assertAlmostEqual(g.firms["A"]["cash"], 140.0)
        self.assertEqual(sorted(g.debt), [[20.0, 2027], [20.0, 2028]])


class Report(unittest.TestCase):
    def test_report_from_a_small_run(self):
        import tempfile
        from sim import report
        tmp = Path(tempfile.mkdtemp())
        run_dir = tmp / "dryrun-test"
        run_dir.mkdir()
        games = run.build(2, strategies=("Status quo", "Data first"), worlds={1, 8})
        decisions = run.play(games, "rules")
        run.write_csv(run_dir / "games.csv", [g.summary() for g in games])
        run.write_csv(run_dir / "paths.csv", [r for g in games for r in g.paths])
        run.write_csv(run_dir / "decisions.csv", decisions)
        (run_dir / "metadata.json").write_text('{"mode": "dry-run", "games": 16, "games_per_cell": 2}')
        out = report.main(run_dir, tmp / "reports")
        text = (out / "report.md").read_text()
        self.assertIn("## Survival to 2030: GoPro alone", text)
        self.assertEqual(len(report.read(out / "table_alone.csv")), 2)          # one row per strategy played
        self.assertTrue((out / "paths.csv").exists())                           # dashboard input copied


class SentButNotSaved(unittest.TestCase):
    def test_resume_collects_a_sent_batch_instead_of_paying_again(self):
        import tempfile
        out = Path(tempfile.mkdtemp())
        games = run.build(1)
        api = FakeApi().install(budget=0.0001)          # already paid: the budget must not block collecting it
        try:
            ai = run.AiRun(out, games, C.MODEL)
            requests = {run.cid(g, 2026, j): llm.params(*agents.prompt(g, j)) for g in games for j in C.FIRMS}
            sent = api.submit(requests)                                         # sent, then the program died
            (out / "batches" / "2026.pending").write_text(sent)
            answers = ai.year(2026, games)
            self.assertEqual(list(api.batches), [sent])                         # nothing new submitted
            self.assertEqual(len(answers), len(requests))
            self.assertFalse((out / "batches" / "2026.pending").exists())
        finally:
            api.remove()

