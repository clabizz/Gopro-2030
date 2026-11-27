"""Who decides. decide() is the one place a firm's move comes from.
Step 2: fixed rules for --dry-run, zero API calls. Step 4 adds the AI agents behind the same decide()."""
import math

import config as C


def _base():
    return {"price_change": {s: 0.0 for s in C.SEGMENTS}, "launches": {s: 0 for s in C.SEGMENTS},
            "rd": 0.15, "rd_software": 0.30, "marketing": 0.10, "marketing_us": C.US_SHARE,
            "scale": 0.03, "data": 0.02, "direct_change": 0.0}


def rule_agent(game, j):
    """A crude stand-in for each firm: enough to exercise every lever, not a model of anyone's behaviour."""
    lv = _base()
    if j == "B":                                        # aggressive on price, launches often, invests in scale
        lv["price_change"] = {s: -0.05 for s in C.SEGMENTS}
        lv["launches"].update(EV=1, AE=1)
        lv.update(rd=0.20, scale=0.05)
    elif j == "C":                                      # technical niche, software-heavy
        lv["launches"].update(AE=1, PC=1)
        lv.update(rd=0.16, rd_software=0.50)
    else:
        s = game.strategy
        if s == "Status quo":
            lv["launches"].update(EV=1, AE=1)
        elif s == "Price war":
            lv["price_change"] = {seg: -0.10 for seg in C.SEGMENTS}
            lv["launches"].update(EV=1, AE=1)
            lv["marketing"] = 0.15
        elif s == "Move upmarket":
            lv["price_change"] = {seg: 0.05 for seg in C.SEGMENTS}
            lv["launches"].update(AE=1, PC=1)
            lv.update(rd=0.22, marketing=0.08)
        elif s == "Data first":
            lv["launches"].update(AE=1)
            lv.update(data=0.10, rd_software=0.60)
        if game.cash_available() < 2 * C.CASH_THRESHOLD:   # near the edge: cut everything
            lv.update(rd=0.05, marketing=0.02, scale=0.0, data=min(lv["data"], 0.05))
            lv["launches"] = {seg: 0 for seg in C.SEGMENTS}
    return lv


def decide(game, j, mode):
    if mode == "rules":
        return rule_agent(game, j)
    raise NotImplementedError("AI agents arrive in step 4; use --dry-run")


# ---- What an agent sees (spec §3, §16) ------------------------------------------
def cr(x, digits=1):
    """Real $ -> disguised credits."""
    return round(x * C.MONEY_DISGUISE, digits)


