"""Calibration (spec §10, plan B) and the 2026 test.

    python3 -m sim.calibrate

1. Replay 2023-2025 from the end of 2022 with the companies' real moves (data/real_moves.toml), the real market
   growth and no random shocks, and search four demand weights (price, quality, novelty, brand) until the replay
   matches what was reported: GoPro units and revenue 2023-2025, Insta360's growth, the 2025 shares.
2. Freeze those weights, start from the end-2025 company files, replay 2026 with the real 2026 moves, and compare
   GoPro's revenue and hardware change with its first nine months (-33%, -41%). Pass: within 10 points.
Writes results/calibration-<time>/fit.json. Nothing here calls an AI model.
"""
import copy
import itertools
import json
import math
import time
import tomllib
from pathlib import Path

import config as C
from sim import agents, demand, engine

ROOT = Path(__file__).resolve().parent.parent
MOVES = tomllib.load(open(ROOT / "data" / "real_moves.toml", "rb"))
NAMES = {"A": "gopro", "B": "dji", "C": "insta360"}
SEG = {v: k for k, v in C.SEGMENT_KEYS.items()}                       # "everyday" -> "EV"
MARKET = {2022: 3.8, 2023: 4.9, 2024: 6.3, 2025: C.CAMERA_UNITS_2025}   # M units: 2022 and 2025 derived, 2023-24 a smooth
                                                                      # path consistent with IDC's +61% in 2025
GROWTH_2026 = C.GROWTH                 # the spec's +10%, fixed before scoring; IDC's +57% (one quarter, wider category)
                                       # gives GoPro +5%, 0% growth gives -31%: the test hinges on this unpublished number
MEMORY = {2023: 0.0, 2024: 0.0, 2025: 0.4, 2026: 0.8}                 # memory premium: normal, then +80% by end 2025 (10-K)
REVENUE_GROWTH = {                     # converts "share of that year's revenue" into the engine's "share of last year's"
    "A": {2023: 1005.5 / 1093.5, 2024: 801.5 / 1005.5, 2025: 651.5 / 801.5, 2026: 1 - 0.333},
    "B": {},
    "C": {2023: 3.64 / 2.04, 2024: 5.57 / 3.64, 2025: 9.74 / 5.57, 2026: 1.0},
}
START_2022 = {   # end-2022 state where it differs from the end-2025 files. A's and B's single flagship (HERO11, Action 3)
                 # was bought by every kind of buyer, so it counts in all three segments until they launch there again
    "A": {"revenue": 1093.5, "units": 3.2, "cash": 248.0, "retail": 0.64, "price": {"EV": 199, "AE": 499, "PC": 599},
          "last_launch": {"EV": 2022, "AE": 2022, "PC": 2022}, "novelty": {"EV": 81, "AE": 81, "PC": 81}},
    "B": {"revenue": 68.0, "units": 0.23, "price": {"EV": 299, "AE": 329, "PC": 549},
          "last_launch": {"EV": 2022, "AE": 2022, "PC": 2022}, "novelty": {"EV": 81, "AE": 81, "PC": 81}},
    "C": {"revenue": 100.0, "units": 0.27, "price": {"EV": 299, "AE": 299, "PC": 449},
          "last_launch": {"EV": 2021, "AE": 2022, "PC": 2022}, "novelty": {"EV": 29, "AE": 59, "PC": 81}},
}
SHARES_2022 = {"A": 0.84, "B": 0.06, "C": 0.07}                        # Jiqian (A); estimates (B, C)
WEIGHTS = ("q", "b")                   # alpha and n stay at config.BASE: three years of history cannot identify them
FIT = WEIGHTS + ("strength_B", "strength_C")   # strength: B's and C's 2022 quality and brand as a share of their 2025 level
GRID = {"q": (0.01, 0.03, 0.05), "b": (0.01, 0.02, 0.04),
        "strength_B": (0.4, 0.6, 0.8, 1.0), "strength_C": (0.4, 0.6, 0.8, 1.0)}
BOUNDS = {"strength_B": (0.1, 1.5), "strength_C": (0.1, 1.5)}


def levers(j, year):
    """One firm's real move for one year, in the engine's levers."""
    m = MOVES[NAMES[j]][str(year)]
    g = REVENUE_GROWTH[j].get(year, 1.0)
    lv = agents._base()
    lv["launches"] = {s: m.get("launches", {}).get(k, 0) for s, k in C.SEGMENT_KEYS.items()}
    lv["price_change"] = {s: m.get("price_change", {}).get(k, 0.0) for s, k in C.SEGMENT_KEYS.items()}
    lv.update(rd=m["rd"] * g, marketing=m["marketing"] * g, rd_software=0.30, scale=0.0, data=0.0,
              direct_change=m.get("direct_change", 0.0))
    return engine.clamp(lv)[0]


