"""Fairness check (27 Nov 2026): give GoPro its best shot and say why it loses where it does, with no API calls.

    python3 -m sim.bestshot              writes reports/bestshot/report.md (about 2 minutes)

A search finds GoPro's best year-by-year levers for 2027-2030 against the rule-based rivals, With Starman (the
parent covers every loss, so nothing ends a game early). Success is the study's own bar (config.JUDGED_A): in 2030
the camera business pays its own way (profit >= 0) and keeps a real share (>= SHARE_MIN); among plans that succeed
the search keeps the one that needs the least parent money 2027-2030. Part 1 searches every world under the study's
rules. Part 2 takes the best world where GoPro still fails and tilts it further in GoPro's favour, one cumulative
rung at a time. Each row gives the best plan's 2030 accounts and the break-even revenue its costs need.
"""
import random
import statistics
from pathlib import Path

import config as C
from sim import agents, calibrate, engine, run

SHARE_MIN = 10.0          # % of camera units in 2030 (GoPro had 18% in 2025): below it the "survivor" is a shell
SEEDS = range(8)          # the same 8 games' luck for every plan (common random numbers)
DECIDE = range(C.FIRST_DECISION_YEAR, C.YEARS.stop)
RESTARTS = (C.SEED, 7, 11)   # one hill-climb gets stuck (world 5: -87 from one start, +233 from another)
ONE_EACH = False          # part 3: at most one launch per segment a year, every firm (is the win launch stacking?)
LADDER = [                # (rung, config overrides added on this rung), cumulative
    ("+ government tender always won", {"GOV_P_MIN": 1.0, "GOV_P_MAX": 1.0}),
    ("+ overheads fully follow revenue", {"OVERHEAD_FIXED": 0.0}),
    ("+ camera cost -20%", {"BASE_COST": {s: 0.8 * v for s, v in C.BASE_COST.items()}}),
    ("+ market growth 20% a year", {"GROWTH": 0.20}),
    ("+ rivals stop investing (R&D 5%, marketing 2%, no price cuts)", {"TIMID": True}),
]


def rival(g, j, timid):
    lv = agents.rule_agent(g, j)
    if timid:                                          # they still launch, so they stay in every segment
        lv.update(rd=0.05, marketing=0.02, scale=0.0, price_change={s: 0.0 for s in C.SEGMENTS})
    return lv


def play(plan, k, timid=False, world=1):
    """One game, With Starman; plan: {year: GoPro's levers}. Returns the game."""
    g = engine.Game(k, "Status quo", "With Starman", engine.SCENARIOS[world - 1])
    for y in C.YEARS:
        raw = {j: calibrate.levers(j, y) if y < C.FIRST_DECISION_YEAR else plan[y] if j == "A" else rival(g, j, timid)
               for j in C.FIRMS}
        lv = {j: engine.clamp(m)[0] for j, m in raw.items()}
        if ONE_EACH:
            for m in lv.values():
                m["launches"] = {s: min(1, n) for s, n in m["launches"].items()}
        g.step(y, lv)
    return g


def outcome(plan, timid=False, world=1):
    """Median over SEEDS of GoPro's 2030 profit and share, and of the parent money 2027-2030."""
    gs = [play(plan, k, timid, world) for k in SEEDS]
    last = lambda g: next(r for r in reversed(g.log) if r["firm"] == "A")
    med = lambda f: statistics.median(f(g) for g in gs)
    return {"profit": med(lambda g: last(g)["profit"]), "share": med(lambda g: g.shares["A"]),
            "parent": med(lambda g: g.credit_used), "games": gs}   # the close resets cash to 0: credit covers 2027 on


def score(o):
    """A plan that succeeds beats one that doesn't; among successes the cheapest for the parent wins; else the best 2030
    profit with a real share."""
    if o["profit"] >= 0 and o["share"] >= SHARE_MIN:
        return 1e5 - o["parent"]
    return o["profit"] - (1000 if o["share"] < SHARE_MIN else 0) + 0.01 * o["share"]


def random_levers(r):
    n = r.randint(0, C.LEVERS["launches"][1])
    launches = {s: 0 for s in C.SEGMENTS}
    for _ in range(n):
        launches[r.choice(C.SEGMENTS)] += 1
    u = lambda name: r.uniform(*C.LEVERS[name])
    return {"price_change": {s: u("price_change") for s in C.SEGMENTS}, "launches": launches,
            **{k: u(k) for k in ("rd", "rd_software", "marketing", "marketing_us", "scale", "data", "direct_change")}}


def mutate(plan, r):
    """Change one lever group in one year (or every year at once, one time in three)."""
    new = {y: {**lv, "price_change": dict(lv["price_change"]), "launches": dict(lv["launches"])} for y, lv in plan.items()}
    fresh, key = random_levers(r), r.choice(list(agents._base()))
    for y in (DECIDE if r.random() < 1 / 3 else [r.choice(DECIDE)]):
        new[y][key] = fresh[key]
    return new


def best_of(timid, world, tried):
    """search() from every start in RESTARTS; the best result."""
    return max((search(timid, seed=s, world=world, tried=tried) for s in RESTARTS), key=lambda po: score(po[1]))


def search(timid, starts=300, steps=1500, seed=C.SEED, world=1, tried=()):
    """Random constant plans and the plans that won elsewhere (tried), then hill-climbing from the best one, year by
    year. Returns (plan, outcome)."""
    r = random.Random(seed)
    best = max([*({y: lv for y in DECIDE} for lv in [agents._base()] + [random_levers(r) for _ in range(starts)]), *tried],
               key=lambda p: score(outcome(p, timid, world)))
    best_o = outcome(best, timid, world)
    for _ in range(steps):
        cand = mutate(best, r)
        o = outcome(cand, timid, world)
        if score(o) > score(best_o):
            best, best_o = cand, o
    return best, best_o


