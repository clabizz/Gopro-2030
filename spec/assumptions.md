# GoPro 2030 — model functions and assumptions

Written 17 Nov 2026 and kept up to date for the formulas (last 28 Nov 2026). **The numbers now live elsewhere** and win over this file:
company numbers in `data/companies/*.toml`, everything else in `config.py` (calibrated weights since 25 Nov 2026).

**Status codes**
- **D** = from data (source named)
- **C** = calibrated on company-reported revenue 2023–2025 and Jiqian shares 2022 and 2025 (plan B, data-check.md)
- **A** = assumed, fixed
- **S** = assumed, varied in the sensitivity analysis

**Notation**
- t = year (2025 = 0, experiments t = 1…5)
- j = firm (A, B, C)
- s = segment (EV everyday, AE action enthusiasts, PC pro creators)
- z = zone (US, RoW)
- All spending levers are a % of **last year's** revenue, so the budget is known when the agent decides.

---

## 1. Market size

```
Potential buyers  M[s,z,t] = M0 · share_s · share_z · (1 + g)^t · (1 + ε_g)
```

| Parameter | Value | Status | Note |
|---|---|---|---|
| M0, potential buyers 2025 | camera units 2025 ÷ (1 − smartphone share 2025) | D + A | Units from one source and one perimeter only |
| share_s (EV / AE / PC) | 50 / 40 / 10 | S | Sensitivity: 50 / 35 / 15 |
| share_z (US) | 1/3 | S | Sensitivity: 25% / 40% |
| g, yearly growth | 10% | S | Sensitivity: 0% / 20% |
| ε_g, growth shock | Normal(0, 5 pts) | A | Seeded |
| Other brands | 3% of camera units, fixed | A | Removed before the logit |

## 2. Customer choice (one function per segment and zone)

```
Appeal of camera j:
V[j,s,z] = ξ_j + βQ_s·Q_j + βN_s·N[j,s,z] + βB_s·B[j,z] + βA_s·ln(Avail_j) − α_s·ln(P[j,s] / Pref_s)

Smartphone:
V0[s,t] = v0_s + γ_s·t

Nested logit: cameras in one nest with parameter λ, smartphone outside it.
Share_j = e^(V_j/λ)/D · D^λ / (e^V0 + D^λ),  where D = Σ_k e^(V_k/λ) over firms active in s
```

| Parameter | EV | AE | PC | Status |
|---|---|---|---|---|
| Pref_s, reference price | $234 | $449 | $649 | D (launch price bands) |
| α_s, price sensitivity | base × 1.5 | base | base × 0.4 | base **C**, multipliers **S** |
| βQ_s, quality | base × 0.5 | base | base × 2 | A |
| βN_s, novelty | base | base × 1.5 | base × 0.5 | A |
| βB_s, brand | base × 1.5 | base | base × 0.5 | A |
| βA_s, shop presence | base × 1.5 | base | base × 0.3 | A |
| Smartphone share 2025 (sets v0_s) | 60% | 30% | 10% | A |
| γ_s, smartphone gain per year | set so its share of buyers rises ~+1 pt/yr | ~+0.5 pt/yr | 0 | A (slow: the camera market still grew 61% in 2025) |
| λ, nest parameter | 0.6 | 0.6 | 0.6 | A |
| ξ_j, firm constants | — | — | — | **C** |

- **Active in a segment:** the firm launched there in the last 3 years. Otherwise its product is discontinued: no share, and no segment fixed cost.
- **US ban:** B's launches after the ban starts don't add novelty in US. Its US range ages.

## 3. Quality (company-wide)

```
Q[t+1] = Q[t]·(1 − δQ) + η_j · kQ · (1 − e^(−RD_hw / cQ)) · (1 + ε_RD)
RD_hw = R&D · (1 − software share)
```

