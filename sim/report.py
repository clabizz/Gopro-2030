"""Turn a run folder into a short report (spec §1, §15) that lives in git.

    python3 -m sim.report results/ai-20261201-120000-main

Writes reports/<run name>/: report.md (all tables), table_<version>.csv (the main table), and copies of games.csv and
paths.csv for the dashboard. The raw run (decisions, batches, years) stays in results/, outside git.
"""
import collections
import csv
import json
import math
import random
import shutil
import statistics as st
import sys
from pathlib import Path

import config as C
from sim import engine


def read(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def moe(p, n):
    """95% margin of error of a share, in points (spec §11)."""
    return 196 * math.sqrt(p * (1 - p) / n) if n else 0.0


def main_table(games, version):
    """Strategies × worlds: survival % ± margin, median 2030 share and cash of the survivors (spec §1); with Starman also
    the median money the parent put in to cover losses, since it covers every loss (27 Nov 2026)."""
    rows = []
    for s in dict.fromkeys(g["strategy"] for g in games):
        row = {"strategy": s}
        for w in sorted({int(g["scenario_id"]) for g in games}):
            cell = [g for g in games if g["strategy"] == s and g["version"] == version and int(g["scenario_id"]) == w]
            if not cell:
                continue
            alive = [g for g in cell if g["survived"] == "1"]
            p = len(alive) / len(cell)
            share = st.median(float(g["share_2030"]) for g in alive) if alive else None
            cash = st.median(float(g["cash_2030"]) for g in alive) if alive else None
            fund = [float(g["parent_funding"]) for g in alive if g.get("parent_funding")]   # older runs lack the column
            row[f"world {w}"] = (f"{100 * p:.0f}% ±{moe(p, len(cell)):.0f} · share {share:.1f}% · cash ${cash:.0f}M"
                                 + (f" · parent ${st.median(fund):.0f}M" if version == "With Starman" and fund else "")
                                 if alive else f"0% ±0 (n={len(cell)})")
        rows.append(row)
    return rows


def md_table(rows):
    if not rows:
        return "_none_\n"
    cols = list(rows[0])
    return "\n".join(["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
                     + ["| " + " | ".join(str(r.get(c, "")) for c in cols) + " |" for r in rows]) + "\n"


def main(run_dir, reports=Path("reports")):
    run = Path(run_dir)
    meta = json.loads((run / "metadata.json").read_text())
    games = read(run / "games.csv")
    # only the agents' decisions: 2026 rows are the companies' real moves, logged for every game
    decisions = [d for d in read(run / "decisions.csv") if int(d["year"]) >= C.FIRST_DECISION_YEAR]
    out = Path(reports) / run.name
    out.mkdir(parents=True, exist_ok=True)
    versions = list(dict.fromkeys(g["version"] for g in games))
    worlds = {s["id"]: f"Ban {s['ban']} · Memory {s['memory']} · AI {s['ai']}" for s in engine.SCENARIOS}
    md = [f"# Report: {run.name}\n",
          f"Mode **{meta['mode']}**, model `{meta.get('model')}`, {meta['games']} games ({meta['games_per_cell']} per cell), "
          f"commit `{meta.get('commit')}`, cost ${meta.get('cost_usd', 0):.3f}.",
          f"Label: {meta.get('label') or '—'} · overrides: {meta.get('overrides') or '—'} · forced GoPro levers: {meta.get('forced_levers') or '—'}"
          + (" · refinancing allowed" if meta.get("refinance") else "") + "\n",
          "Worlds: " + "; ".join(f"**{w}** {t}" for w, t in worlds.items()) + "\n",
          "Differences under about 20 points are within noise at 30 games per cell (spec §11).\n",
          "_Runs out of funds_ means GoPro needs more money than it has or than its parent has committed: not a forecast of bankruptcy (spec §5).\n"]

    for v in versions:
        rows = main_table(games, v)
        with open(out / f"table_{v.lower().replace(' ', '_')}.csv", "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
        md += [f"## Survival to 2030: GoPro {'alone' if v == 'Alone' else 'with Starman'}\n", md_table(rows)]

    fails = []
    by = collections.defaultdict(list)
    for g in games:
        by[g["strategy"], g["version"]].append(g)
    for (s, v), cell in by.items():
        failed = [g for g in cell if g["survived"] == "0"]
        years = sorted(int(g["fail_year"]) for g in failed)
        reasons = collections.Counter(g["fail_reason"] for g in failed)
        fails.append({"strategy": s, "version": v, "ran out of funds": f"{100 * len(failed) / len(cell):.0f}%",
                      "median year": years[len(years) // 2] if years else "—",
                      "unpaid debt": reasons["debt"], "cash and credit used up": reasons["empty"],
                      "cash below threshold": reasons["cash"]})
    md += ["## When and why GoPro runs out of funds\n", md_table(fails)]

    starman = [g for g in games if g["version"] == "With Starman" and g.get("gov_won") not in (None, "")]
    if starman:
        gov = []
        for won in ("1", "0"):
            cell = [g for g in starman if g["gov_won"] == won]
            if cell:
                p = sum(g["survived"] == "1" for g in cell) / len(cell)
                gov.append({"government tender": "won" if won == "1" else "lost", "games": len(cell),
                            "survival": f"{100 * p:.0f}% ±{moe(p, len(cell)):.0f}"})
        md += ["## The government tender (with Starman)\n", md_table(gov)]

    react = []
    for s in dict.fromkeys(g["strategy"] for g in games):
        for j in ("B", "C"):
            rows = [d for d in decisions if d["strategy"] == s and d["firm"] == j]
            if rows:
                react.append({"GoPro strategy": s, "rival": f"Company {j}",
                              "avg price change": f"{st.mean(float(d[f'price_{x}']) for d in rows for x in C.SEGMENTS):+.1%}",
                              "launches per year": f"{st.mean(sum(int(d[f'launches_{x}']) for x in C.SEGMENTS) for d in rows):.2f}",
                              "R&D": f"{st.mean(float(d['rd']) for d in rows):.0%}", "marketing": f"{st.mean(float(d['marketing']) for d in rows):.0%}"})
    md += ["## How the rivals played, by GoPro's strategy\n", md_table(react)]

    quality = []
    for j in C.FIRMS:
        rows = [d for d in decisions if d["firm"] == j]
        quality.append({"firm": f"Company {j}", "decisions": len(rows),
                        "clamped": f"{100 * sum(bool(d['corrections']) and 'fallback' not in d['corrections'] for d in rows) / len(rows):.1f}%",
                        "fallback": f"{100 * sum('fallback' in d['corrections'] for d in rows) / len(rows):.1f}%"})
    md += ["## Answer quality\n", md_table(quality)]

    said = [d for d in decisions if d.get("reason")]
    if said:
        rng = random.Random(C.SEED)
        md += ["## What the agents said (a sample: illustrations, not causes; spec §15)\n"]
        for s in dict.fromkeys(d["strategy"] for d in said):
            for d in rng.sample([d for d in said if d["strategy"] == s], min(3, sum(d["strategy"] == s for d in said))):
                md.append(f"- **{s}, {d['version']}, world {d['scenario_id']}, {d['year']}, Company {d['firm']}:** {d['reason']}"
                          + (f" _Other ideas:_ {d['other_ideas']}" if d.get("other_ideas") else ""))
        md.append("")

    if meta.get("tokens"):
        t = meta["tokens"]
        md += ["## Cost\n", f"{t.get('input', 0):,} tokens in, {t.get('output', 0):,} out, {t.get('cache_read', 0):,} read from cache; "
               f"${meta['cost_usd']:.3f} across {len(meta.get('batches', []))} batches.\n"]

    (out / "report.md").write_text("\n".join(md))
    for name in ("games.csv", "paths.csv"):                 # dashboard inputs (same columns as visuals/mock_data)
        shutil.copy(run / name, out / name)
    print(f"-> {out}/report.md")
    return out


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(sys.argv[1])
