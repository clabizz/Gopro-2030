# Report: ai-20261125-172054-pilot

Mode **ai**, model `claude-haiku-5-5`, 30 games (30 per cell), commit `7f11d44`, cost $0.023.
Label: pilot · overrides: — · forced GoPro levers: —

Worlds: **1** Ban stays · Memory normal from 2027 · AI rising; **2** Ban stays · Memory normal from 2027 · AI collapsing; **3** Ban stays · Memory stays high · AI rising; **4** Ban stays · Memory stays high · AI collapsing; **5** Ban lifted 2027 · Memory normal from 2027 · AI rising; **6** Ban lifted 2027 · Memory normal from 2027 · AI collapsing; **7** Ban lifted 2027 · Memory stays high · AI rising; **8** Ban lifted 2027 · Memory stays high · AI collapsing

Differences under about 20 points are within noise at 30 games per cell (spec §11).

_Runs out of funds_ means GoPro needs more money than it has or than its parent has committed: not a forecast of bankruptcy (spec §5).

## Survival to 2030: GoPro with Starman

| strategy | world 1 |
|---|---|
| Status quo | 10% ±11 · share 58.6% · cash $186M |

## When and why GoPro runs out of funds

| strategy | version | ran out of funds | median year | unpaid debt | cash below threshold |
|---|---|---|---|---|---|
| Status quo | With Starman | 90% | 2028 | 8 | 19 |

## The government tender (with Starman)

| government tender | games | survival |
|---|---|---|
| won | 13 | 15% ±20 |
| lost | 9 | 11% ±21 |

## How the rivals played, by GoPro's strategy

| GoPro strategy | rival | avg price change | launches per year | R&D | marketing |
|---|---|---|---|---|---|
| Status quo | Company B | +0.4% | 2.33 | 23% | 11% |
| Status quo | Company C | -2.8% | 2.96 | 24% | 11% |

## Answer quality

| firm | decisions | clamped | fallback |
|---|---|---|---|
| Company A | 83 | 0.0% | 0.0% |
| Company B | 83 | 1.2% | 0.0% |
| Company C | 83 | 0.0% | 0.0% |

## What the agents said (a sample: illustrations, not causes; spec §15)

- **Status quo, With Starman, world 1, 2026, Company B:** Memory costs are high, so raise prices modestly while keeping volume. Launch in Zone 2 only, given the restriction. Invest in R&D, scale and data to protect lead. _Other ideas:_ Lobby to lift the Zone 1 launch restriction; hedge memory chip supply with long-term contracts.
- **Status quo, With Starman, world 1, 2026, Company A:** Cash is near the warning line and debt falls due in Year 1, so cut prices modestly, launch in all segments to stay relevant, rebuild R&D, and fund scale and data for margin and licence income. _Other ideas:_ Negotiate covenant waiver or refinance debt; secure memory chip supply contracts; consider selling archive licences aggressively.
- **Status quo, With Starman, world 1, 2026, Company C:** Memory costs are up 77%, so I cut everyday prices slightly to hold share against Company A's cheap offer, launch across all segments to refresh stale ranges, and invest in scale and marketing for future margins. _Other ideas:_ Negotiate long-term memory chip contracts and shift production toward lower-duty zones.

## Cost

253,514 tokens in, 31,974 out, 421,558 read from cache; $0.023 across 5 batches.
