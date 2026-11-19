"""Every number the simulation uses. Money in $M, units and subscribers in millions, hours in millions.

Tags in comments:
  DATA  from a source (spec/data-check.md)
  PH    placeholder: to replace with real data or calibration in step 3
  PROV  provisional answer to an open decision (spec.md §16)
  SPEC  decided in the spec
Formulas: spec/assumptions.md (section numbers in brackets).
"""

FIRMS = ("A", "B", "C")            # A = GoPro, B = DJI, C = Insta360 (never named in prompts)
SEGMENTS = ("EV", "AE", "PC")      # everyday, action enthusiasts, pro creators
ZONES = ("US", "ROW")
YEARS = range(2026, 2031)
STRATEGIES = ("Status quo", "Price war", "Move upmarket", "Data first")
VERSIONS = ("Alone", "With Starman")
GAMES_PER_CELL = 30                # SPEC
SEED = 2030

# ---- 1. Market size --------------------------------------------------------
CAMERA_UNITS_2025 = 8.0            # PH: IDC says >8M, but a wider perimeter than Jiqian
SEGMENT_SHARE = {"EV": 0.50, "AE": 0.40, "PC": 0.10}   # SPEC (sensitivity 50/35/15)
US_SHARE = 1 / 3                   # SPEC (sensitivity 25% / 40%)
GROWTH = 0.10                      # SPEC (sensitivity 0% / 20%)
GROWTH_SHOCK_SD = 0.05             # SPEC
OTHER_BRANDS_SHARE = 0.03          # SPEC: removed before the logit
TARGET_SHARES_2025 = {"A": 0.18, "B": 0.66, "C": 0.13}  # DATA: Jiqian Q1-Q3 2025, sets the firm constants

# ---- 2. Customer choice ----------------------------------------------------
REF_PRICE = {"EV": 234, "AE": 449, "PC": 649}           # DATA: launch price bands
BASE = {"alpha": 2.0, "q": 0.03, "n": 0.02, "b": 0.02, "avail": 1.0}   # PH: calibrated in step 3
MULT = {                                                 # SPEC multipliers of BASE
    "EV": {"alpha": 1.5, "q": 0.5, "n": 1.0, "b": 1.5, "avail": 1.5},
    "AE": {"alpha": 1.0, "q": 1.0, "n": 1.5, "b": 1.0, "avail": 1.0},
    "PC": {"alpha": 0.4, "q": 2.0, "n": 0.5, "b": 0.5, "avail": 0.3},
}
NEST_LAMBDA = 0.6                                        # SPEC
PHONE_SHARE_2025 = {"EV": 0.60, "AE": 0.30, "PC": 0.10}  # SPEC
PHONE_GAIN_PER_YEAR = {"EV": 0.010, "AE": 0.005, "PC": 0.0}  # SPEC: share points per year, slow

# ---- 3-7. How firms change ---------------------------------------------------
Q_DECAY, Q_GAIN, Q_SCALE = 0.10, 6.0, 40.0     # PH: max R&D ≈ +10 points a year
RD_EFFICIENCY = {"A": 1.0, "B": 1.4, "C": 1.1} # SPEC
RD_SHOCK_SD = 0.25                             # SPEC
SW_DECAY, SW_GAIN, SW_SCALE = 0.15, 8.0, 15.0  # PH
NOVELTY_DECAY, NOVELTY_PER_LAUNCH = 0.50, 30.0 # SPEC decay; PH gain
SW_SLOWS_DECAY = 0.30                          # SPEC: up to −30% decay at SW = 100
FLOP_PROB, LAUNCH_SD = 0.20, 0.30              # SPEC
LAUNCH_COST = 15.0                             # PH: $M per launch
ACTIVE_YEARS = 3                               # SPEC: active in a segment if launched there in the last 3 years
BRAND_DECAY, BRAND_GAIN, BRAND_SCALE = 0.10, 8.0, 20.0   # PH; marketing per million potential buyers
AVAIL_MIN = 0.30                               # SPEC: shop presence when selling 100% direct
CHANNEL_MAX_STEP = 0.10                        # SPEC

# ---- 9-10. Costs, channel, subscriptions ------------------------------------
BASE_COST = {"EV": 110, "AE": 200, "PC": 300}  # PH: $ per camera
MEMORY_SHARE_OF_COST = 0.15                    # SPEC
TARIFF_US = {"A": 0.10, "B": 0.25, "C": 0.25}  # PROV: open decision 4
SCALE_GAIN, SCALE_SCALE, SCALE_EXP, COST_FLOOR = 0.03, 20.0, 0.5, 0.75   # SPEC exp/floor; PH gain
UNITS_REF = 1.5                                # PH: million units, volume at which scale pays at face value
RETAIL_MARGIN = 0.30                           # PROV: open decision 5, one rate for all
DIRECT_COST = 0.08                             # SPEC: share of price
SUB_RENEWAL = 0.68                             # DATA: Q4 2025 retention
SUB_PRICE = 47.0                               # DATA: ≈ $ per subscriber per year
SUB_ATTACH = {"EV": 0.10, "AE": 0.25, "PC": 0.40}   # SPEC
SUB_SW_BOOST = 0.30                            # SPEC
SUB_SERVICE_COST = 0.25                        # SPEC

