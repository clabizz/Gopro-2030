"""The market rules: one game's state and one simulated year (spec §5, assumptions.md §1–15).
Same moves + same seed = same result. The engine works in real dollars; prompts disguise them later (step 4)."""
import copy
import itertools
import math
import random

import config as C
from sim import demand

SCENARIOS = [
    {"id": i + 1, "ban": b, "memory": m, "ai": a}
    for i, (b, m, a) in enumerate(itertools.product(("stays", "lifted 2027"), ("normal from 2027", "stays high"), ("rising", "collapsing")))
]


def new_firm(j, calibrated=True):
    """A firm's state at the end of 2025: its company file, with quality, software, brand and novelty taken from the
    calibration replay (data/calibrated.json) unless calibrated=False (the replay itself starts from the files)."""
    c = copy.deepcopy(C.COMPANIES[j])
    fin, prod, pos, cust = c["finances"], c["products"], c["position"], c["customers"]
    seg = lambda d, default=None: {s: d.get(k, default) for s, k in C.SEGMENT_KEYS.items()}
    return {"cash": fin["cash"], "revenue": fin["revenue"], "profit": fin["profit"],
            "rd_spend": fin["rd_spend"], "mkt_spend": fin["marketing_spend"],
            "q": pos["quality"], "sw": pos["software"], "brand": {z: pos["brand"][k] for z, k in C.ZONE_KEYS.items()},
            "novelty": {s: {z: v for z in C.ZONES} for s, v in seg(prod["novelty"], 0).items()},
            "last_launch": seg(prod["last_launch"]),            # None: no camera in that segment
            "price": seg(prod["price"]), "cost": prod["cost_index"], "retail": prod["sold_through_shops"],
            "units": prod["units_last_year"], "subs": cust["subscribers"], "archive": cust["archive_hours"]} | \
        (copy.deepcopy(C.CALIBRATED["start"][j]) if calibrated and "start" in C.CALIBRATED else {})


def net_share(retail):
    """Share of the list price a firm keeps: shops take their margin, direct sales cost a little."""
    return retail * (1 - C.RETAIL_MARGIN) + (1 - retail) * (1 - C.DIRECT_COST)


def revenue_factors():
    """Accessories and bundles: what each firm earns per camera beyond list price, so that its 2025 cameras, split as in
    the segment table, earn its company file's hardware revenue (GoPro: 10-K, $545M). Applied to revenue and unit
    cost alike, so margins stay those of the cameras. GoPro ≈ 1.2 (lists alone gave $456M)."""
    out = {}
    for j in C.FIRMS:
        f = new_firm(j, calibrated=False)
        listed = sum(C.SEGMENT_SHARE[s] * C.TARGET_SEGMENT_SHARES_2025[s][j] * C.CAMERA_UNITS_2025 * f["price"][s] for s in C.SEGMENTS)
        out[j] = (C.COMPANIES[j]["finances"]["revenue"] - f["subs"] * C.SUB_PRICE) / (listed * net_share(f["retail"]))
    return out


def efficiencies(m):
    """Between the balanced start (steady_efficiencies, m = 0) and the files' efficiencies (m = 1)."""
    s, f = steady_efficiencies(), file_efficiencies()
    mix = lambda a, b: a ** (1 - m) * b ** m
    return {j: {"q": mix(s[j]["q"], f[j]["q"]), "sw": mix(s[j]["sw"], f[j]["sw"]),
                "brand": {z: mix(s[j]["brand"][z], f[j]["brand"][z]) for z in C.ZONES}} for j in C.FIRMS}