| Parameter | Value | Status |
|---|---|---|
| δQ, decay (the frontier moves) | 10%/yr | A |
| η, R&D efficiency | one value for every firm (0.672): the market's 2025 quality held on the market's 2025 R&D (27 Nov 2026). Per firm it gave each GoPro dollar 1.24 points against DJI's 0.67. The company files' 1.4 / 1.1 are used only in the 2023–2025 replay | A |
| kQ, cQ, return curve | 11.9 pts/yr at most, $100M: saturating, so no budget buys a lead for ever (27 Nov 2026); GoPro's 2025 gain as before | A |
| ε_RD, R&D shock | Normal(0, 12.5%), halved 27 Nov 2026: it drove most of the luck | A |
| Q at start | from qualitative benchmark | A |

## 4. Software index (company-wide)

```
SW[t+1] = SW[t]·(1 − δSW) + kSW · ln(1 + RD_sw / cSW)
```

Effects: it slows novelty decay (section 5) and raises the subscription attach rate (section 10).

| Parameter | Value | Status |
|---|---|---|
| δSW, decay | 15%/yr | A |
| SW at start | A mid, B mid, C high | A |

## 5. Range novelty (per firm, segment and zone)

```
N[t+1] = N[t]·(1 − δN·(1 − σ·SW/100)) + launches_s · kN · LaunchHit
LaunchHit ~ 0 with prob. 20% (flop), else LogNormal(0, 0.3) / 0.8, so the average launch is worth 1, as in the
calibration replay, which counts every launch as an average one (27 Nov 2026)
```

| Parameter | Value | Status |
|---|---|---|
| δN, base decay | 50%/yr (a model ages in ~2 years) | A |
| σ, how much software slows decay | up to −30% | A |
| Flop probability | 20% | A |
| Launch cost | $15M per launch, paid out of hardware R&D (less R&D left for quality); only what R&D can't cover is extra spending (27 Nov 2026: real R&D already includes launches) | A |

## 6. Brand (per firm and zone)

```
B[z,t+1] = B[z,t]·(1 − δB) + kB · ln(1 + Mkt_z / (cB · M_z))
Mkt_US = Mkt · US share lever
```

Marketing is scaled by zone size, so the same dollars count for more in the smaller zone.

| Parameter | Value | Status |
|---|---|---|
| δB, decay | 10%/yr (slow) | A |
| B at start | A high, B high, C mid | A |

## 7. Shop presence and channel

```
Avail_j = a_min + (1 − a_min) · r_j       r = retail share of sales
|Δr| ≤ 10 pts per year
```

| Parameter | Value | Status |
|---|---|---|
| a_min, presence when 100% direct | 0.3 | A |
| r at start | A high, B mid, C mid | A |

## 8. Price

```
P[j,s,t] = P[j,s,t−1] · (1 + Δp_s),   Δp_s ∈ [−20%, +20%]
```

Starting prices: each firm's 2025 price in the segment's band. **Status:** D.

## 9. Unit cost and the scale programme

```
c[j,s,z,t] = c_base_s · K_j[t] · (1 + mem[t]·m_s) · (1 + tariff[j,z,t])
K[t+1] = max(K_min, K[t] · (1 − kK · ln(1 + Scale$/cK) · (units_j / units_ref)^θ))
```

| Parameter | Value | Status |
|---|---|---|
| c_base_s, base cost | EV / AE / PC, from margins | S (±20%) |
| m_s, memory share of cost | 15% | A |
| mem[t], memory premium | high = +410%: fitted to GoPro's 2026 camera margin, −2.7% (10-Q Q3 2026, 9 months; 26.6% a year earlier). Memory is up over 600% since Q4 2025 (10-Q), so the whole fall is put on memory. Normal = 0 | scenario, FIT |
| tariff[j,US] | per firm, by where it manufactures | A — **decide** |
| K at start | A 0.962 (2025 replay camera margin = 26.3%, 10-K gross profit less subscriptions at their 71% margin), B 0.88, C 1.11 | A, D |
| θ, scale exponent | 0.5 (bigger volume, bigger return) | A |
| K_min, floor | 0.75 | A |

## 10. Revenue per unit, channel cost and subscriptions

