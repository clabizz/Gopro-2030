"""Every number the simulation uses, except the companies' own (data/companies/*.toml). Money in $M, units and subscribers in millions, hours in millions.

Tags in comments:
  DATA  from a source (spec/data-check.md)
  PH    placeholder: to replace with real data or calibration in step 3
  PROV  provisional answer to an open decision (spec.md §16)
  SPEC  decided in the spec
Formulas: spec/assumptions.md (section numbers in brackets).
"""

import tomllib
from pathlib import Path

FIRMS = ("A", "B", "C")            # A = GoPro, B = DJI, C = Insta360 (never named in prompts)
SEGMENTS = ("EV", "AE", "PC")      # everyday, action enthusiasts, pro creators
ZONES = ("US", "ROW")
YEARS = range(2026, 2031)
FIRST_DECISION_YEAR = 2027        # 2026 is history (GoPro's nine months are reported): every firm plays its real 2026 moves
                                  # (data/real_moves.toml) and agents decide from 2027 (27 Nov 2026, fix branch). Before, agents
                                  # re-decided 2026, where With Starman cash is reset to 0 at the close whatever they spent
STRATEGIES = ("Status quo", "Price war", "Move upmarket", "Data first")
VERSIONS = ("Alone", "With Starman")
GAMES_PER_CELL = 30                # SPEC
SEED = 2030

# ---- 1. Market size --------------------------------------------------------
CAMERA_UNITS_2025 = 1.826 / 0.18   # DATA derived: GoPro 1.826M units (10-K) ÷ its 18% Jiqian share ≈ 10.1M
SEGMENT_SHARE = {"EV": 0.50, "AE": 0.40, "PC": 0.10}   # SPEC (sensitivity 50/35/15)
US_SHARE = 1 / 3                   # SPEC (sensitivity 25% / 40%)
GROWTH = 0.10                      # SPEC (sensitivity 0% / 20%)
MARKET_GROWTH_2025 = 0.61          # DATA: IDC, action cameras 2024 -> 2025 (only used in the Year 1 briefing)
GROWTH_SHOCK_SD = 0.05             # SPEC
OTHER_BRANDS_SHARE = 0.03          # SPEC: removed before the logit
TARGET_SHARES_2025 = {"A": 0.18, "B": 0.66, "C": 0.13}  # DATA: Jiqian Q1-Q3 2025 (a share of revenue, read as units)
TARGET_SEGMENT_SHARES_2025 = {    # derived/estimate, approved 26 Nov 2026: share of units inside each segment, sets the
    "EV": {"A": 0.14, "B": 0.71, "C": 0.12},   # firm constants; weighted by segment size they give 18/66/13. A from its
    "AE": {"A": 0.26, "B": 0.68, "C": 0.03},   # 10-K (75% of camera revenue from models ≥ $400); B, C rebuilt from
    "PC": {"A": 0.05, "B": 0.35, "C": 0.57},   # IDC, Jiqian and Frost & Sullivan partial shares. PC = pro and 360°.
}
TARGET_ZONE1_SHARES_2025 = {"A": 0.476}   # DATA: US share of GoPro revenue (10-K), read as units; B and C follow

# ---- 2. Customer choice ----------------------------------------------------
REF_PRICE = {"EV": 234, "AE": 449, "PC": 649}           # DATA: launch price bands
BASE = {"alpha": 2.0, "q": 0.0745, "n": 0.0414, "b": 0.0466, "avail": 1.0}   # C: q, n, b fitted 25 Nov 2026 (sim/calibrate.py);
                                                                       # alpha fixed at 2.0 (history cannot identify it); avail not fitted
MULT = {                                                 # SPEC multipliers of BASE
    "EV": {"alpha": 1.5, "q": 0.5, "n": 1.0, "b": 1.5, "avail": 1.5},
    "AE": {"alpha": 1.0, "q": 1.0, "n": 1.5, "b": 1.0, "avail": 1.0},
    "PC": {"alpha": 0.4, "q": 2.0, "n": 0.5, "b": 0.5, "avail": 0.3},
}
NEST_LAMBDA = 0.6                                        # SPEC
PHONE_SHARE_2025 = {"EV": 0.60, "AE": 0.30, "PC": 0.10}  # SPEC
PHONE_GAIN_PER_YEAR = {"EV": 0.010, "AE": 0.005, "PC": 0.0}  # SPEC: share points per year, slow

