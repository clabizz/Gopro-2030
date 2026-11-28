Fairness check (27 Nov 2026): give GoPro its best shot and say why it loses where it does, with no API calls.

A search finds GoPro's best year-by-year levers for 2027-2030 against the rule-based rivals, With Starman (the parent covers every loss, so nothing ends a game early). Success is the study's own bar (config.JUDGED_A): in 2030 the camera business pays its own way (profit >= 0) and keeps a real share (>= SHARE_MIN); among plans that succeed the search keeps the one that needs the least parent money 2027-2030. Part 1 searches every world under the study's rules. Part 2 takes the best world where GoPro still fails and tilts it further in GoPro's favour, one cumulative rung at a time. Each row gives the best plan's 2030 accounts and the break-even revenue its costs need.

Each search: 300 random plans then 1,500 hill-climbing steps, every plan scored on the median of 8 games with the same luck. The search is a lower bound on GoPro's best. $M, 2030.

## 1. Every world, the study's rules

Rule agent = the dry-run's Status quo GoPro (R&D 15%, marketing 10%, one everyday and one action launch a year), close to what the AI agents chose in the pilots.

| world | 2030 share | 2030 profit | parent money 2027-30 | success | own revenue | gross margin | R&D+mkt+other | overheads | break-even own revenue | quality GoPro vs DJI |
|---|---|---|---|---|---|---|---|---|---|---|
| 1: ban stays, memory normal from 2027, AI rising: rule agent | 0.2% | -33 | 126 | no | 39 | 79% | 44 | 20 | 81 | 50 vs 70 |
| 1: ban stays, memory normal from 2027, AI rising: **best plan** | 10.0% | -12 | 159 | no | 319 | 22% | 55 | 22 | 341 | 50 vs 69 |
| 2: ban stays, memory normal from 2027, AI collapsing: rule agent | 0.2% | -38 | 149 | no | 24 | 82% | 38 | 19 | 70 | 50 vs 69 |
| 2: ban stays, memory normal from 2027, AI collapsing: **best plan** | 10.0% | -85 | 315 | no | 213 | -18% | 26 | 17 | never | 49 vs 69 |
| 3: ban stays, memory stays high, AI rising: rule agent | 0.2% | -37 | 203 | no | 32 | 75% | 41 | 20 | 81 | 50 vs 69 |
| 3: ban stays, memory stays high, AI rising: **best plan** | 10.0% | -163 | 623 | no | 307 | -28% | 52 | 21 | never | 49 vs 69 |
| 4: ban stays, memory stays high, AI collapsing: rule agent | 0.2% | -41 | 226 | no | 26 | 70% | 40 | 19 | 85 | 50 vs 69 |
| 4: ban stays, memory stays high, AI collapsing: **best plan** | 10.0% | -241 | 762 | no | 212 | -91% | 24 | 17 | never | 49 vs 69 |
| 5: ban lifted 2027, memory normal from 2027, AI rising: rule agent | 0.1% | -34 | 137 | no | 34 | 82% | 42 | 20 | 75 | 50 vs 70 |
| 5: ban lifted 2027, memory normal from 2027, AI rising: **best plan** | 10.0% | -104 | 424 | no | 310 | 22% | 128 | 22 | 683 | 60 vs 69 |
| 6: ban lifted 2027, memory normal from 2027, AI collapsing: rule agent | 0.1% | -38 | 158 | no | 21 | 88% | 37 | 19 | 64 | 50 vs 69 |
| 6: ban lifted 2027, memory normal from 2027, AI collapsing: **best plan** | 10.1% | -128 | 360 | no | 266 | -4% | 99 | 22 | never | 50 vs 70 |
| 7: ban lifted 2027, memory stays high, AI rising: rule agent | 0.1% | -37 | 200 | no | 26 | 84% | 39 | 19 | 69 | 50 vs 69 |
| 7: ban lifted 2027, memory stays high, AI rising: **best plan** | 10.0% | -250 | 923 | no | 306 | -28% | 125 | 21 | never | 60 vs 69 |
| 8: ban lifted 2027, memory stays high, AI collapsing: rule agent | 0.1% | -40 | 221 | no | 21 | 81% | 38 | 19 | 70 | 50 vs 69 |
| 8: ban lifted 2027, memory stays high, AI collapsing: **best plan** | 10.0% | -259 | 901 | no | 266 | -55% | 82 | 22 | never | 50 vs 70 |

