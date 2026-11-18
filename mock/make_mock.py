"""MOCK data for the test visuals. Not the simulation engine: a toy random walk
whose numbers are invented to show the shape of the real outputs. Never cite them."""
import csv, itertools, random, statistics
from pathlib import Path

random.seed(2030)
OUT = Path(__file__).parent
YEARS = range(2025, 2031)
THRESHOLD = 40  # $M, mock failure threshold

# Mock yearly cash drift ($M): base, then extra if ban stays / memory normal / AI rising / AI collapsing.
STRATEGIES = {
    "Status quo":    dict(base=-25, ban=15, mem=10, ai_up=3,  ai_down=0,  share=-1.5),
    "Price war":     dict(base=-40, ban=20, mem=15, ai_up=2,  ai_down=0,  share=1.0),
    "Move upmarket": dict(base=-10, ban=8,  mem=6,  ai_up=3,  ai_down=0,  share=-2.5),
    "Data first":    dict(base=-25, ban=8,  mem=5,  ai_up=40, ai_down=-5, share=-2.0),
}
VERSIONS = {"Alone": dict(cash=110, bonus=0), "Recapitalised": dict(cash=160, bonus=8)}
SCENARIOS = [
    dict(ban=b, memory=m, ai=a) for b, m, a in itertools.product(
        ["stays", "lifted 2027"], ["normal from 2027", "stays high"], ["rising", "collapsing"])
]

games, paths = [], []
for (sname, s), (vname, v), (sid, sc) in itertools.product(
        STRATEGIES.items(), VERSIONS.items(), enumerate(SCENARIOS, 1)):
    label = f"Ban {sc['ban']} · Memory {sc['memory']} · AI {sc['ai']}"
    drift = (s["base"] + v["bonus"] + (s["ban"] if sc["ban"] == "stays" else 0)
             + (s["mem"] if sc["memory"].startswith("normal") else 0)
             + (s["ai_up"] if sc["ai"] == "rising" else s["ai_down"]))
    share_drift = s["share"] + (1.0 if sc["ban"] == "stays" else -0.5)
    for g in range(1, 31):
        cash, a, c, fail = v["cash"], 18.0, 13.0, None
        for y in YEARS:
            if y > 2025 and fail is None:
                cash += drift + random.gauss(0, 35)
                a = max(1.0, a + share_drift + random.gauss(0, 1.5))
                c = max(5.0, c + 0.8 + random.gauss(0, 1.0))
                if cash < THRESHOLD:
                    fail = y
            alive = fail is None or y < fail
            paths.append(dict(strategy=sname, version=vname, scenario_id=sid, game=g, year=y,
                              gopro_share=round(a, 1) if alive else "",
                              dji_share=round(97 - (a if alive else 0) - c, 1),
                              insta_share=round(c, 1),
                              gopro_cash=round(cash) if alive or y == fail else ""))  # keep the year cash crosses the threshold
        games.append(dict(strategy=sname, version=vname, scenario_id=sid, scenario=label, **sc, game=g,
                          survived=int(fail is None), fail_year=fail or "",
                          share_2030=round(a, 1) if fail is None else 0,
                          cash_2030=round(cash) if fail is None else ""))

for name, rows in [("mock_games.csv", games), ("mock_paths.csv", paths)]:
    with open(OUT / name, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)

# self-check: shape matches the spec (4 x 2 x 8 x 30 games, 6 years each)
assert len(games) == 1920 and len(paths) == 1920 * 6
surv = statistics.mean(r["survived"] for r in games)
assert 0.1 < surv < 0.9, surv  # mock should show both outcomes
print(f"games={len(games)} paths={len(paths)} overall survival={surv:.0%}")
