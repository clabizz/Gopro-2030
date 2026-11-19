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