# ---- 3-7. How firms change ---------------------------------------------------
Q_DECAY, Q_GAIN, Q_SCALE = 0.10, 11.9, 100.0   # PH: quality gain = Q_GAIN·(1 − e^(−hardware R&D / Q_SCALE)), saturating (decided
                                               # 27 Nov 2026): at most +11.9 points a year however big the budget, so the
                                               # richest firm can't buy its way ahead for ever. Gain unchanged at GoPro's 2025
                                               # R&D ($89M hardware); DJI's $231M buys 1.53× GoPro's (was 1.64× with ln(1 + R&D/40))
MOMENTUM = 0.0                                 # FIT 26 Nov 2026, refit 27 Nov (0.5), then 0.0 on 27 Nov evening: with one quality
                                               # efficiency for every firm (engine.steady_efficiencies) no catch-up is needed;
                                               # 2026 test: hardware -39.7% vs -41.4%, revenue -36.8% vs -33.3% (0.1 gives -43/-40).
                                               # Before: how much of the 2023-25 catch-up keeps going.
                                               # 0: each firm's 2025 spending just holds its quality, software and brand; 1: the
                                               # files' efficiencies (DJI and Insta360 keep climbing fast). 0.5 reproduces GoPro's
                                               # 2026 nine months (hardware -43% vs -41%, revenue -40% vs -33%) now that launches
                                               # are paid out of R&D (was 0.6), so 2026 is no longer an out-of-sample test
MOMENTUM_FADE = 0.5                            # SPEC 26 Nov 2026: momentum halves each year after 2026 (0.6, 0.3, 0.15...), so
                                               # the 2023-25 catch-up fades instead of deciding 2030 before anyone moves
RD_SOFTWARE_2025 = 0.30                        # PH: share of 2025 R&D on software, all firms (as in the calibration replay)
RD_SHOCK_SD = 0.125                            # SPEC, halved 27 Nov 2026 (was 25%): it was most of the luck, GoPro's 2030 share
                                               # spread 0.4–18.6% (10–90%) holding still; 0.6–5.6% without it
SW_DECAY, SW_GAIN, SW_SCALE = 0.15, 8.0, 15.0  # PH
NOVELTY_DECAY, NOVELTY_PER_LAUNCH = 0.50, 30.0 # SPEC decay; PH gain
BASE["n"] = __import__("math").log(2) * NEST_LAMBDA / (MULT["AE"]["n"] * NOVELTY_PER_LAUNCH)   # SPEC 26 Nov 2026, not fitted:
                                               # the average launch (flops included) doubles a firm's odds among action buyers (×1.6
                                               # everyday, ×1.3 pro); estimated from history it came out at ×6–×36
SW_SLOWS_DECAY = 0.30                          # SPEC: up to −30% decay at SW = 100
FLOP_PROB, LAUNCH_SD = 0.20, 0.30              # SPEC
LAUNCH_COST = 15.0                             # PH: $M per launch
ACTIVE_YEARS = 3                               # SPEC: active in a segment if launched there in the last 3 years
BRAND_DECAY, BRAND_GAIN, BRAND_SCALE = 0.10, 8.0, 20.0   # PH; marketing per million potential buyers
AVAIL_MIN = 0.30                               # SPEC: shop presence when selling 100% direct
CHANNEL_MAX_STEP = 0.10                        # SPEC