def steady_efficiencies():
    """How much quality, software and brand each firm's money buys, set so that its 2025 spending holds its starting
    level (decided 26 Nov 2026): if nobody changes anything, nobody drifts, and every change in a game comes from the
    decisions and the scenario. Marketing is split by the size of the zones. {firm: {"q": x, "sw": x, "brand": {zone: x}}}
    Quality is the exception (27 Nov 2026): one efficiency for every firm, the market's 2025 quality held on the market's
    2025 R&D. Per firm, GoPro's legacy quality 80 on $89M made its dollars buy 1.24 against DJI's 0.67 (Insta360 0.32),
    the reverse of the files' rd_efficiency; a high-R&D GoPro then reached $2.1B of 2030 hardware against AI rivals.
    So a firm whose quality exceeds what its spending holds now drifts down, and one below it drifts up."""
    out, held, bought = {}, 0.0, 0.0
    for j in C.FIRMS:
        f, fin = new_firm(j), C.COMPANIES[j]["finances"]
        # the money the game spends at the 2025 levers: a share of revenue applied to the group budget where there is one
        # (Insta360: 15.7% of $1,353M ≈ $212M, not the file's $82M), as _apply does
        base = max(fin["revenue"], fin.get("spending_budget", 0.0)) / fin["revenue"]
        rd, mkt = fin["rd_spend"] * base, fin["marketing_spend"] * base
        launches = sum(C.MOVES[C.NAMES[j]]["2025"]["launches"].values())   # its 2025 launches, paid out of R&D as in _apply
        rd_hw, rd_sw = rd * (1 - C.RD_SOFTWARE_2025) - C.LAUNCH_COST * launches, rd * C.RD_SOFTWARE_2025
        held, bought = held + f["q"] * C.Q_DECAY, bought + rd_gain(rd_hw)
        out[j] = {"q": None,
                  "sw": f["sw"] * C.SW_DECAY / (C.SW_GAIN * math.log1p(rd_sw / C.SW_SCALE)), "brand": {}}
        for z in C.ZONES:
            share = C.US_SHARE if z == "US" else 1 - C.US_SHARE
            spend = mkt * share
            out[j]["brand"][z] = f["brand"][z] * C.BRAND_DECAY / (C.BRAND_GAIN * math.log1p(spend / (C.BRAND_SCALE * C.CAMERA_UNITS_2025 * share)))
    for j in C.FIRMS:
        out[j]["q"] = held / bought
    return out


def file_efficiencies():
    """The company files' R&D efficiency and plain gains: what the calibration replay of 2023-2025 uses."""
    return {j: {"q": C.COMPANIES[j]["position"]["rd_efficiency"], "sw": 1.0, "brand": {z: 1.0 for z in C.ZONES}} for j in C.FIRMS}


def rd_gain(rd_hw):
    """Quality bought by a year of hardware R&D ($M), with diminishing returns (assumptions §3)."""
    return C.Q_GAIN * -math.expm1(-rd_hw / C.Q_SCALE)


def launch_hit(u, z):
    """How much one launch is worth: 0 if it flops, else lognormal, scaled so the average launch, flops included, is
    worth 1, as in the calibration replay (assumptions §5). u: uniform draw, z: normal draw."""
    return 0.0 if u < C.FLOP_PROB else math.exp(C.LAUNCH_SD * z - C.LAUNCH_SD ** 2 / 2) / (1 - C.FLOP_PROB)


AVERAGE_LAUNCH = (1.0, (math.log(1 - C.FLOP_PROB) + C.LAUNCH_SD ** 2 / 2) / C.LAUNCH_SD)   # (u, z) with launch_hit = 1


def recalibrate():
    """Firm constants, the phone's level, revenue per camera and spending efficiencies from the end-2025 files and
    current config (rerun after config overrides)."""
    global XI, PHONE_V0, PHONE_GAIN, REVENUE_FACTOR, EFF
    REVENUE_FACTOR = revenue_factors()
    EFF = {y: efficiencies(C.MOMENTUM * C.MOMENTUM_FADE ** (y - 2026)) for y in C.YEARS}   # {year: {firm: ...}}
    XI, PHONE_V0, PHONE_GAIN = demand.calibrate({j: new_firm(j) for j in C.FIRMS}, segment_shares=C.TARGET_SEGMENT_SHARES_2025,
                                                 zone1_shares=C.TARGET_ZONE1_SHARES_2025)


recalibrate()