```
Net price per unit = P · (r·(1 − m_retail) + (1 − r)) − (1 − r)·c_direct
Subs[t+1] = ρ·Subs[t] + Σ_s attach_s·units[j,s]·rate_j·(1 + κ·SW/100)
SubRevenue = Subs · price_sub · (1 − service_cost)
```

| Parameter | Value | Status |
|---|---|---|
| m_retail, retailer margin | 30% | A — **decide**: one rate, or per firm |
| c_direct, cost per direct sale | 8% of price | A |
| ρ, renewal | 68% (Q4 2025) | D — 10-K FY2025 |
| price_sub | ≈ $47/yr (subscription revenue ÷ subscribers) | D — 10-Q Q3 2026 |
| attach_s (EV / AE / PC) | 10% / 25% / 40% | A |
| rate_j, firm's subscription rate (company file) | A 1.44 (35% of cameras, as in 2025), B 0 (no subscription business), C 1 | D / A |
| κ, software effect on attach | up to +30% | A |
| service_cost | 25% of sub revenue | A |
| Subs at start | A from 10-K; B ~0; C small | D / A |

## 11. Footage archive and data licensing

```
New hours each year  = h · Subs · consent
Unsold[t+1]          = Unsold[t] − Sold[t] + new hours
Sold[t]              = Unsold[t] · 20% · (1 − e^(−Data$ / cD))   saturating; at most a fifth a year (27 Nov 2026)
DataRevenue          = Sold · 60 · price_per_min[t] · 50%
```

The back catalogue can be sold once (exclusive licence). New uploads refill it.

| Parameter | Value | Status |
|---|---|---|
| h, hours uploaded per subscriber per year | to set | A |
| consent, share of users who opt in | 20% | A |
| Unsold at start | A large; B, C ~0 | A |
| Revenue share to firm | 50% | D — to verify |
| price_per_min path | **conflict, see decisions** | scenario |

## 12. Government segment ("with Starman" version only)

One tender, one draw (simplified 18 Nov).

```
At the start of 2027 GoPro bids once:
p_win = clamp(0.5 + slope · (Q_A[2027] − Q_ref), 0.1, 0.9)
Won:  GovRevenue = G · gov margin, every year 2027–2030
Lost: nothing
```