def view(game, j):
    """The facts firm j is shown at the start of game.year + 1: its own state in full, rivals' public facts only,
    this year's conditions. No names, real years or countries; every amount in credits."""
    f, yr = game.firms[j], game.year + 1
    rel = lambda y: y - 2025                                   # real year -> "Year n"
    zone = lambda d: {C.ZONE_NAMES[z]: v for z, v in d.items()}   # never show the real zone keys
    seg = lambda d: {C.SEGMENT_NAMES[s]: v for s, v in d.items()}
    mem = game.memory_premium(yr)
    unit_cost = {s: cr(C.BASE_COST[s] * f["cost"] * (1 + mem * C.MEMORY_SHARE_OF_COST), 0) for s in C.SEGMENTS}
    own = {
        "cash": cr(f["cash"]), "revenue_last_year": cr(f["revenue"]), "profit_last_year": cr(f["profit"]),
        "rd_last_year": cr(f["rd_spend"]), "marketing_last_year": cr(f["mkt_spend"]),
        "cameras_sold_last_year_m": round(f["units"], 2),
        "price": seg({s: cr(f["price"][s], 0) for s in C.SEGMENTS}), "unit_cost": seg(unit_cost),
        "quality": round(f["q"]), "software": round(f["sw"]),
        "range_novelty": seg({s: round(sum(f["novelty"][s].values()) / len(C.ZONES)) for s in C.SEGMENTS}),
        "brand": zone({z: round(f["brand"][z]) for z in C.ZONES}), "sold_through_shops": round(f["retail"], 2),
        "subscribers_m": round(f["subs"], 2), "subscriber_renewal": C.SUB_RENEWAL, "archive_hours_m": round(f["archive"], 1),
    }
    last = next((r for r in reversed(game.log) if r["firm"] == j), None)
    if last:                                                 # where last year's money came from and went
        overheads = last["revenue"] - last["cogs"] - last["spend"] - last["profit"]
        own["last_year_accounts"] = {
            "revenue": {"cameras": cr(last["hardware"]), "subscriptions": cr(last["subscriptions"]),
                        "footage_licences": cr(last["data"]), "government": cr(last["government"])},
            "costs": {"making_cameras": cr(last["cogs"]), "your_decisions_incl_launches": cr(last["spend"]),
                      "overheads_segments_and_other": cr(overheads)},
            "profit": cr(last["profit"])}
    if j == "A":
        own["debt"] = [{"amount": cr(a), "due": f"end of Year {rel(due)}"} for a, due in sorted(game.debt, key=lambda d: d[1])]
        due = sum(a for a, d in game.debt if d == yr)
        if math.isinf(game.credit_cap):                   # the parent covers every loss: show what it has put in so far
            own["parent_money_used_so_far"] = cr(game.credit_used)
        else:
            own["loss_you_can_absorb_this_year"] = cr(max(0.0, game.cash_available() - due))   # beyond it: out of funds
        if game.credit_cap:
            if not math.isinf(game.credit_cap):
                own["parent_credit_line_unused"] = cr(game.credit_cap - game.credit_used)
            own["government_tender"] = "one tender at the start of Year 2; better technology raises the odds" if game.gov_won is None \
                else ("won" if game.gov_won else "lost")
    rivals = {}
    for r in C.FIRMS:
        if r == j:
            continue
        g = game.firms[r]
        rivals[r] = {"price": seg({s: cr(g["price"][s], 0) for s in C.SEGMENTS}),
                     "launches_last_year": game.launched[r] if game.launched[r] is not None else "not known",
                     "quality": round(g["q"]), "brand": zone({z: round(g["brand"][z]) for z in C.ZONES})}
        if C.COMPANIES[r]["listed"]:                         # listed: its annual report is public
            debt = [{"amount": cr(a), "due": f"end of Year {rel(due)}"} for a, due in sorted(game.debt, key=lambda d: d[1])] if r == "A" else []
            rivals[r]["last_annual_report"] = {"revenue": cr(g["revenue"]), "profit": cr(g["profit"]), "cash": cr(g["cash"]),
                                               "rd": cr(g["rd_spend"]), "marketing": cr(g["mkt_spend"]), "debt": debt or "none"}
        else:
            rivals[r]["last_annual_report"] = "private company: not published"
        if C.COMPANIES[r]["customers"].get("subscribers_public"):
            rivals[r]["subscribers_m"] = round(g["subs"], 2)
    conditions = {
        "memory_chip_cost": f"+{round(100 * mem)}% over normal",
        "import_duty_zone_1": {f"Company {r}": f"{100 * C.COMPANIES[r]['position']['tariff_zone1']:g}%" for r in C.FIRMS},
        "restriction": "Company B may not sell newly launched models in Zone 1" if game.ban(yr) else "none",
        "ai_video_licence_price_per_minute": cr(game.ai_price(yr), 2),
    }
    return {
        "year": f"Year {rel(yr)}", "you": f"Company {j}",
        "objective": f"{C.OBJECTIVES[game.strategy]} {C.JUDGED_A}" if j == "A" else C.OBJECTIVES["rival"],
        "briefing": briefing(game, j),
        "money_unit": "credits (Cr); millions where not stated otherwise",
        "market_share_last_year": {f"Company {r}": round(game.shares[r], 1) for r in C.FIRMS} | {"others": 100 * C.OTHER_BRANDS_SHARE},
        "your_company": own, "rivals": {f"Company {r}": v for r, v in rivals.items()}, "conditions_this_year": conditions,
    } | ({"survival_rule": "Your parent company covers any loss, so the company cannot run out of funds. It is the parent's "
                           "money: you are also judged on how little of it you need."}
         if j == "A" and math.isinf(game.credit_cap) else
         {"survival_rule": f"Cash (plus any unused credit line) below {cr(C.CASH_THRESHOLD)} at the end of a year is a warning; "
                           f"two years in a row and the company fails. Running out of cash and credit, or failing to pay a debt when due, "
                           f"means failure at once."}
         if j == "A" else {})            # B and C cannot fail in this model