# ---- 9-10. Costs, channel, subscriptions ------------------------------------
BASE_COST = {"EV": 110, "AE": 200, "PC": 300}  # DATA derived: ≈ 47% of list price, from GoPro gross margin 33.6% and ASP $357
MEMORY_SHARE_OF_COST = 0.15                    # SPEC
SCALE_GAIN, SCALE_SCALE, SCALE_EXP, COST_FLOOR = 0.03, 20.0, 0.5, 0.75   # SPEC exp/floor; PH gain
UNITS_REF = 1.5                                # PH: million units, volume at which scale pays at face value
RETAIL_MARGIN = 0.30                           # PROV: open decision 5, one rate for all
DIRECT_COST = 0.08                             # SPEC: share of price
SUB_RENEWAL = 0.68                             # DATA: Q4 2025 retention
SUB_PRICE = 45.0                               # DATA: $106.3M subscription & service ÷ ≈ 2.4M average subscribers, 2025
SUB_ATTACH = {"EV": 0.10, "AE": 0.25, "PC": 0.40}   # SPEC
SUB_SW_BOOST = 0.30                            # SPEC
SUB_SERVICE_COST = 0.25                        # SPEC

# ---- 11. Archive and data licensing ----------------------------------------
HOURS_PER_SUB = 2.0                            # PH: hours uploaded per subscriber per year
CONSENT = 0.20                                 # SPEC
DATA_SPEND_SCALE = 20.0                        # PH: $M of data spend that sells ~63% of what buyers will take
ARCHIVE_SOLD_MAX = 0.20                        # PH 27 Nov 2026: buyers take at most a fifth of the archive a year (deals are
                                               # slow to close; before, a 5-10% programme sold most of it in one year)
LICENCE_SHARE = 0.50                           # SPEC, to verify
LICENCE_EXCLUSIVE = True                       # PROV: open decision 6, each hour sold once

# ---- 12. Government tender (With Starman only) -----------------------------
GOV_REVENUE, GOV_MARGIN = 60.0, 0.30           # PH revenue; SPEC margin
GOV_BASE_P, GOV_SLOPE, GOV_P_MIN, GOV_P_MAX = 0.5, 0.02, 0.1, 0.9   # SPEC
GOV_YEAR = 2027

# ---- 13. Fixed costs, debt, survival ---------------------------------------
SEGMENT_FIXED_COST = 10.0                          # PH: $M per active segment
OVERHEAD_FIXED = 0.5                               # FIT 27 Nov 2026: half the file's overheads are fixed, half follow the
                                                   # year's revenue (GoPro G&A -16% while revenue fell 33%, 9M 2026, 10-Q)
CASH_THRESHOLD = 25.0                              # SPEC
YEARS_BELOW_TO_FAIL = 2                            # SPEC
REFINANCE_RATE = 0.15                              # SPEC: sensitivity run only
STARMAN_CLOSE_YEAR = 2026                          # SPEC: versions split from 2027
STARMAN_CASH_AFTER_CLOSE = 0.0                     # DATA: buyer's money does not fund operations
STARMAN_CREDIT_LINE = float("inf")                 # 27 Nov 2026: the contract commits no money after closing (reports/
                                                   # Contratto GoPro Starman.md), so the parent covers every loss and the
                                                   # study measures how much it puts in (parent_funding). Was 50.0 (PROV)

# ---- 14. Scenarios: (favourable, unfavourable) per uncertainty -------------
BAN_LIFTED_YEAR = 2027
MEMORY_PREMIUM = {"high": 4.1, "normal": 0.0}      # FIT 27 Nov 2026: GoPro's 2026 camera margin = -2.7% (10-Q Q3 2026,
                                                   # nine months; 26.6% a year earlier). The 10-Q reports memory up over
                                                   # 600% since Q4 2025; the whole fall is put on memory (was 0.80, 10-K)
AI_PRICE_2026 = 1.50                               # PROV: open decision 3
AI_PRICE_2030 = {"rising": 3.0, "collapsing": 0.20}  # SPEC
PRICE_NOISE_SD = 0.10                              # SPEC

# ---- The three companies: one editable file each (data/companies/*.toml) ----
def _load(name):
    with open(Path(__file__).parent / "data" / "companies" / f"{name}.toml", "rb") as f:
        return tomllib.load(f)


gopro, dji, insta360 = _load("gopro"), _load("dji"), _load("insta360")