def draw_shocks(k):
    """Every random number of game k, drawn up front in a fixed order, so game k meets the same luck in every cell."""
    r = random.Random(C.SEED * 1000 + k)
    ys = list(C.YEARS)
    return {
        "growth": {y: r.gauss(0, C.GROWTH_SHOCK_SD) for y in ys},
        "rd": {(j, y): r.gauss(0, C.RD_SHOCK_SD) for j in C.FIRMS for y in ys},
        "launch": {(j, s, y): [(r.random(), r.gauss(0, 1)) for _ in range(C.LEVERS["launches"][1])]
                   for j in C.FIRMS for s in C.SEGMENTS for y in ys},
        "memory": {y: r.gauss(0, C.PRICE_NOISE_SD) for y in ys},
        "ai": {y: r.gauss(0, C.PRICE_NOISE_SD) for y in ys},
        "gov": r.random(),
    }


def clamp(levers):
    """Pull every lever into its range (spec §4). Returns (clean levers, list of corrections)."""
    out, fixes = {}, []

    def fit(name, v, lo, hi):
        w = min(hi, max(lo, v))
        if w != v:
            fixes.append(f"{name} {v}->{w}")
        return w

    lo, hi = C.LEVERS["price_change"]
    out["price_change"] = {s: fit(f"price_change.{s}", float(levers["price_change"][s]), lo, hi) for s in C.SEGMENTS}
    launches = {s: max(0, int(levers["launches"][s])) for s in C.SEGMENTS}
    while sum(launches.values()) > C.LEVERS["launches"][1]:           # too many: drop from the largest
        big = max(launches, key=launches.get)
        launches[big] -= 1
        fixes.append(f"launches.{big} -1")
    out["launches"] = launches
    for name in ("rd", "rd_software", "marketing", "marketing_us", "scale", "data", "direct_change"):
        out[name] = fit(name, float(levers[name]), *C.LEVERS[name])
    return out, fixes