# ---- 11. Archive and data licensing ----------------------------------------
HOURS_PER_SUB = 2.0                            # PH: hours uploaded per subscriber per year
CONSENT = 0.20                                 # SPEC
DATA_SPEND_SCALE = 20.0                        # PH: $M of data spend that sells ~63% of the stock
LICENCE_SHARE = 0.50                           # SPEC, to verify
LICENCE_EXCLUSIVE = True                       # PROV: open decision 6, each hour sold once

# ---- 12. Government tender (With Starman only) -----------------------------
GOV_REVENUE, GOV_MARGIN = 60.0, 0.30           # PH revenue; SPEC margin
GOV_BASE_P, GOV_SLOPE, GOV_P_MIN, GOV_P_MAX = 0.5, 0.02, 0.1, 0.9   # SPEC
GOV_YEAR = 2027

# ---- 13. Fixed costs, debt, survival ---------------------------------------
FIXED_COST = {"A": 70.0, "B": 250.0, "C": 80.0}     # PH: overheads besides levers; A ≈ G&A in the 10-K
SEGMENT_FIXED_COST = 10.0                          # PH: $M per active segment
INTEREST_RATE = 0.10                               # PH
DEBT_A_2025 = [(25.0, 2026), (30.0, 2027)]         # PH: end-2025 debt and due years, from the 10-K in step 3
CASH_THRESHOLD = 25.0                              # SPEC
YEARS_BELOW_TO_FAIL = 2                            # SPEC
REFINANCE_RATE = 0.15                              # SPEC: sensitivity run only
STARMAN_CLOSE_YEAR = 2026                          # SPEC: versions split from 2027
STARMAN_CASH_AFTER_CLOSE = 0.0                     # DATA: buyer's money does not fund operations
STARMAN_CREDIT_LINE = 50.0                         # PROV: base; sensitivity 0 / 150

# ---- 14. Scenarios: (favourable, unfavourable) per uncertainty -------------
BAN_LIFTED_YEAR = 2027
MEMORY_PREMIUM = {"high": 0.80, "normal": 0.0}     # DATA: memory "+80%" in the 10-K
AI_PRICE_2026 = 1.50                               # PROV: open decision 3
AI_PRICE_2030 = {"rising": 3.0, "collapsing": 0.20}  # SPEC
PRICE_NOISE_SD = 0.10                              # SPEC

# ---- Starting state, end of 2025 (all PH unless tagged) ---------------------
START = {
    "A": {"cash": 49.7, "q": 60, "sw": 50, "novelty": 40, "brand": {"US": 70, "ROW": 55}, "retail": 0.74,
          "cost": 1.00, "price": {"EV": 249, "AE": 429, "PC": 649}, "subs": 2.36, "archive": 4.0, "revenue": 651.5},
    "B": {"cash": 2000.0, "q": 75, "sw": 55, "novelty": 60, "brand": {"US": 50, "ROW": 70}, "retail": 0.60,
          "cost": 0.85, "price": {"EV": 219, "AE": 399, "PC": 549}, "subs": 0.0, "archive": 0.0, "revenue": 1500.0},   # PH: ≈ 66% of 8M units × net price
    "C": {"cash": 800.0, "q": 70, "sw": 70, "novelty": 55, "brand": {"US": 40, "ROW": 50}, "retail": 0.55,
          "cost": 0.95, "price": {"EV": 239, "AE": 419, "PC": 599}, "subs": 0.30, "archive": 0.3, "revenue": 450.0},    # PH: ≈ 13% of 8M units × net price (Insta360 total is wider)
}
# DATA in START: A cash 49.7 and revenue 651.5, A retail 0.74 (26% direct), A subscribers 2.36.

# ---- Levers: (min, max), SPEC ----------------------------------------------
LEVERS = {
    "price_change": (-0.20, 0.20),   # per segment
    "launches": (0, 3),              # total over segments
    "rd": (0.05, 0.35), "rd_software": (0.0, 1.0),
    "marketing": (0.02, 0.25), "marketing_us": (0.0, 1.0),
    "scale": (0.0, 0.15), "data": (0.0, 0.15),
    "direct_change": (-CHANNEL_MAX_STEP, CHANNEL_MAX_STEP),
}

# ---- API (step 4) ----------------------------------------------------------
MODEL = "claude-haiku-5-5"                         # SPEC §13
PRICE_PER_MTOK_BATCH = {"in": 0.05, "out": 0.25}   # Haiku 5.5 list $0.10/$0.50, halved in batch (3 Nov 2026)
BUDGET_USD_DEFAULT = 10.0