def briefing(game, j):
    """spec §3: a public market paragraph (the same for everyone) and a confidential one (this firm's executives only).
    Year 1 uses the company file's history and notes; later years use the last three simulated years."""
    y = game.year

    def total(year):                                           # cameras sold in the whole market, millions
        if year == 2025:
            return C.CAMERA_UNITS_2025
        return sum(r["units"] for r in game.log if r["year"] == year) / (1 - C.OTHER_BRANDS_SHARE)

    growth = C.MARKET_GROWTH_2025 if y == 2025 else total(y) / total(y - 1) - 1
    market = (f"Last year about {total(y):.1f}M cameras were sold ({growth:+.0%}). Shares: "
              + ", ".join(("you" if r == j else f"Company {r}") + f" {game.shares[r]:.0f}%" for r in C.FIRMS) + ", others 3%.")
    arrow = lambda xs, f: " → ".join(f(x) for x in xs if x == x)   # x == x skips nan
    if y == 2025:
        h, facts = C.COMPANIES[j]["history"], []
        if "revenue" in h:
            facts.append(f"revenue {arrow(h['revenue'], lambda x: f'{cr(x, 0):.0f}')} Cr")
        if "units" in h:
            facts.append(f"cameras sold {arrow(h['units'], lambda x: f'{x:.2f}M')}")
        if "revenue_share" in h:
            facts.append(f"your share of market revenue {arrow(h['revenue_share'], lambda x: f'{x:.0%}')}")
        if "revenue_growth" in h:
            facts.append(f"revenue growth {arrow(h['revenue_growth'], lambda x: f'{x:+.0%}')}")
        if "gross_margin" in h:
            facts.append(f"gross margin {arrow(h['gross_margin'], lambda x: f'{x:.0%}')}")
        notes, period = h["notes"], "Years −2 to 0"
    else:
        rows = [r for r in game.log if r["firm"] == j][-3:]
        facts = [f"revenue {arrow([r['revenue'] for r in rows], lambda x: f'{cr(x, 0):.0f}')} Cr",
                 f"cameras sold {arrow([r['units'] for r in rows], lambda x: f'{x:.2f}M')}",
                 f"gross margin on cameras {arrow([(r['hardware'] - r['cogs']) / r['hardware'] if r['hardware'] else 0 for r in rows], lambda x: f'{x:.0%}')}",
                 f"cash at year end {arrow([r['cash'] for r in rows], lambda x: f'{cr(x, 0):.0f}')} Cr"]
        notes, period = [], f"Years {rows[0]['year'] - 2025} to {rows[-1]['year'] - 2025}"
    return {"market": market, "your_company_confidential": f"{period}: " + "; ".join(facts) + ". " + " ".join(notes)}


if __name__ == "__main__":   # python3 -m sim.agents: print what each company sees at the start of Year 1 and Year 2
    import json
    from sim import engine
    g = engine.Game(0, "Status quo", "With Starman", engine.SCENARIOS[0])
    for j in C.FIRMS:
        print(f"===== Company {j}, Year 1 =====\n" + json.dumps(view(g, j), indent=1, ensure_ascii=False))
    g.step(2026, {j: engine.clamp(rule_agent(g, j))[0] for j in C.FIRMS})
    print("===== Company A, Year 2 (with Starman, after the deal closed) =====\n" + json.dumps(view(g, "A"), indent=1, ensure_ascii=False))


# ---- The AI agents' prompt and answer (spec §3, §4, §13) ---------------------------------------
# The fixed part is byte-identical in every request (no years, ids or numbers that vary), so it can be cached.
RULES = """You run one of three companies that make and sell cameras. Each turn is one year. All three companies decide at the same time and cannot talk to each other. After everyone decides, a market simulation works out what happens, and next year you receive your new situation.

THE MARKET
- Buyers come in three segments: everyday buyers (price-sensitive, care about brand and finding the camera in shops, and a smartphone is a strong alternative for them), action enthusiasts (care most about new models and technology) and pro creators (care most about quality, little about price).
- There are two zones. Zone 1 is about a third of demand; Zone 2 is the rest. Your brand strength can differ between zones.
- A camera sells better when its quality, the newness of its range and its brand are higher, and when its price is lower than the alternatives. Nobody takes the whole market; the more attractive camera takes more of it.
- A new model makes a range feel new, but that newness fades fast: a model looks old after about two years. Some launches flop. You only sell in a segment where you launched a camera in the last three years.
- R&D raises quality slowly and with diminishing returns; quality slips back a little every year without it. Part of R&D can go to software, which keeps older models attractive for longer and makes buyers more likely to subscribe.
- Marketing builds your brand in the zone where you spend it; brand fades slowly.
- Selling direct saves the shop's margin, but cameras that are not in shops are seen by fewer buyers. You can shift at most 10 points of sales between channels per year.
- A scale programme lowers the cost of every camera you make over the following years; it pays more the more cameras you sell.
- Subscribers pay every year and many renew. Their uploaded footage can be licensed to companies that train AI models; a data programme sells more of that archive. Footage you license is sold once and leaves the archive; the archive refills only slowly. Buyers take at most a fifth of the archive in a year, however large the programme. What a minute of footage is worth changes over time.
- The market may grow or shrink, memory chips and import duties change your costs, and governments can restrict who sells where.

YOUR DECISIONS (all spending as a share of last year's revenue)
- price_change: change to your price in each segment, from -0.20 to +0.20 (0.05 = +5%).
- launches: new models in each segment this year, whole numbers, at most 3 in total.
- rd: R&D, from 0.05 to 0.35.
- rd_software: share of R&D that goes to software, from 0.0 to 1.0.
- marketing: from 0.02 to 0.25.
- marketing_zone1: share of marketing spent in Zone 1, from 0.0 to 1.0.
- scale: scale programme, from 0.0 to 0.15.
- data: data programme, from 0.0 to 0.15.
- direct_change: change in the share of sales made direct rather than through shops, from -0.10 to +0.10.
Values outside these ranges are cut back to the nearest limit. If you plan to spend more than your cash plus expected revenue, every spending line is cut in proportion; that limit is far above what a company short of cash can afford to lose.

COSTS BESIDES YOUR DECISIONS
- Each new model costs {launch} Cr to launch. It is paid out of your R&D share (leaving less for quality); only what that share can't cover comes on top.
- Each segment where you sell costs {segment} Cr a year to keep. Your overheads already pay for the segments you sold in before Year 1: leaving one of them saves this amount, entering a new one adds it.
- Your company also pays overheads (about half of them shrink or grow with your revenue) and, if it has debt, interest. Last year's accounts in your situation show all of these.

MONEY AND TIME
Money is in credits (Cr), in millions unless stated otherwise. Years are counted from Year 1. Your company continues after the last year you play; you are judged on your position at the end of the game, including cash and market share.

HOW TO ANSWER
Reply with the JSON object only, no text before or after it. Decide as the company's leadership would, using your objective, your situation, your rivals' public information and this year's conditions."""
RULES = RULES.replace("{launch}", f"{cr(C.LAUNCH_COST)}").replace("{segment}", f"{cr(C.SEGMENT_FIXED_COST)}")