## 2. World 1, tilted further in GoPro's favour (cumulative)

| rung | 2030 share | 2030 profit | parent money 2027-30 | success | own revenue | gross margin | R&D+mkt+other | overheads | break-even own revenue | quality GoPro vs DJI |
|---|---|---|---|---|---|---|---|---|---|---|
| + government tender always won | 10.0% | -3 | 146 | no | 334 | 23% | 63 | 25 | 311 | 50 vs 69 |
| + overheads fully follow revenue | 10.0% | +1 | 44 | **yes** | 327 | 20% | 62 | 13 | 290 | 50 vs 69 |

## 3. Every world, at most one launch per segment a year (every firm)

| world | 2030 share | 2030 profit | parent money 2027-30 | success | own revenue | gross margin | R&D+mkt+other | overheads | break-even own revenue | quality GoPro vs DJI |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 10.0% | -11 | 185 | no | 316 | 23% | 53 | 22 | 331 | 50 vs 69 |
| 2 | 10.1% | -83 | 314 | no | 212 | -18% | 23 | 17 | never | 49 vs 69 |
| 3 | 10.0% | -163 | 623 | no | 307 | -28% | 52 | 21 | never | 49 vs 69 |
| 4 | 10.0% | -241 | 762 | no | 212 | -91% | 24 | 17 | never | 49 vs 69 |
| 5 | 10.0% | -103 | 425 | no | 310 | 22% | 128 | 22 | 680 | 60 vs 69 |
| 6 | 10.0% | -120 | 578 | no | 241 | 1% | 81 | 29 | 8552 | 61 vs 69 |
| 7 | 10.0% | -250 | 923 | no | 306 | -28% | 125 | 21 | never | 60 vs 69 |
| 8 | 10.0% | -265 | 1156 | no | 229 | -72% | 57 | 28 | never | 58 vs 68 |

## Reading (27 Nov 2026, after giving every firm one R&D efficiency; MOMENTUM 0; 2026 test passes)

- **Alone is decided by history.** GoPro runs out of funds in 2026 in every game, from the real 2026 moves and the
  debt due that year, before any decision.
- **With Starman, no plan saves a camera-only GoPro in any world under the study's rules.** The best plan in the
  best world still loses $12M in 2030 at a 10% share, after $159M of parent money. Elsewhere it loses $85-265M a year.
  Only the best world plus two further tilts (tender always won, overheads that shrink fully with revenue) just
  breaks even: +$1M at a 10% share, quality 50 against DJI's 69.
- **Why: quality costs money GoPro doesn't have.** Every firm now buys quality at the same rate. To hold DJI's ~69,
  a firm needs about $200M of hardware R&D a year. GoPro's revenue is about $300M, and the menu caps R&D at 35% of it
  (about $100M), which holds 47. So the best plans give up on quality: cheap everyday cameras (−19% a year), little
  R&D and marketing, and a 10% share sold at a 20% gross margin, which does not cover the costs. Even unlimited money
  would hold only 80, so GoPro cannot buy a lasting lead either.
- **What the menu cannot do.** A parent that *invests*, funding R&D at DJI's scale (about $250M a year, nearly all of
  GoPro's revenue) rather than covering losses afterwards, is outside the 35% cap. So is any business other than
  cameras, subscriptions, footage and the tender. That is where "it has to change with Starman" begins. The engine
  can say that staying in cameras on GoPro's own money fails; it cannot say what the alternative earns.