# ---- Calibration output (python3 -m sim.calibrate writes it) ------------------
# The fitted demand weights and each firm's quality, software, brand and range novelty at the end of 2025 as the
# 2023-2025 replay built them: the game starts from that state, so replay and game are the same world (26 Nov 2026).
_cal = Path(__file__).parent / "data" / "calibrated.json"
CALIBRATED = __import__("json").loads(_cal.read_text()) if _cal.exists() else {}
BASE.update(CALIBRATED.get("weights", {}))
COMPANIES = {c["code"]: c for c in (gopro, dji, insta360)}
NAMES = {"A": "gopro", "B": "dji", "C": "insta360"}         # code -> section in data/real_moves.toml
MOVES = tomllib.load(open(Path(__file__).parent / "data" / "real_moves.toml", "rb"))   # every firm's real 2023-26 moves   # "A", "B", "C": the only names the engine uses
SEGMENT_KEYS = {"EV": "everyday", "AE": "action", "PC": "pro"}   # engine code -> key in the files
ZONE_KEYS = {"US": "zone1", "ROW": "zone2"}

# ---- Calibration targets (plan B, data/sources.md) --------------------------
TARGETS = {
    "A_units": {2023: 2.984, 2024: 2.431, 2025: 1.826},          # M units, 10-K
    "A_revenue": {2023: 1005.5, 2024: 801.5, 2025: 651.5},       # $M, 10-K
    "A_gross_margin": {2023: 0.322, 2024: 0.338, 2025: 0.336},   # 10-K
    "C_revenue_growth": {2024: 5.57 / 3.64, 2025: 9.74 / 5.57},  # growth only: company perimeter is wider
    "shares": {2022: {"A": 0.84}, 2025: TARGET_SHARES_2025},     # Jiqian
}
TEST_2026_9M = {"A_revenue_change": -0.333, "A_hardware_change": -0.414}   # 10-Q Q3 2026: never used to calibrate

# ---- Levers: (min, max), SPEC ----------------------------------------------
LEVERS = {
    "price_change": (-0.20, 0.20),   # per segment
    "launches": (0, 3),              # total over segments
    "rd": (0.05, 0.35), "rd_software": (0.0, 1.0),
    "marketing": (0.02, 0.25), "marketing_us": (0.0, 1.0),
    "scale": (0.0, 0.15), "data": (0.0, 0.15),
    "direct_change": (-CHANNEL_MAX_STEP, CHANNEL_MAX_STEP),
}

# ---- What agents see (spec §3, §16) -----------------------------------------
MONEY_DISGUISE = 1.37                 # SPEC: every amount × k, in credits (Cr); 1.37 was recognised less than 0.62 (test, 24 Nov 2026)
ZONE_NAMES = {"US": "Zone 1 (about a third of demand)", "ROW": "Zone 2"}
SEGMENT_NAMES = {"EV": "everyday", "AE": "action enthusiasts", "PC": "pro creators"}
OBJECTIVES = {                        # SPEC §9: only A's changes with the strategy
    "Status quo": "Stay a camera company for everyone, across all three customer segments.",
    "Price war": "Win back market share from the leader, competing on price.",
    "Move upmarket": "Serve professionals and filmmakers: fewer cameras, more expensive and more advanced.",
    "Data first": "The footage archive is the business; cameras exist to fill it.",
    "rival": "Maximise profit and market share.",
}
JUDGED_A = ("You are judged at the end of the last year on your share of camera sales and on whether your camera "   # 27 Nov 2026:
            "business pays its own way. Staying solvent while the camera business withers away is not success.")   # pilot 7 survivors were shells

# ---- API (step 4) ----------------------------------------------------------
MODEL = "claude-haiku-5-5"                         # SPEC §13
PRICE_PER_MTOK = {"in": 0.10, "out": 0.50}         # Haiku 5.5 list price (3 Nov 2026), normal calls
PRICE_PER_MTOK_BATCH = {"in": 0.05, "out": 0.25}   # Haiku 5.5 list $0.10/$0.50, halved in batch (3 Nov 2026)
BUDGET_USD_DEFAULT = 10.0
