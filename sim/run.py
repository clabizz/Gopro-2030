"""Run the study.

    python3 -m sim.run --dry-run              all 1,920 games with rule-based agents, zero API calls
    python3 -m sim.run test                   ONE game with the AI agents through the normal API: real tokens and cost,
                                              plus an estimate for the full run
    python3 -m sim.run                        all games with the AI agents, one Message Batch per simulated year
    python3 -m sim.run --resume results/ai-…  continue an AI run from its last completed year, without paying twice
Options: --games N (per cell, default 30), --refinance (GoPro alone may roll over debt at 15%), --model ID,
  --label NAME (added to the folder name), --strategies "Status quo,Data first", --versions Alone, --worlds 1,8,
  --set NAME=VALUE (override a config.py number for this run, e.g. CASH_THRESHOLD=12.5; repeatable),
  --force LEVER=VALUE (pin one of GoPro's levers, e.g. scale=0.15; repeatable). Sensitivity runs: spec §11, README.

Writes results/<run>/games.csv and paths.csv (same columns as mock/), decisions.csv, years.csv, metadata.json,
and for AI runs batches/<year>.json (every answer, saved as it arrives) and prompt_rules.txt.
Spending stops before any batch that would push the run past BUDGET_USD (environment or .env, default $10).
"""
import argparse
import ast
import collections
import csv
import json
import random
import subprocess
import time
from pathlib import Path

import config as C
from sim import agents, calibrate, engine, llm


def build(games_per_cell, refinance=False, strategies=C.STRATEGIES, versions=C.VERSIONS, worlds=None):
    return [engine.Game(k, s, v, sc, refinance)
            for s in strategies for v in versions for sc in engine.SCENARIOS if not worlds or sc["id"] in worlds
            for k in range(games_per_cell)]


def override(assignments):
    """--set NAME=VALUE: replace a config.py value for this run only. Values are Python literals."""
    done = {}
    for a in assignments:
        name, _, value = a.partition("=")
        if not hasattr(C, name):
            raise SystemExit(f"--set: config.py has no {name}")
        setattr(C, name, ast.literal_eval(value))
        done[name] = getattr(C, name)
    if done:
        engine.recalibrate()                                # starting shares must still match 2025
    return done


def _ids(g):
    return {"strategy": g.strategy, "version": g.version, "scenario_id": g.scenario["id"], "game": g.k + 1}


def cid(g, year, j):
    """custom_id: strategy, version, world, game, year and firm, e.g. s0v1w8g29y2027A."""
    return f"s{C.STRATEGIES.index(g.strategy)}v{C.VERSIONS.index(g.version)}w{g.scenario['id']}g{g.k + 1}y{year}{j}"