| Parameter | Value | Status |
|---|---|---|
| G, segment revenue per year | $ | S |
| Gov margin | 30% | A |
| Q_ref, reference quality | A's 2026 starting quality, so doing nothing = 50% | A |
| slope, win chance per quality point | +2 pts | A |
| Starting cash with Starman | ≈ 0 (buyer's money pays shareholders and lenders, not operations) | D — 10-Q Q3 2026 |
| Starman credit line, cap on losses it covers | none: the parent covers every loss and the study measures how much (27 Nov 2026; the contract commits no money after closing) | S ($0 / $50M / $150M) |

Agent A is told: the segment exists, its size, the tender is in 2027, better technology raises the odds. Not the formula.
Reporting: split games into won / lost after the run; forced runs (always wins / always loses) give the bounds.

## 13. Profit, cash and survival

```
Revenue = Σ units·net price + SubRevenue + DataRevenue + GovRevenue
Costs   = Σ units·c + R&D + Mkt + Scale$ + Data$ + max(0, launches·launch cost − hardware R&D)
          + F_j·(½ + ½·Rev[t]/Rev_2025) + F_s·(active segments − segments active in 2025) + interest
(F_j is the file's overheads, which already pay for the 2025 segments: 27 Nov 2026, was charged on top)
Cash[t+1] = Cash[t] + Revenue − Costs − debt due[t]
A fails if Cash < C_min at the end of two consecutive years (one year below is a warning the agent sees),
or immediately if a debt payment falls due and Cash < the amount due (no refinancing).
With Starman: the parent covers every loss (parent_funding), so A cannot run out of funds.
```

| Parameter | Value | Status |
|---|---|---|
| F_j, firm fixed cost | from 10-K for A | D / A |
| F_s, fixed cost per active segment | $ | A |
| Debt and maturities (A alone) | from 10-K | D |
| Interest rate | from 10-K | D |
| Taxes | none (loss carry-forwards) | A |
| C_min, failure threshold | $25M (≈ one month of operating costs) | S ($12.5M / $37.5M) |
| Refinancing (alone only) | none: unpaid debt = failure | S: rolled over 1 year at 15% (4 strategies × best and worst world × 30 games) |
| B, C negative cash | allowed (credit line) | A |

## 14. Scenario paths (2026 identical everywhere)

| Variable | 2026 | Favourable to A, 2027→2030 | Unfavourable, 2027→2030 |
|---|---|---|---|
| US ban on B | active | stays | lifted 2027 |
| Memory premium | high | normal from 2027 | high to 2030 |
| AI price per minute | **? (decide)** | rises to $3 | falls to $0.20 |
| Tariffs | current | same in all | same in all |

## 15. Shocks (seeded; game k uses seed k in every cell)

| Shock | Distribution |
|---|---|
| Market growth | Normal(0, 5 pts) |
| Launch result | 20% flop, else LogNormal(0, 0.3) |
| R&D result | Normal(0, 12.5%) |
| Memory and AI prices | Normal(0, 10%) around the scenario path |
| Government tender | one draw in 2027 (section 12) |

## 16. What each agent sees

| Information | A (GoPro) | B (DJI) | C (Insta360) |
|---|---|---|---|
| Its own full state and history | ✓ | ✓ | ✓ |
| Rivals' prices, launches, shares (last year) | ✓ | ✓ | ✓ |
| A's finances (listed, US) | own | ✓ last annual report | ✓ last annual report |
| C's finances (listed, China) | ✓ last annual report | ✓ last annual report | own |
| B's finances (private) | ✗ | own | ✗ |

"Finances" = revenue, profit, cash, R&D and marketing spend, as of last year.

Added 27 Nov 2026 (fix branch, after pilot 5): each firm also sees last year's accounts (revenue by source, cost of cameras,
its decisions, overheads) and A sees the loss it can absorb this year before running out of funds; the rules state the launch
and segment costs and that licensed footage leaves the archive. The briefing's margin is on cameras only, and A's cash is the
cash after the Starman close. Agents decide from 2027: 2026 is played with every firm's real moves.

**Money is disguised.** Every amount in a prompt is multiplied by one hidden constant **k = 1.37** and shown in "credits (Cr)". Same k for every firm and every amount, so all ratios stay true. Percent levers need no conversion back; the engine keeps real dollars. Examples: a $399 camera shows as 547 Cr, $800M revenue as 1,096M Cr. The recognition test compared k = 0.62 and k = 1.37 and 1.37 was recognised less (24 Nov 2026). Unit volumes and shares are not scaled.

## 17. Build note: switching AI model

Default model `claude-haiku-5-5` for every call; another only with `--model` (API rules: spec.md §13). One call point: `ask(model, system, user) → JSON`. Two adapters, picked by the model name: the Anthropic SDK for `claude-*` (Message Batches, prompt caching, structured outputs, thinking disabled), an OpenAI-compatible client for anything else (local Qwen through Ollama, Gemini). Every logged decision and every saved answer carries the model ID, so switching never reuses another model's answers. Our own validator checks every answer whatever the provider. Batch mode is per adapter; local Qwen runs one call at a time.

---

## Decisions taken while building

1. **AI price in 2026:** $1.50 a minute in every world; the paths diverge from 2027.
2. **Tariffs:** per firm, by where it manufactures for Zone 1 (A 0%, B and C 7.5%).
3. **Retailer margin:** one rate (30%); A's exposure comes from its high retail share.
4. **Data licensing:** exclusive, each hour sold once.
5. **Failure rule:** two consecutive years below C_min = $25M, an unpaid debt, or cash and credit used up.
6. **B and C:** may run negative cash and cannot fail.
7. **Debt at maturity:** if A can't pay a debt when due it runs out of funds at once; refinancing only in a sensitivity run.
8. **Sensitivity runs:** the list in spec §11 and the README; not yet run on the final engine.
