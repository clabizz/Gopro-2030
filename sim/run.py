"""Run the study.

    python -m sim.run --dry-run                  all 1,920 games with rule-based agents, zero API calls
    python -m sim.run --dry-run --games 5        5 games per cell instead of 30
    python -m sim.run --dry-run --refinance      sensitivity: GoPro alone may roll over debt at 15%

Writes results/<run>/games.csv and paths.csv (same columns as mock/), decisions.csv, years.csv, metadata.json.
"""
import argparse
import collections
import csv
import json
import subprocess
import time
from pathlib import Path

import config as C
from sim import agents, engine


def build(games_per_cell, refinance=False):
    return [engine.Game(k, s, v, sc, refinance)
            for s in C.STRATEGIES for v in C.VERSIONS for sc in engine.SCENARIOS for k in range(games_per_cell)]


def _ids(g):
    return {"strategy": g.strategy, "version": g.version, "scenario_id": g.scenario["id"], "game": g.k + 1}


def play(games, mode):
    """Year by year: every live game advances one year before any game moves on, as one batch per year will in step 4."""
    decisions = []
    for year in C.YEARS:
        for g in [g for g in games if g.alive]:
            moves = {}
            for j in C.FIRMS:
                lv, fixes = engine.clamp(agents.decide(g, j, mode))
                moves[j] = lv
                row = {**_ids(g), "year": year, "firm": j}
                row.update({f"price_{s}": lv["price_change"][s] for s in C.SEGMENTS})
                row.update({f"launches_{s}": lv["launches"][s] for s in C.SEGMENTS})
                row.update({k: lv[k] for k in ("rd", "rd_software", "marketing", "marketing_us", "scale", "data", "direct_change")})
                row["corrections"] = "; ".join(fixes)
                decisions.append(row)
            g.step(year, moves)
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
    print(f"{'strategy':<15}" + "".join(f"{v:>16}" for v in C.VERSIONS) + "   median fail year alone")
    for s in C.STRATEGIES:
        cells = "".join(f"{100 * sum(surv[s, v]) / len(surv[s, v]):>15.0f}%" for v in C.VERSIONS)
        fy = sorted(fail_years[s, "Alone"])
        print(f"{s:<15}{cells}   {fy[len(fy) // 2] if fy else '-'}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dry-run", action="store_true", help="rule-based agents, no API calls")
    ap.add_argument("--games", type=int, default=C.GAMES_PER_CELL)
    ap.add_argument("--refinance", action="store_true")
    ap.add_argument("--out", type=Path)
    a = ap.parse_args()
    if not a.dry_run:
        ap.error("AI agents arrive in step 4; use --dry-run")
    out = a.out or Path("results") / time.strftime("dryrun-%Y%m%d-%H%M%S")
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    games = build(a.games, a.refinance)
    decisions = play(games, "rules")
    write_csv(out / "games.csv", [g.summary() for g in games])
    write_csv(out / "paths.csv", [r for g in games for r in g.paths])
    write_csv(out / "decisions.csv", decisions)
    write_csv(out / "years.csv", [{**_ids(g), **r} for g in games for r in g.log])
    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    meta = {"mode": "dry-run", "model": None, "games_per_cell": a.games, "games": len(games), "refinance": a.refinance,
            "seed": C.SEED, "commit": commit, "seconds": round(time.time() - t0, 1), "api_calls": 0, "cost_usd": 0.0}
    (out / "metadata.json").write_text(json.dumps(meta, indent=1))
    report(games)
    print(f"\n{len(games)} games in {meta['seconds']}s -> {out}")


if __name__ == "__main__":
    main()