class AiRun:
    """The batch side of an AI run: one batch per year, saved on arrival, one recovery batch, the budget (spec §13)."""

    def __init__(self, out, games, model):
        self.out, self.model, self.budget = out, model, llm.load_env()
        (out / "batches").mkdir(parents=True, exist_ok=True)
        rng = random.Random(C.SEED)                         # spec §4: reasons from 1 game in 10, seed recorded
        self.reasoned = {id(g) for g in rng.sample(games, max(1, len(games) // 10))}
        self.tokens = collections.Counter()
        self.spent, self.batch_ids = 0.0, []

    def _count(self, answers):
        for r in answers.values():
            if r.get("usage"):
                u = r["usage"]
                self.tokens.update(input=u["input_tokens"], output=u["output_tokens"],
                                   cache_read=u.get("cache_read_input_tokens") or 0)
                self.spent += llm.cost(u, C.PRICE_PER_MTOK_BATCH)

    def _send(self, requests, tag):
        pending = self.out / "batches" / f"{tag}.pending"         # a batch sent but not yet saved: never pay for it twice
        if pending.exists():                                      # already paid: collect it whatever the budget says
            batch = pending.read_text().strip()
            print(f"  {tag}: collecting batch {batch}, sent earlier")
        else:
            est = sum(len(json.dumps(p)) / 3 * C.PRICE_PER_MTOK_BATCH["in"] + p["max_tokens"] * C.PRICE_PER_MTOK_BATCH["out"]
                      for p in requests.values()) / 1e6
            if self.spent + est > self.budget:
                raise SystemExit(f"stopped before a batch: ${self.spent:.2f} spent + ${est:.2f} estimated > budget ${self.budget}")
            batch = llm.submit(requests)
            pending.write_text(batch)
            print(f"  submitted {batch}: {len(requests)} requests, about ${est:.2f}")
        self.batch_ids.append(batch)
        llm.wait(batch)
        answers = llm.results(batch)
        self._count(answers)
        return answers

    def year(self, year, live):
        path = self.out / "batches" / f"{year}.json"
        if path.exists():                                   # --resume: this year is already paid for
            answers = json.loads(path.read_text())
            self._count(answers)
            print(f"  {year}: loaded {len(answers)} saved answers")
            return answers
        requests = {cid(g, year, j): self.request(g, j) for g in live for j in C.FIRMS}
        if not requests:                                    # every game is over: nothing to ask
            return {}
        answers = self._send(requests, str(year))
        failed = {c: requests[c] for c, r in answers.items() if not readable(r)} | \
                 {c: p for c, p in requests.items() if c not in answers}
        if failed:                                          # one small recovery batch, then the fallback move
            print(f"  {year}: {len(failed)} failed answers, retrying once")
            answers.update({c: r for c, r in self._send(failed, f"{year}-recovery").items() if readable(r)})
        path.write_text(json.dumps(answers))
        for p in (self.out / "batches").glob(f"{year}*.pending"):   # saved: the batch ids are no longer needed
            p.unlink()
        print(f"  {year}: {self.tokens['input']} tokens in, {self.tokens['output']} out, "
              f"{self.tokens['cache_read']} from cache; ${self.spent:.3f} so far")
        return answers

    def request(self, g, j):
        return llm.params(*agents.prompt(g, j, id(g) in self.reasoned), self.model)

    def settle(self, year, live):
        """After every live game has stepped this year: nothing here (the referee experiment uses it)."""


def readable(r):
    try:
        agents.from_answer(r["answer"])
        return True
    except (TypeError, KeyError, ValueError):
        return False


def play(games, mode, ai=None, force=None):
    """Year by year: every live game advances one year before any game moves on (one batch per year for AI agents)."""
    decisions = []
    for year in C.YEARS:
        live = [g for g in games if g.alive]
        history = year < C.FIRST_DECISION_YEAR
        answers = ai.year(year, live) if mode == "ai" and not history else {}
        for g in live:
            moves = {}
            for j in C.FIRMS:
                extra, note = {}, ""
                if history:                                  # the real move of that year, for every firm and strategy
                    raw = calibrate.levers(j, year)
                elif mode == "ai":
                    r = answers.get(cid(g, year, j))
                    if r and readable(r):
                        raw, extra = agents.from_answer(r["answer"]), r["answer"]
                    else:
                        raw, note = agents.fallback(g, j), f"fallback: {r['error'] if r else 'no answer'}"
                else:
                    raw = agents.decide(g, j, mode)
                if j == "A" and force and not history:       # sensitivity: pin some of GoPro's levers (2026 stays real)
                    raw = {**raw, **force}
                lv, fixes = engine.clamp(raw)
                moves[j] = lv
                row = {**_ids(g), "year": year, "firm": j}
                row.update({f"price_{s}": lv["price_change"][s] for s in C.SEGMENTS})
                row.update({f"launches_{s}": lv["launches"][s] for s in C.SEGMENTS})
                row.update({k: lv[k] for k in ("rd", "rd_software", "marketing", "marketing_us", "scale", "data", "direct_change")})
                row["corrections"] = "; ".join(fixes + ([note] if note else []))
                row["reason"], row["other_ideas"] = extra.get("reason", ""), extra.get("other_ideas", "")
                decisions.append(row)
            g.last_moves = moves
            g.step(year, moves)
        if ai:
            ai.settle(year, live)
    return decisions


def write_csv(path, rows):
    if not rows:
        return
    cols = list(dict.fromkeys(k for r in rows for k in r))   # union of keys, first-seen order
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)


def report(games):
    """Survival % per strategy and version, and the median year of failure alone."""
    surv = collections.defaultdict(list)
    fail_years = collections.defaultdict(list)
    for g in games:
        surv[g.strategy, g.version].append(g.alive)
        if not g.alive:
            fail_years[g.strategy, g.version].append(g.fail_year)
    played = lambda names, i: [n for n in names if any(k[i] == n for k in surv)]   # only what this run included
    versions = played(C.VERSIONS, 1)
    print(f"{'strategy':<15}" + "".join(f"{v:>16}" for v in versions) + "   median fail year alone")
    for s in played(C.STRATEGIES, 0):
        cells = "".join(f"{100 * sum(surv[s, v]) / len(surv[s, v]):>15.0f}%" for v in versions)
        fy = sorted(fail_years[s, "Alone"])
        print(f"{s:<15}{cells}   {fy[len(fy) // 2] if fy else '-'}")


def test_command(model):
    """spec §13.7: one game through the normal API, printing real tokens and cost, and an estimate for the full run."""
    llm.load_env()
    g = engine.Game(0, "Status quo", "With Starman", engine.SCENARIOS[0])
    total, calls, tokens = 0.0, 0, collections.Counter()
    for year in C.YEARS:
        if not g.alive:
            break
        moves = {}
        if year < C.FIRST_DECISION_YEAR:                    # history: real moves, nothing to ask
            g.last_moves = {j: calibrate.levers(j, year) for j in C.FIRMS}
            g.step(year, g.last_moves)
            continue
        for j in C.FIRMS:
            system, user, schema, max_tokens = agents.prompt(g, j, with_reason=(j == "A"))
            answer, usage = llm.ask(system, user, schema, model=model, max_tokens=max_tokens)
            u = usage.model_dump()
            total += llm.cost(u)
            calls += 1
            tokens.update(input=u["input_tokens"], output=u["output_tokens"], cache_read=u.get("cache_read_input_tokens") or 0,
                          cache_write=u.get("cache_creation_input_tokens") or 0)
            try:
                lv, fixes = engine.clamp(agents.from_answer(answer))
            except (TypeError, KeyError, ValueError):
                lv, fixes = engine.clamp(agents.fallback(g, j))
                fixes.append("fallback")
            moves[j] = lv
            print(f"{year} {j}: in {u['input_tokens']} (cache read {u.get('cache_read_input_tokens') or 0}), out {u['output_tokens']}"
                  + (f", corrections {fixes}" if fixes else "") + (f"\n   reason: {answer.get('reason')}" if answer and "reason" in answer else ""))
        g.last_moves = moves
        g.step(year, moves)
    per_call_batch = total / calls / 2                          # batch price is half the normal price
    print(f"\n{calls} calls: {tokens['input']} tokens in, {tokens['output']} out, {tokens['cache_read']} read from cache, "
          f"{tokens['cache_write']} written; ${total:.4f}")
    share = (C.YEARS.stop - C.FIRST_DECISION_YEAR) / len(C.YEARS)   # years agents decide; 28,800 / 51,000 were for all five
    print(f"Estimate at batch price: main study ({28800 * share:,.0f} calls) ${per_call_batch * 28800 * share:.2f}; "
          f"with sensitivity and checks (≈{51000 * share:,.0f} calls) ${per_call_batch * 51000 * share:.2f}")
    if not tokens["cache_read"]:
        print("Note: no cache reads in this test; in batches caching is best-effort, so the estimate assumes none.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", nargs="?", choices=["test"])
    ap.add_argument("--dry-run", action="store_true", help="rule-based agents, no API calls")
    ap.add_argument("--games", type=int, default=C.GAMES_PER_CELL)
    ap.add_argument("--refinance", action="store_true")
    ap.add_argument("--model", default=C.MODEL)
    ap.add_argument("--resume", type=Path, help="an earlier AI run's folder")
    ap.add_argument("--out", type=Path)
    ap.add_argument("--label", default="")
    ap.add_argument("--strategies", type=lambda s: tuple(s.split(",")), default=C.STRATEGIES)
    ap.add_argument("--versions", type=lambda s: tuple(s.split(",")), default=C.VERSIONS)
    ap.add_argument("--worlds", type=lambda s: {int(x) for x in s.split(",")}, default=None)
    ap.add_argument("--set", action="append", default=[], dest="overrides")
    ap.add_argument("--force", action="append", default=[])
    a = ap.parse_args()
    if a.command == "test":
        return test_command(a.model)
    mode = "rules" if a.dry_run else "ai"
    if a.resume:                                            # the same run again: same games, overrides and forced levers
        meta = json.loads((a.resume / "metadata.json").read_text())
        a.games, a.refinance, a.model, out = meta["games_per_cell"], meta["refinance"], meta["model"], a.resume
        a.strategies, a.versions = tuple(meta["strategies"]), tuple(meta["versions"])
        a.worlds = set(meta["worlds"]) if meta["worlds"] else None
        a.overrides = [f"{k}={v!r}" for k, v in meta["overrides"].items()]
        a.force, a.label = [f"{k}={v!r}" for k, v in meta["forced_levers"].items()], meta["label"]
    else:
        stamp = time.strftime(("dryrun" if a.dry_run else "ai") + "-%Y%m%d-%H%M%S") + (f"-{a.label}" if a.label else "")
        out = a.out or Path("results") / stamp
    for name in a.strategies + a.versions:
        if name not in C.STRATEGIES + C.VERSIONS:
            raise SystemExit(f"unknown strategy or version: {name}")
    overrides = override(a.overrides)
    force = {k: ast.literal_eval(v) for k, _, v in (f.partition("=") for f in a.force)}
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    games = build(a.games, a.refinance, a.strategies, a.versions, a.worlds)
    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    meta = {"mode": "dry-run" if a.dry_run else "ai", "model": None if a.dry_run else a.model, "games_per_cell": a.games,
            "games": len(games), "refinance": a.refinance, "seed": C.SEED, "commit": commit,
            "money_disguise": C.MONEY_DISGUISE, "settings": {"thinking": "disabled", "max_tokens": [150, 300]},
            "label": a.label, "strategies": list(a.strategies), "versions": list(a.versions),
            "worlds": sorted(a.worlds) if a.worlds else None, "overrides": overrides, "forced_levers": force}
    ai = None
    if mode == "ai":
        (out / "metadata.json").write_text(json.dumps(meta, indent=1))   # written first, so --resume can read it
        (out / "prompt_rules.txt").write_text(agents.RULES)
        ai = AiRun(out, games, a.model)
    decisions = play(games, mode, ai, force)
    write_csv(out / "games.csv", [g.summary() for g in games])
    write_csv(out / "paths.csv", [r for g in games for r in g.paths])
    write_csv(out / "decisions.csv", decisions)
    write_csv(out / "years.csv", [{**_ids(g), **r} for g in games for r in g.log])
    meta |= {"seconds": round(time.time() - t0, 1), "api_requests": sum(d["year"] >= C.FIRST_DECISION_YEAR for d in decisions) if ai else 0,
             "tokens": dict(ai.tokens) if ai else {}, "cost_usd": round(ai.spent, 4) if ai else 0.0,
             "batches": ai.batch_ids if ai else [], "reasoned_games": len(ai.reasoned) if ai else 0}
    (out / "metadata.json").write_text(json.dumps(meta, indent=1))
    report(games)
    print(f"\n{len(games)} games in {meta['seconds']}s -> {out}" + (f"; ${meta['cost_usd']:.3f}" if ai else ""))


if __name__ == "__main__":
    main()
