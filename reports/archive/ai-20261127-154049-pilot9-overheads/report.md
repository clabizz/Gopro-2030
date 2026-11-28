# Report: ai-20261127-154049-pilot9-overheads

Mode **ai**, model `claude-haiku-5-5`, 30 games (30 per cell), commit `514cf16`, cost $0.016.
Label: pilot9-overheads · overrides: — · forced GoPro levers: —

Worlds: **1** Ban stays · Memory normal from 2027 · AI rising; **2** Ban stays · Memory normal from 2027 · AI collapsing; **3** Ban stays · Memory stays high · AI rising; **4** Ban stays · Memory stays high · AI collapsing; **5** Ban lifted 2027 · Memory normal from 2027 · AI rising; **6** Ban lifted 2027 · Memory normal from 2027 · AI collapsing; **7** Ban lifted 2027 · Memory stays high · AI rising; **8** Ban lifted 2027 · Memory stays high · AI collapsing

Differences under about 20 points are within noise at 30 games per cell (spec §11).

_Runs out of funds_ means GoPro needs more money than it has or than its parent has committed: not a forecast of bankruptcy (spec §5).

## Survival to 2030: GoPro with Starman

| strategy | world 1 |
|---|---|
| Status quo | 3% ±6 · share 31.1% · cash $496M |

## When and why GoPro runs out of funds

| strategy | version | ran out of funds | median year | unpaid debt | cash and credit used up | cash below threshold |
|---|---|---|---|---|---|---|
| Status quo | With Starman | 97% | 2028 | 0 | 25 | 4 |

## The government tender (with Starman)

| government tender | games | survival |
|---|---|---|
| won | 12 | 8% ±16 |
| lost | 18 | 0% ±0 |

## How the rivals played, by GoPro's strategy

| GoPro strategy | rival | avg price change | launches per year | R&D | marketing |
|---|---|---|---|---|---|
| Status quo | Company B | +1.3% | 1.82 | 22% | 11% |
| Status quo | Company C | +1.0% | 2.24 | 25% | 15% |

## Answer quality

| firm | decisions | clamped | fallback |
|---|---|---|---|
| Company A | 84 | 0.0% | 0.0% |
| Company B | 84 | 0.0% | 0.0% |
| Company C | 84 | 0.0% | 0.0% |

## What the agents said (a sample: illustrations, not causes; spec §15)

- **Status quo, With Starman, world 1, 2028, Company A:** Cash is thin and share is slipping; new everyday and action models refresh range, modest price cut defends everyday, scale and data lift margins. _Other ideas:_ Partner with a smartphone maker for bundled camera modules; exit everyday in Zone 2 if losses persist.
- **Status quo, With Starman, world 1, 2028, Company A:** Cash near zero and two warning years; need cost cuts via scale, sell more direct, refresh ranges cheaply, and rebuild brand to regain share. _Other ideas:_ Exit weakest segment or Zone to cut overheads; seek funding or partnership to stabilise cash.
- **Status quo, With Starman, world 1, 2028, Company C:** Cash is falling and we lose money; we need quality and newness to compete with A, cut everyday price to gain share, and push scale to lower unit costs. _Other ideas:_ Lift pro-segment quality and consider exiting the weakest segment to save overheads.

## Cost

180,848 tokens in, 21,694 out, 318,838 read from cache; $0.016 across 4 batches.

## Reading (27 Nov 2026, against pilots 7 and 8 on the same branch)

| | pilot 7 | pilot 8 (archive capped, goal fixed) | pilot 9 (overheads follow revenue) |
|---|---|---|---|
| reach 2030 | 15 / 30 (13 shells) | 1 / 30 | **1 / 30** (share 31%) |
| run out of funds | 2029–30 | 2027: 16, 2028: 12 | 2027: 12, 2028: 13, 2029: 4 |
| GoPro 2027 profit, median | +157 | −51 | −43 |
| GoPro camera revenue 2026 → 2027 | 297 → 141 | 297 → 135 | 297 → 142 |
| fallback answers | 0 | 0 | 0 / 252 |

The rule agents' 44% in the dry-run are shells too (camera revenue $39M in 2028). In every version GoPro's
camera revenue halves in 2027.

**What halves it** (2027 from the real 2026, rivals as rule agents, 10 games, median):

| GoPro's 2027 move | camera revenue | profit | quality |
|---|---|---|---|
| rule agent (R&D 15%, marketing 10% of 2026 revenue) | 135 | −29 | 71.2 |
| marketing back to 2026 dollars | 146 | −80 | 71.2 |
| R&D back to 2026 dollars | 222 | −52 | 75.1 |
| **R&D back to 2026 dollars, marketing 5%** | **216** | **−35** | 75.1 |
| no launches | 61 | −42 | 74.2 |

Quality decides: four quality points are worth about 60% more camera revenue, and quality loses 10% a year without
R&D. Marketing barely moves sales. Levers are a share of last year's revenue, so the agents' usual "R&D 20%" of a
revenue that fell to about $360M is a 40% cut in dollars: the AI agents never see that. Keeping R&D dollars and
cutting marketing keeps two thirds of the camera business inside the $50M credit line in 2027.
