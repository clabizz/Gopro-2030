"""Who decides. decide() is the one place a firm's move comes from.
Step 2: fixed rules for --dry-run, zero API calls. Step 4 adds the AI agents behind the same decide()."""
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
    if j == "A":
        own["debt"] = [{"amount": cr(a), "due": f"end of Year {rel(due)}"} for a, due in sorted(game.debt, key=lambda d: d[1])]
        if game.credit_cap:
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
        "objective": C.OBJECTIVES[game.strategy if j == "A" else "rival"],
        "briefing": briefing(game, j),
        "money_unit": "credits (Cr); millions where not stated otherwise",
        "market_share_last_year": {f"Company {r}": round(game.shares[r], 1) for r in C.FIRMS} | {"others": 100 * C.OTHER_BRANDS_SHARE},
        "your_company": own, "rivals": {f"Company {r}": v for r, v in rivals.items()}, "conditions_this_year": conditions,
    } | ({"survival_rule": f"Cash (plus any unused credit line) below {cr(C.CASH_THRESHOLD)} at the end of a year is a warning; "
                           f"two years in a row and the company fails. Failing to pay a debt when due also means failure."}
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
                 f"gross margin {arrow([(r['revenue'] - r['cogs']) / r['revenue'] if r['revenue'] else 0 for r in rows], lambda x: f'{x:.0%}')}",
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