- **The earlier "GoPro can win" result came from the engine, not the plan.** Per-firm efficiencies gave each GoPro
  R&D dollar 1.24 quality points against DJI's 0.67 (appendix). Before trusting this result, the search uses 3
  restarts. Rivals are rule agents here; the AI study run is the check against AI rivals.

## The best plans (GoPro's levers, 2027 → 2030)

**1: ban stays, memory normal from 2027, AI rising**
- 2027: price EV -19%, AE +3%, PC +16%; launches {'EV': 1, 'AE': 2, 'PC': 0}; R&D 11% (software 5%); marketing 4%; scale 14%; data 0%; direct -6%
- 2028: price EV -19%, AE +3%, PC +16%; launches {'EV': 1, 'AE': 0, 'PC': 0}; R&D 10% (software 27%); marketing 4%; scale 15%; data 2%; direct -5%
- 2029: price EV -19%, AE +3%, PC +16%; launches {'EV': 1, 'AE': 0, 'PC': 0}; R&D 10% (software 27%); marketing 4%; scale 15%; data 1%; direct -6%
- 2030: price EV -19%, AE +3%, PC +16%; launches {'EV': 1, 'AE': 0, 'PC': 0}; R&D 6% (software 7%); marketing 3%; scale 0%; data 14%; direct -6%

**2: ban stays, memory normal from 2027, AI collapsing**
- 2027: price EV -20%, AE +10%, PC +7%; launches {'EV': 1, 'AE': 1, 'PC': 1}; R&D 6% (software 5%); marketing 4%; scale 14%; data 15%; direct -3%
- 2028: price EV -20%, AE +10%, PC +7%; launches {'EV': 1, 'AE': 0, 'PC': 0}; R&D 5% (software 1%); marketing 4%; scale 14%; data 15%; direct -3%
- 2029: price EV -20%, AE +10%, PC +7%; launches {'EV': 1, 'AE': 0, 'PC': 0}; R&D 7% (software 1%); marketing 5%; scale 15%; data 1%; direct -3%
- 2030: price EV -20%, AE +10%, PC +7%; launches {'EV': 1, 'AE': 0, 'PC': 0}; R&D 5% (software 1%); marketing 4%; scale 0%; data 1%; direct -3%

**3: ban stays, memory stays high, AI rising**
- 2027: price EV -19%, AE +3%, PC +16%; launches {'EV': 1, 'AE': 1, 'PC': 1}; R&D 11% (software 5%); marketing 4%; scale 15%; data 0%; direct -6%
- 2028: price EV -19%, AE +3%, PC +16%; launches {'EV': 1, 'AE': 0, 'PC': 0}; R&D 10% (software 27%); marketing 4%; scale 15%; data 2%; direct -5%
- 2029: price EV -19%, AE +3%, PC +16%; launches {'EV': 1, 'AE': 0, 'PC': 0}; R&D 10% (software 27%); marketing 4%; scale 15%; data 1%; direct -6%
- 2030: price EV -19%, AE +3%, PC +16%; launches {'EV': 1, 'AE': 0, 'PC': 0}; R&D 6% (software 7%); marketing 3%; scale 0%; data 13%; direct -6%

**4: ban stays, memory stays high, AI collapsing**
- 2027: price EV -20%, AE +10%, PC +7%; launches {'EV': 1, 'AE': 1, 'PC': 1}; R&D 6% (software 5%); marketing 4%; scale 15%; data 15%; direct -3%
- 2028: price EV -20%, AE +10%, PC +7%; launches {'EV': 1, 'AE': 0, 'PC': 0}; R&D 5% (software 1%); marketing 4%; scale 14%; data 15%; direct -3%
- 2029: price EV -20%, AE +10%, PC +7%; launches {'EV': 1, 'AE': 0, 'PC': 0}; R&D 7% (software 1%); marketing 5%; scale 15%; data 0%; direct -3%
- 2030: price EV -20%, AE +10%, PC +7%; launches {'EV': 1, 'AE': 0, 'PC': 0}; R&D 5% (software 1%); marketing 4%; scale 0%; data 0%; direct -3%

