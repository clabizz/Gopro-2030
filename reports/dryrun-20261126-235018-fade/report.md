# Report: dryrun-20261126-235018-fade

Mode **dry-run**, model `None`, 1920 games (30 per cell), commit `96f3a75`, cost $0.000.
Label: fade · overrides: — · forced GoPro levers: —

Worlds: **1** Ban stays · Memory normal from 2027 · AI rising; **2** Ban stays · Memory normal from 2027 · AI collapsing; **3** Ban stays · Memory stays high · AI rising; **4** Ban stays · Memory stays high · AI collapsing; **5** Ban lifted 2027 · Memory normal from 2027 · AI rising; **6** Ban lifted 2027 · Memory normal from 2027 · AI collapsing; **7** Ban lifted 2027 · Memory stays high · AI rising; **8** Ban lifted 2027 · Memory stays high · AI collapsing

Differences under about 20 points are within noise at 30 games per cell (spec §11).

_Runs out of funds_ means GoPro needs more money than it has or than its parent has committed: not a forecast of bankruptcy (spec §5).

## Survival to 2030: GoPro alone

| strategy | world 1 | world 2 | world 3 | world 4 | world 5 | world 6 | world 7 | world 8 |
|---|---|---|---|---|---|---|---|---|
| Status quo | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) |
| Price war | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) |
| Move upmarket | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) |
| Data first | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) |

## Survival to 2030: GoPro with Starman

| strategy | world 1 | world 2 | world 3 | world 4 | world 5 | world 6 | world 7 | world 8 |
|---|---|---|---|---|---|---|---|---|
| Status quo | 3% ±6 · share 0.0% · cash $0M | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) |
| Price war | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) | 3% ±6 · share 0.0% · cash $8M | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) |
| Move upmarket | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) |
| Data first | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) |

## When and why GoPro runs out of funds

| strategy | version | ran out of funds | median year | unpaid debt | cash and credit used up | cash below threshold |
|---|---|---|---|---|---|---|
| Status quo | Alone | 100% | 2027 | 240 | 0 | 0 |
| Status quo | With Starman | 100% | 2027 | 0 | 237 | 2 |
| Price war | Alone | 100% | 2027 | 240 | 0 | 0 |
| Price war | With Starman | 100% | 2027 | 0 | 239 | 0 |
| Move upmarket | Alone | 100% | 2027 | 240 | 0 | 0 |
| Move upmarket | With Starman | 100% | 2027 | 0 | 239 | 1 |
| Data first | Alone | 100% | 2028 | 240 | 0 | 0 |
| Data first | With Starman | 100% | 2027 | 0 | 240 | 0 |

## The government tender (with Starman)

| government tender | games | survival |
|---|---|---|
| won | 400 | 0% ±1 |
| lost | 560 | 0% ±0 |

## How the rivals played, by GoPro's strategy

| GoPro strategy | rival | avg price change | launches per year | R&D | marketing |
|---|---|---|---|---|---|
| Status quo | Company B | -5.0% | 2.00 | 20% | 10% |
| Status quo | Company C | +0.0% | 2.00 | 16% | 10% |
| Price war | Company B | -5.0% | 2.00 | 20% | 10% |
| Price war | Company C | +0.0% | 2.00 | 16% | 10% |
| Move upmarket | Company B | -5.0% | 2.00 | 20% | 10% |
| Move upmarket | Company C | +0.0% | 2.00 | 16% | 10% |
| Data first | Company B | -5.0% | 2.00 | 20% | 10% |
| Data first | Company C | +0.0% | 2.00 | 16% | 10% |

## Answer quality

| firm | decisions | clamped | fallback |
|---|---|---|---|
| Company A | 4057 | 0.0% | 0.0% |
| Company B | 4057 | 0.0% | 0.0% |
| Company C | 4057 | 0.0% | 0.0% |