class Game:
    def __init__(self, k, strategy, version, scenario, refinance=False):
        self.k, self.strategy, self.version, self.scenario, self.refinance = k, strategy, version, scenario, refinance
        self.shocks = draw_shocks(k)
        self.firms = {j: new_firm(j) for j in C.FIRMS}
        self.debt = [list(d) for d in C.gopro["finances"]["debt"]]   # [amount, due year], firm A only
        self.credit_cap = self.credit_used = 0.0
        self.below = 0
        self.alive, self.fail_year, self.fail_reason, self.gov_won = True, None, None, None
        self.market = 1.0                                  # market size index, 2025 = 1
        self.year = 2025
        self.shares = {j: 100 * C.TARGET_SHARES_2025[j] for j in C.FIRMS}   # last year's camera shares, %
        self.launched = {j: None for j in C.FIRMS}                            # last year's launches; unknown before Year 1
        self.paths = [self._path_row(self.shares)]
        self.log = []                                      # one row per firm per year

    # ---- the world -----------------------------------------------------------
    def ban(self, year):
        return self.scenario["ban"] == "stays" or year < C.BAN_LIFTED_YEAR

    def memory_premium(self, year):
        level = "high" if year < 2027 or self.scenario["memory"] == "stays high" else "normal"
        return C.MEMORY_PREMIUM[level] * (1 + self.shocks["memory"][year])

    def ai_price(self, year):
        end = C.AI_PRICE_2030[self.scenario["ai"]]
        path = C.AI_PRICE_2026 + (end - C.AI_PRICE_2026) * (year - 2026) / 4
        return max(0.0, path * (1 + self.shocks["ai"][year]))

    def cash_available(self):
        f = self.firms["A"]
        return f["cash"] + (self.credit_cap - self.credit_used)

    # ---- one year --------------------------------------------------------------
    def step(self, year, decisions):
        """decisions: {firm: clean levers}. Moves the game from year-1 to year."""
        assert self.alive and year == self.year + 1
        self.year = year
        self.market *= 1 + C.GROWTH + self.shocks["growth"][year]
        mem, ai = self.memory_premium(year), self.ai_price(year)
        applied = {j: self._apply(j, decisions[j], year) for j in C.FIRMS}   # (total spend, money per lever, note)
        units = self._demand(year)
        for j in C.FIRMS:
            self._accounts(j, year, *applied[j], units[j], mem, ai)
        total = sum(sum(u.values()) for u in units.values()) / (1 - C.OTHER_BRANDS_SHARE)
        shares = {j: 100 * sum(units[j].values()) / total for j in C.FIRMS}
        self.shares = shares
        self.launched = {j: sum(decisions[j]["launches"].values()) for j in C.FIRMS}
        self._finance_A(year)
        next(r for r in reversed(self.log) if r["firm"] == "A")["cash"] = round(self.firms["A"]["cash"], 1)   # after debts,
        self.paths.append(self._path_row(shares))

    def _apply(self, j, lv, year):
        """Levers -> money spent and the firm's new quality, software, novelty, brand, channel, cost (assumptions §3–9)."""
        f, sh = self.firms[j], self.shocks
        # R&D and marketing work at the scale of the company-wide budget in the company file (B, C), but the camera
        # accounts pay only the share of camera revenue the agent chose; the rest of the group pays the difference
        rev = max(f["revenue"], C.COMPANIES[j]["finances"].get("spending_budget", 0.0))
        money = {k: lv[k] * rev for k in ("rd", "marketing", "scale", "data")}
        launch_cost = C.LAUNCH_COST * sum(lv["launches"].values())
        paid_share = f["revenue"] / rev if rev else 1.0
        cap = max(0.0, (self.cash_available() if j == "A" else f["cash"]) + f["revenue"])   # spec §4: cash + expected revenue
        # launches are paid out of hardware R&D, as in real accounts (27 Nov 2026); only what R&D can't cover comes on top
        extra = lambda: max(0.0, launch_cost - money["rd"] * (1 - lv["rd_software"]))
        total, note = sum(money.values()) * paid_share + extra(), ""
        if total > cap:                                  # cut every line in proportion
            cut = cap / total
            money = {k: v * cut for k, v in money.items()}
            launch_cost *= cut
            note = f"budget cut x{cut:.2f}"
        for s in C.SEGMENTS:
            f["price"][s] *= 1 + lv["price_change"][s]
        rd_hw, rd_sw = max(0.0, money["rd"] * (1 - lv["rd_software"]) - launch_cost), money["rd"] * lv["rd_software"]
        f["q"] = f["q"] * (1 - C.Q_DECAY) + EFF[year][j]["q"] * rd_gain(rd_hw) * (1 + sh["rd"][j, year])
        f["sw"] = f["sw"] * (1 - C.SW_DECAY) + EFF[year][j]["sw"] * C.SW_GAIN * math.log1p(rd_sw / C.SW_SCALE)
        decay = C.NOVELTY_DECAY * (1 - C.SW_SLOWS_DECAY * min(f["sw"], 100) / 100)
        for s in C.SEGMENTS:
            hits = [launch_hit(u, z) for u, z in sh["launch"][j, s, year][:lv["launches"][s]]]
            gain = C.NOVELTY_PER_LAUNCH * sum(hits)
            if lv["launches"][s]:
                f["last_launch"][s] = year
            for z in C.ZONES:
                blocked = j == "B" and z == "US" and self.ban(year)   # spec §5: new models can't enter the US
                f["novelty"][s][z] = f["novelty"][s][z] * (1 - decay) + (0 if blocked else gain)
        zone_buyers = {z: C.CAMERA_UNITS_2025 * self.market * (C.US_SHARE if z == "US" else 1 - C.US_SHARE) for z in C.ZONES}
        mkt = {"US": money["marketing"] * lv["marketing_us"], "ROW": money["marketing"] * (1 - lv["marketing_us"])}
        for z in C.ZONES:
            f["brand"][z] = f["brand"][z] * (1 - C.BRAND_DECAY) + EFF[year][j]["brand"][z] * C.BRAND_GAIN * math.log1p(mkt[z] / (C.BRAND_SCALE * zone_buyers[z]))
        f["retail"] = min(1.0, max(0.0, f["retail"] - lv["direct_change"]))
        drop = C.SCALE_GAIN * math.log1p(money["scale"] / C.SCALE_SCALE) * (f["units"] / C.UNITS_REF) ** C.SCALE_EXP
        f["cost"] = max(C.COST_FLOOR, f["cost"] * (1 - drop))
        return sum(money.values()) * paid_share + extra(), money, note

    def active(self, j, s, year):
        last = self.firms[j]["last_launch"][s]
        return last is not None and year - last < C.ACTIVE_YEARS

    def overheads(self, j, year, revenue):
        """The file's overheads, half fixed and half following this year's revenue (OVERHEAD_FIXED). They already pay
        for the segments the firm sold in during 2025; each segment more or less adds or saves SEGMENT_FIXED_COST."""
        fin = C.COMPANIES[j]["finances"]
        size = C.OVERHEAD_FIXED + (1 - C.OVERHEAD_FIXED) * revenue / fin["revenue"]
        start = sum(l is not None and 2025 - l < C.ACTIVE_YEARS for l in C.COMPANIES[j]["products"]["last_launch"].values())
        active = sum(self.active(j, s, year) for s in C.SEGMENTS)
        return fin["fixed_cost"] * size + C.SEGMENT_FIXED_COST * (active - start)

    def _demand(self, year):
        """Units sold, {firm: {(segment, zone): million units}} (assumptions §1–2)."""
        units = {j: {} for j in C.FIRMS}
        for s in C.SEGMENTS:
            for z in C.ZONES:
                zone_share = C.US_SHARE if z == "US" else 1 - C.US_SHARE
                buyers = (C.CAMERA_UNITS_2025 * (1 - C.OTHER_BRANDS_SHARE) * C.SEGMENT_SHARE[s] * zone_share
                          / (1 - C.PHONE_SHARE_2025[s]) * self.market)
                v = {j: demand.appeal(self.firms[j], s, z, XI[j, s, z]) for j in C.FIRMS if self.active(j, s, year)}
                phone = PHONE_V0[s, z] + PHONE_GAIN[s, z] * (year - 2025)
                share, _ = demand.shares(v, phone)
                for j in C.FIRMS:
                    units[j][s, z] = buyers * share.get(j, 0.0)
        return units

    def _accounts(self, j, year, spend, money, note, units, mem, ai):
        """Revenue, costs, profit and cash for one firm (assumptions §9–13)."""
        f = self.firms[j]
        r = f["retail"]
        hw = cogs = 0.0
        for (s, z), u in units.items():
            p = f["price"][s]
            hw += u * p * net_share(r) * REVENUE_FACTOR[j]
            tariff = C.COMPANIES[j]["position"]["tariff_zone1"] if z == "US" else 0.0
            cogs += u * C.BASE_COST[s] * f["cost"] * (1 + mem * C.MEMORY_SHARE_OF_COST) * (1 + tariff) * REVENUE_FACTOR[j]
        new_subs = (sum(C.SUB_ATTACH[s] * u for (s, _z), u in units.items()) * C.COMPANIES[j]["customers"]["subscription_rate"]
                    * (1 + C.SUB_SW_BOOST * min(f["sw"], 100) / 100))
        f["subs"] = C.SUB_RENEWAL * f["subs"] + new_subs
        subs = f["subs"] * C.SUB_PRICE * (1 - C.SUB_SERVICE_COST)
        sold = f["archive"] * C.ARCHIVE_SOLD_MAX * (1 - math.exp(-money["data"] / C.DATA_SPEND_SCALE))
        f["archive"] += C.HOURS_PER_SUB * f["subs"] * C.CONSENT - (sold if C.LICENCE_EXCLUSIVE else 0.0)
        data = sold * 60 * ai * C.LICENCE_SHARE
        gov = gov_cost = 0.0
        if j == "A" and self.version == "With Starman" and year >= C.GOV_YEAR:
            if self.gov_won is None:                       # one tender, one draw (spec §5)
                p = C.GOV_BASE_P + C.GOV_SLOPE * (f["q"] - C.gopro["position"]["quality"])
                self.gov_won = self.shocks["gov"] < min(C.GOV_P_MAX, max(C.GOV_P_MIN, p))
            if self.gov_won:
                gov, gov_cost = C.GOV_REVENUE, C.GOV_REVENUE * (1 - C.GOV_MARGIN)
        interest = C.gopro["finances"]["interest_rate"] * sum(a for a, _ in self.debt) if j == "A" else 0.0
        revenue = hw + subs + data + gov
        profit = revenue - cogs - gov_cost - spend - self.overheads(j, year, revenue) - interest
        f["cash"] += profit
        f["revenue"], f["units"], f["profit"] = revenue, sum(units.values()), profit
        f["rd_spend"], f["mkt_spend"] = money["rd"], money["marketing"]
        self.log.append({"year": year, "firm": j, "revenue": round(revenue, 1), "hardware": round(hw, 1), "subscriptions": round(subs, 1),
                         "data": round(data, 1), "government": round(gov, 1), "cogs": round(cogs, 1), "spend": round(spend, 1),
                         "profit": round(profit, 1), "cash": round(f["cash"], 1), "units": round(f["units"], 3),
                         "q": round(f["q"], 1), "sw": round(f["sw"], 1), "cost_index": round(f["cost"], 3), "subs": round(f["subs"], 3),
                         "note": note})

    def _finance_A(self, year):
        """Debt due, the Starman close, the parent credit line and the survival rule for A (spec §5, §9)."""
        f = self.firms["A"]
        for amount, received, due in C.gopro["finances"].get("new_financing", []):   # money actually raised that year
            if received == year:
                f["cash"] += amount
                self.debt.append([amount, due])
        if self.version == "With Starman" and year == C.STARMAN_CLOSE_YEAR:
            self.debt = []                                 # repaid by the buyer at closing, before anything falls due
            f["cash"] = C.STARMAN_CASH_AFTER_CLOSE
            self.credit_cap = C.STARMAN_CREDIT_LINE
        for d in sorted(self.debt, key=lambda d: d[1]):
            if d[1] != year:
                continue
            if self.cash_available() >= d[0]:
                f["cash"] -= d[0]
                self.debt.remove(d)
            elif self.refinance:                           # sensitivity run: roll over one year at a punishing rate
                d[0] *= 1 + C.REFINANCE_RATE
                d[1] += 1
            else:
                return self._fail(year, "debt")
        if f["cash"] < 0 and self.credit_used < self.credit_cap:
            draw = min(-f["cash"], self.credit_cap - self.credit_used)   # shortcut: no interest on parent credit
            f["cash"] += draw
            self.credit_used += draw
        if f["cash"] < 0:                                  # cash and credit used up: it cannot pay its bills
            return self._fail(year, "empty")
        self.below = self.below + 1 if self.cash_available() < C.CASH_THRESHOLD else 0
        if self.below >= C.YEARS_BELOW_TO_FAIL:
            self._fail(year, "cash")

    def _fail(self, year, reason):
        self.alive, self.fail_year, self.fail_reason = False, year, reason

    # ---- records ---------------------------------------------------------------
    def _path_row(self, shares):
        failed_now = not self.alive
        return {"strategy": self.strategy, "version": self.version, "scenario_id": self.scenario["id"], "game": self.k + 1,
                "year": self.year, "gopro_share": "" if failed_now else round(shares["A"], 1),
                "dji_share": round(shares["B"], 1), "insta_share": round(shares["C"], 1),
                "gopro_cash": round(self.firms["A"]["cash"], 1)}

    def summary(self):
        sc = self.scenario
        label = f"Ban {sc['ban']} · Memory {sc['memory']} · AI {sc['ai']}"
        last = self.paths[-1]
        return {"strategy": self.strategy, "version": self.version, "scenario_id": sc["id"], "scenario": label,
                "ban": sc["ban"], "memory": sc["memory"], "ai": sc["ai"], "game": self.k + 1,
                "survived": int(self.alive), "fail_year": self.fail_year or "", "fail_reason": self.fail_reason or "",
                "share_2030": last["gopro_share"] if self.alive else 0,
                "cash_2030": round(self.firms["A"]["cash"], 1) if self.alive else "",
                "gov_won": "" if self.gov_won is None else int(self.gov_won),
                "parent_funding": round(self.credit_used, 1)}   # what the parent put in to cover losses (With Starman)