**5: ban lifted 2027, memory normal from 2027, AI rising**
- 2027: price EV -16%, AE -0%, PC +12%; launches {'EV': 1, 'AE': 0, 'PC': 1}; R&D 33% (software 20%); marketing 5%; scale 15%; data 7%; direct -9%
- 2028: price EV -16%, AE -11%, PC +6%; launches {'EV': 1, 'AE': 0, 'PC': 0}; R&D 33% (software 20%); marketing 5%; scale 14%; data 7%; direct -9%
- 2029: price EV -16%, AE -0%, PC +12%; launches {'EV': 1, 'AE': 0, 'PC': 0}; R&D 33% (software 20%); marketing 5%; scale 15%; data 4%; direct -8%
- 2030: price EV -16%, AE -0%, PC +12%; launches {'EV': 1, 'AE': 0, 'PC': 0}; R&D 33% (software 21%); marketing 5%; scale 0%; data 10%; direct -9%

**6: ban lifted 2027, memory normal from 2027, AI collapsing**
- 2027: price EV -18%, AE -14%, PC +18%; launches {'EV': 2, 'AE': 0, 'PC': 0}; R&D 11% (software 53%); marketing 13%; scale 14%; data 1%; direct -3%
- 2028: price EV -18%, AE -14%, PC +18%; launches {'EV': 2, 'AE': 0, 'PC': 0}; R&D 14% (software 48%); marketing 4%; scale 14%; data 1%; direct -3%
- 2029: price EV -18%, AE -14%, PC +18%; launches {'EV': 2, 'AE': 0, 'PC': 0}; R&D 5% (software 44%); marketing 13%; scale 15%; data 2%; direct +4%
- 2030: price EV -18%, AE -14%, PC +18%; launches {'EV': 2, 'AE': 0, 'PC': 0}; R&D 14% (software 15%); marketing 13%; scale 0%; data 1%; direct +2%

**7: ban lifted 2027, memory stays high, AI rising**
- 2027: price EV -16%, AE -0%, PC +12%; launches {'EV': 1, 'AE': 0, 'PC': 1}; R&D 33% (software 20%); marketing 5%; scale 15%; data 7%; direct -9%
- 2028: price EV -16%, AE -11%, PC +6%; launches {'EV': 1, 'AE': 0, 'PC': 0}; R&D 33% (software 20%); marketing 5%; scale 15%; data 7%; direct -9%
- 2029: price EV -16%, AE -0%, PC +12%; launches {'EV': 1, 'AE': 0, 'PC': 0}; R&D 33% (software 20%); marketing 5%; scale 15%; data 4%; direct -8%
- 2030: price EV -16%, AE -0%, PC +12%; launches {'EV': 1, 'AE': 0, 'PC': 0}; R&D 33% (software 21%); marketing 5%; scale 0%; data 8%; direct -9%

**8: ban lifted 2027, memory stays high, AI collapsing**
- 2027: price EV -18%, AE -14%, PC +18%; launches {'EV': 3, 'AE': 0, 'PC': 0}; R&D 13% (software 22%); marketing 11%; scale 15%; data 0%; direct -3%
- 2028: price EV -18%, AE -14%, PC +18%; launches {'EV': 2, 'AE': 0, 'PC': 0}; R&D 13% (software 22%); marketing 11%; scale 14%; data 0%; direct -3%
- 2029: price EV -18%, AE -14%, PC +18%; launches {'EV': 2, 'AE': 0, 'PC': 0}; R&D 13% (software 22%); marketing 11%; scale 15%; data 0%; direct +4%
- 2030: price EV -18%, AE -14%, PC +18%; launches {'EV': 2, 'AE': 0, 'PC': 0}; R&D 13% (software 22%); marketing 11%; scale 0%; data 0%; direct +2%

