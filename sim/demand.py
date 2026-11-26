"""Customer choice: one nested logit per segment and zone (assumptions.md §2).
Cameras sit in one nest with parameter λ; the smartphone is the outside option."""
import math

import config as C


def weight(seg, key):
    return C.BASE[key] * C.MULT[seg][key]


def avail(retail_share):
    return C.AVAIL_MIN + (1 - C.AVAIL_MIN) * retail_share


def appeal(f, seg, zone, xi):
    """V for one firm's camera in one segment and zone. f is the firm's state dict."""
    return (xi + weight(seg, "q") * f["q"] + weight(seg, "n") * f["novelty"][seg][zone]
            + weight(seg, "b") * f["brand"][zone] + weight(seg, "avail") * math.log(avail(f["retail"]))
            - weight(seg, "alpha") * math.log(f["price"][seg] / C.REF_PRICE[seg]))


def shares(appeals, phone_v, lam=C.NEST_LAMBDA):
    """appeals: {firm: V} for the firms active here. Returns ({firm: share of all buyers}, phone share)."""
    if not appeals:
        return {}, 1.0
    top = max(appeals.values()) / lam                      # subtract the max: no overflow
    ex = {j: math.exp(v / lam - top) for j, v in appeals.items()}
    d = sum(ex.values())
    log_incl = lam * (math.log(d) + top)                  # λ·ln D, the nest's value
    p_nest = 1 / (1 + math.exp(phone_v - log_incl))
    return {j: p_nest * e / d for j, e in ex.items()}, 1 - p_nest


def calibrate(firms, xi_iters=300, segment_shares=None, target_shares=None, zone1_shares=None):
    """Firm constants ξ[firm, segment, zone], then the phone's level and yearly gain per segment and zone.
    segment_shares {seg: {firm: share}}: ξ fitted so each segment's camera shares match (the game's start); with
    zone1_shares {firm: share of its units in Zone 1}, that firm also gets a Zone 1 constant fitted to it.
    target_shares {firm: share}: one level per firm fitted on the whole market (the calibration replay's 2022 start,
    where only total shares are known)."""
    size = {(s, z): C.SEGMENT_SHARE[s] * (C.US_SHARE if z == "US" else 1 - C.US_SHARE) for s in C.SEGMENTS for z in C.ZONES}
    active = {s: [j for j in C.FIRMS if firms[j]["last_launch"][s] is not None] for s in C.SEGMENTS}
    zone1_shares = zone1_shares or {}
    xi = {(j, s, z): 0.0 for j in C.FIRMS for s in C.SEGMENTS for z in C.ZONES}

    def units():                                           # {(firm, seg, zone): share of all camera buyers}, phone off
        out = {}
        for (s, z), w in size.items():
            sh, _ = shares({j: appeal(firms[j], s, z, xi[j, s, z]) for j in active[s]}, -1e9)
            out.update({(j, s, z): w * v for j, v in sh.items()})
        return out

    def shift(keys, d):
        for k in keys:
            xi[k] += d

    if segment_shares is not None:                         # BLP-style contraction, segment by segment, then Zone 1
        target = {s: {j: segment_shares[s][j] / sum(segment_shares[s][k] for k in active[s]) for j in active[s]} for s in C.SEGMENTS}
        for _ in range(xi_iters):
            u = units()
            for s in C.SEGMENTS:
                for j in active[s]:
                    shift([(j, s, z) for z in C.ZONES], math.log(target[s][j]) - math.log(sum(u[j, s, z] for z in C.ZONES) / C.SEGMENT_SHARE[s]))
            u = units()
            for j, t1 in zone1_shares.items():
                us = sum(v for (k, _s, z), v in u.items() if k == j and z == "US")
                cur = us / sum(v for (k, _s, _z), v in u.items() if k == j)
                shift([(j, s, "US") for s in C.SEGMENTS], math.log(t1 / (1 - t1)) - math.log(cur / (1 - cur)))
        u = units()
        miss = max(abs(sum(u[j, s, z] for z in C.ZONES) / C.SEGMENT_SHARE[s] - target[s][j]) for s in C.SEGMENTS for j in active[s])
        for j, t1 in zone1_shares.items():
            us = sum(v for (k, _s, z), v in u.items() if k == j and z == "US")
            miss = max(miss, abs(us / sum(v for (k, _s, _z), v in u.items() if k == j) - t1))
    else:                                                  # one level per firm, on the whole market
        target = {j: target_shares[j] / sum(target_shares.values()) for j in C.FIRMS}
        for _ in range(xi_iters):
            u = units()
            agg = {j: sum(v for (k, _s, _z), v in u.items() if k == j) for j in C.FIRMS}
            for j in C.FIRMS:
                shift([(j, s, z) for s in C.SEGMENTS for z in C.ZONES], math.log(target[j]) - math.log(agg[j]))
        u = units()
        miss = max(abs(sum(v for (k, _s, _z), v in u.items() if k == j) - target[j]) for j in C.FIRMS)
    if miss > 0.005:                                       # e.g. a firm alone in a segment can't be brought down to target
        raise ValueError(f"starting shares unreachable (off by {miss:.3f}): check which firms are active in each segment")
    phone_v0, phone_gain = {}, {}
    for (s, z) in size:
        v = {j: appeal(firms[j], s, z, xi[j, s, z]) for j in active[s]}
        top = max(v.values()) / C.NEST_LAMBDA
        log_incl = C.NEST_LAMBDA * (math.log(sum(math.exp(x / C.NEST_LAMBDA - top) for x in v.values())) + top)
        s0 = C.PHONE_SHARE_2025[s]
        phone_v0[s, z] = math.log(s0 / (1 - s0)) + log_incl
        phone_gain[s, z] = C.PHONE_GAIN_PER_YEAR[s] / (s0 * (1 - s0))   # dV that moves the share by the target points
    return xi, phone_v0, phone_gain