def quiet_game(year, firms, market_units, growth):
    """A game that replays history: no random shocks, no failure, the real memory prices and US restriction."""
    g = engine.Game(0, "Status quo", "Alone", engine.SCENARIOS[0])
    g.firms, g.year, g.market = firms, year, market_units / C.CAMERA_UNITS_2025
    g.debt = []
    g._finance_A = lambda y: None                                     # shortcut: survival is not what calibration measures
    g.memory_premium = MEMORY.get
    g.ban = lambda y: y >= 2026                                      # covered-list decision, Dec 2025
    years = list(growth)
    g.shocks = {"growth": {y: growth[y] - C.GROWTH for y in years},
                "rd": {(j, y): 0.0 for j in C.FIRMS for y in years},
                "launch": {(j, s, y): [(1.0, C.LAUNCH_SD / 2)] * 3 for j in C.FIRMS for s in C.SEGMENTS for y in years},
                "memory": {y: 0.0 for y in years}, "ai": {y: 0.0 for y in years}, "gov": 1.0}
    g.shares = {j: 100 * SHARES_2022[j] for j in C.FIRMS} if year == 2022 else g.shares
    real_total = {y: market_units * math.prod(1 + growth[x] for x in years if x <= y) for y in years}
    demand_of = g._demand

    def demand_at_real_market_size(y):
        # shortcut: calibration fits how buyers split the market among the firms, with the market's size taken from data;
        # the smartphone's pull on the size stays in the experiments, uncalibrated, until there is data to fit it.
        units = demand_of(y)
        total = sum(sum(u.values()) for u in units.values()) / (1 - C.OTHER_BRANDS_SHARE)
        return {j: {key: v * real_total[y] / total for key, v in u.items()} for j, u in units.items()}
    g._demand = demand_at_real_market_size
    return g


def set_demand(firms, year, **target):
    """Firm constants fitted to the starting shares (demand.calibrate's segment_shares, or target_shares);
    the phone's level set so its 2025 share holds at the start year."""
    xi, v0, gain = demand.calibrate(firms, **target)
    engine.XI = xi
    engine.PHONE_GAIN = gain
    engine.PHONE_V0 = {k: v - gain[k] * (year - 2025) for k, v in v0.items()}


def replay_history(w):
    C.BASE.update({k: w[k] for k in WEIGHTS})
    firms = {}
    for j in C.FIRMS:
        f = engine.new_firm(j, calibrated=False)
        s = START_2022[j]
        f.update({k: copy.deepcopy(v) for k, v in s.items() if k not in ("novelty",)})
        f["novelty"] = {seg: {z: s["novelty"][seg] for z in C.ZONES} for seg in C.SEGMENTS}
        if j in ("B", "C"):                                          # they built quality and brand over 2023-25
            m = w[f"strength_{j}"]
            f["q"] *= m
            f["brand"] = {z: v * m for z, v in f["brand"].items()}
        firms[j] = f
    set_demand(firms, 2022, target_shares=SHARES_2022)
    engine.EFF = dict.fromkeys((2023, 2024, 2025), engine.file_efficiencies())   # history runs on the files' efficiencies
    growth = {y: MARKET[y] / MARKET[y - 1] - 1 for y in (2023, 2024, 2025)}
    g = quiet_game(2022, firms, MARKET[2022], growth)
    budgets = {j: C.COMPANIES[j]["finances"].get("spending_budget") for j in C.FIRMS}
    for y in (2023, 2024, 2025):
        for j in C.FIRMS:                                            # that year's company-wide budget (real_moves.toml)
            C.COMPANIES[j]["finances"]["spending_budget"] = MOVES[NAMES[j]][str(y)].get("spending_budget", 0.0)
        g.step(y, {j: levers(j, y) for j in C.FIRMS})
    for j, b in budgets.items():                                     # back to the files' values
        if b is None:
            C.COMPANIES[j]["finances"].pop("spending_budget", None)
        else:
            C.COMPANIES[j]["finances"]["spending_budget"] = b
    g.mix = segment_mix(g)                         # now: it reads the global constants, which the next replay replaces
    return g


def loss(g):
    """Squared log errors against what the companies reported (spec §10 plan B)."""
    row = {(r["firm"], r["year"]): r for r in g.log}
    e = []
    for i, y in enumerate((2023, 2024, 2025)):
        e.append(math.log(row["A", y]["units"] / C.TARGETS["A_units"][y]))
        e.append(math.log(row["A", y]["revenue"] / C.TARGETS["A_revenue"][y]))
    for y in (2024, 2025):
        e.append(math.log(row["C", y]["revenue"] / row["C", y - 1]["revenue"] / C.TARGETS["C_revenue_growth"][y]))
    for j in C.FIRMS:
        e.append(math.log(max(g.shares[j], 0.1) / (100 * C.TARGET_SHARES_2025[j])))   # a share can hit 0
    # the split by segment is not fitted here: the game's start fixes it with its own constants (fit.json reports it)
    return sum(x * x for x in e), row


def segment_mix(g):
    """Each firm's share of units inside each segment in the replay's last year (2025)."""
    units = g._demand(g.year)                      # the state after a step is the one that year's demand saw
    total = {s: sum(u for j in C.FIRMS for (x, _z), u in units[j].items() if x == s) / (1 - C.OTHER_BRANDS_SHARE) for s in C.SEGMENTS}
    return {s: {j: sum(u for (x, _z), u in units[j].items() if x == s) / total[s] for j in C.FIRMS} for s in C.SEGMENTS}