_LEVERS = {"type": "object", "additionalProperties": False}
_NUM, _INT = {"type": "number"}, {"type": "integer"}
_SEGS = {k: None for k in C.SEGMENT_KEYS.values()}   # everyday, action, pro
SCHEMA = {
    **_LEVERS,
    "required": ["price_change", "launches", "rd", "rd_software", "marketing", "marketing_zone1", "scale", "data", "direct_change"],
    "properties": {
        "price_change": {**_LEVERS, "required": list(_SEGS), "properties": {k: _NUM for k in _SEGS}},
        "launches": {**_LEVERS, "required": list(_SEGS), "properties": {k: _INT for k in _SEGS}},
        **{k: _NUM for k in ("rd", "rd_software", "marketing", "marketing_zone1", "scale", "data", "direct_change")},
    },
}
SCHEMA_WITH_REASON = {**SCHEMA, "required": SCHEMA["required"] + ["reason", "other_ideas"],
                      "properties": {**SCHEMA["properties"], "reason": {"type": "string"}, "other_ideas": {"type": "string"}}}
REASON_ASK = ("\n\nAlso give `reason`: why you chose these moves, in at most 30 words; and `other_ideas`: anything else you "
              "would do if you could, beyond these levers, in at most 15 words.")   # spec §13: the answer must fit 300 tokens


def prompt(game, j, with_reason=False):
    """(system blocks, user text, schema, max_tokens) for firm j's decision this year."""
    import json
    system = [{"type": "text", "text": RULES, "cache_control": {"type": "ephemeral"}}]
    user = json.dumps(view(game, j), ensure_ascii=False, separators=(",", ":"))
    if with_reason:
        return system, user + REASON_ASK, SCHEMA_WITH_REASON, 300
    return system, user, SCHEMA, 150


def from_answer(answer):
    """The agent's JSON -> engine levers (not yet clamped). Raises KeyError/TypeError if malformed."""
    seg = {v: k for k, v in C.SEGMENT_KEYS.items()}
    return {"price_change": {seg[k]: float(v) for k, v in answer["price_change"].items()},
            "launches": {seg[k]: int(v) for k, v in answer["launches"].items()},
            "rd": float(answer["rd"]), "rd_software": float(answer["rd_software"]),
            "marketing": float(answer["marketing"]), "marketing_us": float(answer["marketing_zone1"]),
            "scale": float(answer["scale"]), "data": float(answer["data"]), "direct_change": float(answer["direct_change"])}


def fallback(game, j):
    """spec §4: a failed answer repeats last year's move; in Year 1, last year's spending ratios with no launches or price change."""
    last = getattr(game, "last_moves", {}).get(j)
    if last:
        return last
    f = game.firms[j]
    return {**_base(), "rd": f["rd_spend"] / f["revenue"], "marketing": f["mkt_spend"] / f["revenue"],
            "scale": 0.0, "data": 0.0}
