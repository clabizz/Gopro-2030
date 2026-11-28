"""The referee's verdict goes back into the engine state, and the agents' prompts are built from it. No API calls."""
import json
import tempfile
import unittest
from pathlib import Path

import config as C
from sim import agents, calibrate, engine, llm, referee, run


def echo(g, year):
    return echo_from(referee.situation(g, year, {j: agents._base() for j in C.FIRMS}))


def echo_from(s):
    """A referee answer that keeps every company as it was, B's cash 7 lower than its profit implies."""
    firms = {}
    for j, f in s["state"].items():
        firms[j] = {k: f[k] for k in ("cash", "revenue", "profit", "rd_spend", "mkt_spend", "units", "price", "cost_index",
                                      "quality", "software", "novelty", "brand", "retail_share", "subscribers_m",
                                      "archive_hours_m", "market_share")}
        firms[j].update(cash=f["cash"] + f["profit"], report=f"note for {j}",
                        accounts={"hardware": f["revenue"], "subscriptions": 0, "data": 0, "government": 0, "cogs": 0, "spend": 0})
    firms["B"]["cash"] -= 7
    return {"firms": firms, "public_news": "quiet year", "referee_notes": "",
            "company_A_finance": {**s["company_A_finance"], "failed": False, "fail_reason": ""}}


class Referee(unittest.TestCase):
    def test_verdict_feeds_next_prompt(self):
        g = referee.RefereeGame(0, "Status quo", "Alone", engine.SCENARIOS[0])
        engine.Game.step(g, 2026, {j: calibrate.levers(j, 2026) for j in C.FIRMS})   # the engine's 2026, no API
        g.alive = True                                  # the engine sinks A Alone in 2026; the referee plays on here
        out = echo(g, 2027)
        out["firms"]["A"]["market_share"] = 12.5
        referee.apply(g, 2027, out, {j: agents._base() for j in C.FIRMS})
        self.assertEqual(g.year, 2027)
        self.assertEqual(g.paths[-1]["gopro_share"], 12.5)
        self.assertEqual(len([r for r in g.log if r["year"] == 2027]), 3)
        self.assertIn("cash off by -7.0", next(r for r in g.log if r["year"] == 2027 and r["firm"] == "B")["note"])
        view = agents.view(g, "A")                      # next year's prompt builds from the referee's state
        self.assertEqual(view["year"], "Year 3")
        self.assertEqual(view["market_share_last_year"]["Company A"], 12.5)
        self.assertEqual(g.news["A"]["confidential"], "note for A")

    def test_answer_check(self):
        g = referee.RefereeGame(0, "Status quo", "Alone", engine.SCENARIOS[0])
        out = echo(g, 2026)
        self.assertTrue(referee.fits(out, referee.SCHEMA))
        out["firms"]["C"].pop("brand")
        self.assertFalse(referee.fits(out, referee.SCHEMA))

    def test_batched_years_with_fake_batches(self):
        seg = {k: 0 for k in C.SEGMENT_KEYS.values()}
        agent = {"price_change": seg, "launches": seg, "rd": 0.15, "rd_software": 0.3, "marketing": 0.1,
                 "marketing_zone1": 0.33, "scale": 0.0, "data": 0.0, "direct_change": 0.0, "reason": "r", "other_ideas": "plan"}
        fake = lambda requests, tag: {c: {"answer": echo_from(json.loads(p["messages"][0]["content"])) if c.endswith("R")
                                          else agent, "usage": None, "error": None} for c, p in requests.items()}
        with tempfile.TemporaryDirectory() as d:
            games = [referee.RefereeGame(k, "Status quo", "With Starman", engine.SCENARIOS[0]) for k in range(2)]
            ai = referee.Referee(Path(d), games, C.MODEL)
            ai._send = fake
            decisions = run.play(games, "ai", ai)
            calls = [json.loads(l) for l in open(Path(d) / "referee.jsonl")]
        self.assertTrue(all(g.alive and len(g.paths) == 1 + len(C.YEARS) for g in games))
        self.assertFalse(any("fallback" in r["note"] for g in games for r in g.log))
        self.assertEqual(len(calls), 2 * len(C.YEARS))
        self.assertEqual(calls[-1]["input"]["moves"]["A"]["plan"], "plan")     # the plan reaches the referee
        self.assertTrue(all(r["other_ideas"] == "plan" for r in decisions if r["year"] >= C.FIRST_DECISION_YEAR))

    def test_reading_answers_without_a_format(self):     # pilot 9: fences and a stray closing brace
        self.assertEqual(llm.obj('```json\n{"a": {"b": 1}}}\n```'), {"a": {"b": 1}})
        with self.assertRaises(ValueError):
            llm.obj("no json here")

    def test_failure_ends_the_game(self):
        g = referee.RefereeGame(0, "Status quo", "Alone", engine.SCENARIOS[0])
        engine.Game.step(g, 2026, {j: calibrate.levers(j, 2026) for j in C.FIRMS})   # the engine's 2026, no API
        g.alive = True                                  # the engine sinks A Alone in 2026; the referee plays on here
        out = echo(g, 2027)
        out["company_A_finance"].update(failed=True, fail_reason="empty")
        referee.apply(g, 2027, out, {j: agents._base() for j in C.FIRMS})
        self.assertFalse(g.alive)
        self.assertEqual((g.fail_year, g.fail_reason), (2027, "empty"))


if __name__ == "__main__":
    unittest.main()