def explain(o):
    """GoPro's 2030 accounts in the median game of the best plan, and the revenue its costs would need to break even."""
    g = sorted(o["games"], key=lambda g: g.firms["A"]["profit"])[len(o["games"]) // 2]
    a = next(r for r in reversed(g.log) if r["firm"] == "A")
    b = next(r for r in reversed(g.log) if r["firm"] == "B")
    own = a["revenue"] - a["government"]               # cameras, subscriptions, footage: what GoPro sells itself
    margin = (own - a["cogs"]) / own if own else 0.0
    over = a["revenue"] - a["cogs"] - a["government"] * (1 - C.GOV_MARGIN) - a["spend"] - a["profit"]   # no interest With Starman
    return {**a, "own": own, "overheads": over, "margin": margin,
            "breakeven": (a["spend"] + over - a["government"] * C.GOV_MARGIN) / margin if margin > 0 else float("inf"),
            "q_dji": b["q"], "share_dji": g.shares["B"]}


HEAD = ["| {} | 2030 share | 2030 profit | parent money 2027-30 | success | own revenue | gross margin | R&D+mkt+other | "
        "overheads | break-even own revenue | quality GoPro vs DJI |", "|" + "---|" * 11]


def row(name, o):
    e, ok = explain(o), o["profit"] >= 0 and o["share"] >= SHARE_MIN
    be = f"{e['breakeven']:.0f}" if e["breakeven"] < float("inf") else "never"
    return ok, (f"| {name} | {o['share']:.1f}% | {o['profit']:+.0f} | {o['parent']:.0f} | {'**yes**' if ok else 'no'} | "
                f"{e['own']:.0f} | {100 * e['margin']:.0f}% | {e['spend']:.0f} | {e['overheads']:.0f} | {be} | "
                f"{e['q']:.0f} vs {e['q_dji']:.0f} |")


def plan_lines(name, plan):
    return [f"**{name}**"] + [
        f"- {y}: price {', '.join(f'{s} {v:+.0%}' for s, v in lv['price_change'].items())}; launches "
        f"{lv['launches']}; R&D {lv['rd']:.0%} (software {lv['rd_software']:.0%}); marketing {lv['marketing']:.0%}; "
        f"scale {lv['scale']:.0%}; data {lv['data']:.0%}; direct {lv['direct_change']:+.0%}" for y, lv in plan.items()] + [""]


def main():
    out = Path("reports/bestshot")
    study = {k: getattr(C, k) for _, tilt in LADDER for k in tilt if k != "TIMID"}
    out.mkdir(parents=True, exist_ok=True)
    lines = [__doc__.split("\n\n")[0].strip(), "", __doc__.split("\n\n")[2].strip().replace("\n", " "), "",
             f"Each search: 300 random plans then 1,500 hill-climbing steps, every plan scored on the median of "
             f"{len(SEEDS)} games with the same luck. The search is a lower bound on GoPro's best. $M, 2030.", "",
             "## 1. Every world, the study's rules", "", "Rule agent = the dry-run's Status quo GoPro (R&D 15%, marketing "
             "10%, one everyday and one action launch a year), close to what the AI agents chose in the pilots.", ""]
    lines += [HEAD[0].format("world"), HEAD[1]]
    plans, failed = [], []
    rule = {y: {**agents._base(), "launches": {"EV": 1, "AE": 1, "PC": 0}} for y in DECIDE}   # rule_agent's Status quo
    # (rule_agent itself, asked before the close, sees $50M and cuts to the minimum)
    for sc in engine.SCENARIOS:
        w = sc["id"]
        label = f"{w}: ban {sc['ban']}, memory {sc['memory']}, AI {sc['ai']}"
        lines.append(row(f"{label}: rule agent", outcome(rule, world=w))[1])
        plan, o = best_of(False, w, [p for _, p in plans])
        ok, text = row(f"{label}: **best plan**", o)
        lines.append(text)
        print(text, flush=True)
        plans.append((label, plan))
        if not ok:
            failed.append(w)
    if failed:
        w, timid = failed[0], False
        lines += ["", f"## 2. World {w}, tilted further in GoPro's favour (cumulative)", "", HEAD[0].format("rung"), HEAD[1]]
        for name, tilt in LADDER:
            timid = timid or "TIMID" in tilt
            run.override([f"{k}={v!r}" for k, v in tilt.items() if k != "TIMID"])
            plan, o = best_of(timid, w, [p for _, p in plans])
            ok, text = row(name, o)
            lines.append(text)
            print(text, flush=True)
            plans.append((f"world {w} {name}", plan))
            if ok:
                break
    global ONE_EACH
    run.override([f"{k}={v!r}" for k, v in study.items()])   # back to the study's rules
    ONE_EACH = True
    lines += ["", "## 3. Every world, at most one launch per segment a year (every firm)", "", HEAD[0].format("world"), HEAD[1]]
    for sc in engine.SCENARIOS:
        plan, o = best_of(False, sc["id"], [p for _, p in plans])
        lines.append(row(sc["id"], o)[1])
        print(lines[-1], flush=True)
    lines += ["", "## The best plans (GoPro's levers, 2027 → 2030)", ""]
    for name, plan in plans:
        lines += plan_lines(name, plan)
    (out / "report.md").write_text("\n".join(lines))
    print(f"-> {out / 'report.md'}")


if __name__ == "__main__":
    main()