**world 1 + government tender always won**
- 2027: price EV -19%, AE +3%, PC +16%; launches {'EV': 1, 'AE': 2, 'PC': 0}; R&D 11% (software 5%); marketing 4%; scale 15%; data 0%; direct -6%
- 2028: price EV -19%, AE +3%, PC +16%; launches {'EV': 1, 'AE': 0, 'PC': 0}; R&D 10% (software 27%); marketing 4%; scale 15%; data 2%; direct -5%
- 2029: price EV -19%, AE +3%, PC +16%; launches {'EV': 1, 'AE': 0, 'PC': 0}; R&D 10% (software 27%); marketing 4%; scale 15%; data 1%; direct -6%
- 2030: price EV -19%, AE +3%, PC +16%; launches {'EV': 1, 'AE': 0, 'PC': 0}; R&D 6% (software 6%); marketing 3%; scale 0%; data 12%; direct -6%

**world 1 + overheads fully follow revenue**
- 2027: price EV -19%, AE +3%, PC +16%; launches {'EV': 1, 'AE': 1, 'PC': 0}; R&D 6% (software 5%); marketing 4%; scale 14%; data 0%; direct -6%
- 2028: price EV -19%, AE +3%, PC +16%; launches {'EV': 1, 'AE': 0, 'PC': 0}; R&D 10% (software 27%); marketing 4%; scale 6%; data 2%; direct -5%
- 2029: price EV -19%, AE +3%, PC +16%; launches {'EV': 1, 'AE': 0, 'PC': 0}; R&D 10% (software 27%); marketing 4%; scale 9%; data 1%; direct -6%
- 2030: price EV -19%, AE +3%, PC +16%; launches {'EV': 1, 'AE': 0, 'PC': 0}; R&D 6% (software 7%); marketing 3%; scale 0%; data 12%; direct -6%

## Appendix: before the fix, the world-1 plan against the AI rivals (old per-firm efficiencies)

The plan held constant 2027-2030 (prices EV −10%, AE −2%, PC +3%; 2 action and 1 pro launch a year; R&D 30%, software 5%;
marketing 6%; scale 1%; data 5%; direct −3%) was pinned with `--force`. Status quo, With Starman, world 1, 30 games:
the same cell as pilot 9, where the AI agent played GoPro. Run: `reports/archive/ai-20261127-195142-bestplan-vs-ai-fixed` ($0.036).

| GoPro | rivals | profit ≥ 0 and share ≥ 10% in 2030 | 2030 share | parent money | 2030 hardware | 2030 quality GoPro / DJI |
|---|---|---|---|---|---|---|
| AI agent (pilot 9) | AI | 1 / 30 | 0% | — | — | 67 / 69 in 2028 |
| best plan | rule agents | 21 / 30 | 20.5% | $3M | $1,454M | 84 / 70 |
| best plan | **AI** | **27 / 30** | **36.7%** | **$0** | **$2,110M** | 87 / 70 |

The AI rivals put 30% of revenue into R&D and 12% into marketing (B 2.4 launches a year, C 2.8), yet DJI's quality stays
near 70. **Why:** the engine sets each firm's R&D efficiency so that its 2025 spending just holds its 2025 quality
(steady_efficiencies). GoPro held quality 80 on $89M of hardware R&D, so each of its dollars buys 1.24. DJI held 62 on
$231M, so each of its dollars buys 0.67, and Insta360's buys 0.32. With every dollar going to R&D, GoPro's quality could
reach 148 and DJI's only 80. This tilt favours GoPro, and it is the reason a high-R&D GoPro wins. $2.1B of hardware
would be almost twice GoPro's 2021 peak.

Bug found and fixed on the way: `--force` used to replace GoPro's real 2026 moves as well (sim/run.py, test added).
Every earlier `--force` run, including the first try of this one (`results/ai-20261127-165606-bestplan-vs-ai`), is invalid.
