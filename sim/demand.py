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


def calibrate(firms, xi_iters=200, target_shares=C.TARGET_SHARES_2025):
    """Firm constants ξ so 2025 camera shares match Jiqian; then the phone's level and yearly gain per segment and zone.
    shortcut: one ξ per firm for all segments and zones, fitted on the aggregate; step 3 fits the rest on revenue."""
    target = {j: target_shares[j] / sum(target_shares.values()) for j in C.FIRMS}
    size = {(s, z): C.SEGMENT_SHARE[s] * (C.US_SHARE if z == "US" else 1 - C.US_SHARE) for s in C.SEGMENTS for z in C.ZONES}
    xi = {j: 0.0 for j in C.FIRMS}
    for _ in range(xi_iters):                              # BLP-style contraction on within-camera shares
        agg = {j: 0.0 for j in C.FIRMS}
        for (s, z), w in size.items():
            v = {j: appeal(firms[j], s, z, xi[j]) for j in C.FIRMS if firms[j]["last_launch"][s] is not None}
            within, _ = shares(v, -1e9)                    # phone off: shares inside the camera nest
            for j in within:
                agg[j] += w * within[j]
        for j in C.FIRMS:
            xi[j] += math.log(target[j]) - math.log(agg[j])
    miss = max(abs(agg[j] - target[j]) for j in C.FIRMS)
    if miss > 0.005:                                       # e.g. a firm alone in a segment can't be brought down to target
        raise ValueError(f"starting shares unreachable (off by {miss:.3f}): check which firms are active in each segment")
    phone_v0, phone_gain = {}, {}
    for (s, z) in size:
        v = {j: appeal(firms[j], s, z, xi[j]) for j in C.FIRMS if firms[j]["last_launch"][s] is not None}
        top = max(v.values()) / C.NEST_LAMBDA
        log_incl = C.NEST_LAMBDA * (math.log(sum(math.exp(x / C.NEST_LAMBDA - top) for x in v.values())) + top)
        s0 = C.PHONE_SHARE_2025[s]
        phone_v0[s, z] = math.log(s0 / (1 - s0)) + log_incl
        phone_gain[s, z] = C.PHONE_GAIN_PER_YEAR[s] / (s0 * (1 - s0))   # dV that moves the share by the target points
    return xi, phone_v0, phone_gain
