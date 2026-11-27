# Report: ai-20261127-151844-pilot8-archive-goal

Mode **ai**, model `claude-haiku-5-5`, 30 games (30 per cell), commit `ab1754d`, cost $0.014.
Label: pilot8-archive-goal · overrides: — · forced GoPro levers: —

Worlds: **1** Ban stays · Memory normal from 2027 · AI rising; **2** Ban stays · Memory normal from 2027 · AI collapsing; **3** Ban stays · Memory stays high · AI rising; **4** Ban stays · Memory stays high · AI collapsing; **5** Ban lifted 2027 · Memory normal from 2027 · AI rising; **6** Ban lifted 2027 · Memory normal from 2027 · AI collapsing; **7** Ban lifted 2027 · Memory stays high · AI rising; **8** Ban lifted 2027 · Memory stays high · AI collapsing

Differences under about 20 points are within noise at 30 games per cell (spec §11).

_Runs out of funds_ means GoPro needs more money than it has or than its parent has committed: not a forecast of bankruptcy (spec §5).

## Survival to 2030: GoPro with Starman

| strategy | world 1 |
|---|---|
| Status quo | 3% ±6 · share 22.1% · cash $151M |

## When and why GoPro runs out of funds

| strategy | version | ran out of funds | median year | unpaid debt | cash and credit used up | cash below threshold |
|---|---|---|---|---|---|---|
| Status quo | With Starman | 97% | 2027 | 0 | 28 | 1 |

## The government tender (with Starman)

| government tender | games | survival |
|---|---|---|
| won | 13 | 8% ±14 |
| lost | 17 | 0% ±0 |

## How the rivals played, by GoPro's strategy

| GoPro strategy | rival | avg price change | launches per year | R&D | marketing |
|---|---|---|---|---|---|
| Status quo | Company B | +1.3% | 1.71 | 22% | 11% |
| Status quo | Company C | +0.9% | 2.16 | 24% | 15% |

## Answer quality

| firm | decisions | clamped | fallback |
|---|---|---|---|
| Company A | 77 | 0.0% | 0.0% |
| Company B | 77 | 0.0% | 0.0% |
| Company C | 77 | 0.0% | 0.0% |

## What the agents said (a sample: illustrations, not causes; spec §15)

- **Status quo, With Starman, world 1, 2027, Company B:** Losses last year; keep prices, add two new models for novelty, invest in quality and scale to cut unit costs while holding dominant share. _Other ideas:_ Pursue Zone 1 brand recovery and reduce reliance on shops for better margins.
- **Status quo, With Starman, world 1, 2027, Company A:** Cash is zero with a 68.5 Cr credit line; cut losses, favour a single action launch, modest price cut in everyday, and shift to direct sales to save shop margin while keeping R&D to protect quality. _Other ideas:_ Consider exiting the everyday segment to cut overheads and focus cash on pro and action buyers.
- **Status quo, With Starman, world 1, 2027, Company C:** Losses are heavy and cash is ample; cut everyday prices to chase share, launch action and pro models for novelty, invest in quality and brand, and build scale to lower unit costs. _Other ideas:_ Explore exiting unprofitable everyday segment or partnering for cheaper components; push subscriptions harder.

## Cost

157,051 tokens in, 18,828 out, 275,003 read from cache; $0.014 across 4 batches.

## Reading (27 Nov 2026, against pilots 6 and 7 on the same branch)

| | pilot 6 | pilot 7 (costs from the 10-Q) | pilot 8 (archive capped, goal fixed) |
|---|---|---|---|
| reach 2030 | 9 / 30 | 15 / 30 (13 shells under 7%) | **1 / 30** (share 22%) |
| run out of funds | 2029–30 | 2029–30 | **2027: 16, 2028: 12** |
| footage sold, 2027 | $220M | $258M | **$43M** |
| GoPro 2027 profit, median | +94 | +157 | **−51** |
| GoPro median share 2026 / 27 / 28 | 10.2 / 6.6 / 11.4 | 9.9 / 4.3 / 4.8 | 9.9 / 5.5 / 12.7 (alive only) |
| fallback answers | 0 | 0 | 0 / 231 |
| cost | $0.032 | $0.035 | $0.014 |

Without the one-off archive sale, the With Starman finances bind: cash is 0 after the close and the parent's
credit line is $50M, while GoPro's 2026 cost base loses about $230M. The agents cut hard in 2027 (marketing 4–12%
of revenue, R&D mostly 20%, of a revenue already down to about $360M), camera revenue halves (297 → 135) and the
loss still runs past $50M in half the games. The rest fail in 2028. The $50M line is a provisional value
(`STARMAN_CREDIT_LINE`, sensitivity 0 / 150 in the spec).