def end_state(g):
    """What the replay built by the end of 2025 and the game starts from (data/calibrated.json)."""
    return {j: {k: copy.deepcopy(g.firms[j][k]) for k in ("q", "sw", "brand", "novelty")} for j in C.FIRMS}


def test_2026(w, start):
    """Weights frozen; start from the end-2025 files and the replay's end state; real 2026 moves; GoPro's change."""
    C.BASE.update({k: w[k] for k in WEIGHTS})
    firms = {j: engine.new_firm(j, calibrated=False) | copy.deepcopy(start[j]) for j in C.FIRMS}
    C.CALIBRATED = dict(C.CALIBRATED, start=start)                   # the game's own efficiencies, from this start
    engine.EFF = {2026: engine.efficiencies(C.MOMENTUM)}
    set_demand(firms, 2025, segment_shares=C.TARGET_SEGMENT_SHARES_2025, zone1_shares=C.TARGET_ZONE1_SHARES_2025)
    g = quiet_game(2025, firms, MARKET[2025], {2026: GROWTH_2026})
    g.step(2026, {j: levers(j, 2026) for j in C.FIRMS})
    a = next(r for r in g.log if r["firm"] == "A")
    hardware_2025 = C.gopro["finances"]["revenue"] - C.gopro["customers"]["subscribers"] * C.SUB_PRICE   # $545M, 10-K
    revenue_2025 = hardware_2025 + C.gopro["customers"]["subscribers"] * C.SUB_PRICE * (1 - C.SUB_SERVICE_COST)
    return {"revenue_change": a["revenue"] / revenue_2025 - 1,      # against the engine's own 2025: it counts subscriptions
            "hardware_change": a["hardware"] / hardware_2025 - 1}   # net of their service cost


def main():
    base = dict(C.BASE)
    best = None
    for combo in itertools.product(*(GRID[k] for k in FIT)):                         # coarse grid
        w = dict(zip(FIT, combo))
        score = loss(replay_history(w))[0]
        if best is None or score < best[0]:
            best = (score, w)
    score, w = best
    step = {k: v / 4 for k, v in w.items()}
    for _ in range(40):                                                               # then coordinate refinement
        improved = False
        for k in FIT:
            for sign in (1, -1):
                lo, hi = BOUNDS.get(k, (1e-4, 99.0))
                trial = dict(w, **{k: min(hi, max(lo, w[k] + sign * step[k]))})
                s = loss(replay_history(trial))[0]
                if s < score:
                    score, w, improved = s, trial, True
        if not improved:
            step = {k: v / 2 for k, v in step.items()}
    _, row = loss(g := replay_history(w))
    mix, start = g.mix, end_state(g)
    test = test_2026(w, start)
    C.BASE.update(base)                                                               # leave config as it was
    passed = all(abs(test[k] - t) <= 0.10 for k, t in (("revenue_change", C.TEST_2026_9M["A_revenue_change"]),
                                                        ("hardware_change", C.TEST_2026_9M["A_hardware_change"])))
    fit = {
        "weights": {k: round(v, 4) for k, v in w.items()}, "loss": round(score, 4),
        "history": {str(y): {"gopro_units": [round(row["A", y]["units"], 2), C.TARGETS["A_units"][y]],
                             "gopro_revenue": [round(row["A", y]["revenue"]), C.TARGETS["A_revenue"][y]]} for y in (2023, 2024, 2025)},
        "insta360_growth": {str(y): [round(row["C", y]["revenue"] / row["C", y - 1]["revenue"], 2), round(C.TARGETS["C_revenue_growth"][y], 2)]
                            for y in (2024, 2025)},
        "shares_2025": {j: [round(g.shares[j], 1), 100 * C.TARGET_SHARES_2025[j]] for j in C.FIRMS},
        "segment_shares_2025": {s: {j: [round(100 * v, 1), 100 * C.TARGET_SEGMENT_SHARES_2025[s][j]] for j, v in m.items()}
                                for s, m in mix.items()},
        "test_2026": {k: round(v, 3) for k, v in test.items()} | {"target": C.TEST_2026_9M, "passed": passed},
    }
    out = Path("results") / time.strftime("calibration-%Y%m%d-%H%M%S")
    out.mkdir(parents=True, exist_ok=True)
    (out / "fit.json").write_text(json.dumps(fit, indent=1))
    rounded = {j: {k: round(v, 2) if isinstance(v, float) else {a: round(b, 2) if isinstance(b, float) else {z: round(x, 2) for z, x in b.items()}
                                                                   for a, b in v.items()} for k, v in s.items()} for j, s in start.items()}
    (ROOT / "data" / "calibrated.json").write_text(json.dumps(
        {"_note": f"written by python3 -m sim.calibrate ({out.name}); config.py reads it", "weights": {k: round(w[k], 4) for k in WEIGHTS},
         "start": rounded}, indent=1))
    print(json.dumps(fit, indent=1))
    print(f"-> {out}")


if __name__ == "__main__":
    main()
