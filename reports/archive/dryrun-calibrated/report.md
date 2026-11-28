# Report: dryrun-calibrated

Mode **dry-run**, model `None`, 1920 games (30 per cell), commit `09cc041`, cost $0.000.
Label: — · overrides: — · forced GoPro levers: —

Worlds: **1** Ban stays · Memory normal from 2027 · AI rising; **2** Ban stays · Memory normal from 2027 · AI collapsing; **3** Ban stays · Memory stays high · AI rising; **4** Ban stays · Memory stays high · AI collapsing; **5** Ban lifted 2027 · Memory normal from 2027 · AI rising; **6** Ban lifted 2027 · Memory normal from 2027 · AI collapsing; **7** Ban lifted 2027 · Memory stays high · AI rising; **8** Ban lifted 2027 · Memory stays high · AI collapsing

Differences under about 20 points are within noise at 30 games per cell (spec §11).

## Survival to 2030: GoPro alone

| strategy | world 1 | world 2 | world 3 | world 4 | world 5 | world 6 | world 7 | world 8 |
|---|---|---|---|---|---|---|---|---|
| Status quo | 13% ±12 · share 8.4% · cash $28M | 3% ±6 · share 29.7% · cash $45M | 3% ±6 · share 31.0% · cash $66M | 3% ±6 · share 10.4% · cash $-22M | 7% ±9 · share 11.9% · cash $85M | 3% ±6 · share 22.4% · cash $14M | 3% ±6 · share 23.6% · cash $39M | 3% ±6 · share 5.6% · cash $-43M |
| Price war | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) |
| Move upmarket | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) |
| Data first | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) |

## Survival to 2030: GoPro with Starman

| strategy | world 1 | world 2 | world 3 | world 4 | world 5 | world 6 | world 7 | world 8 |
|---|---|---|---|---|---|---|---|---|
| Status quo | 23% ±15 · share 3.2% · cash $0M | 3% ±6 · share 31.6% · cash $72M | 10% ±11 · share 3.0% · cash $0M | 3% ±6 · share 31.6% · cash $-35M | 10% ±11 · share 0.4% · cash $0M | 3% ±6 · share 24.2% · cash $40M | 7% ±9 · share 12.8% · cash $32M | 3% ±6 · share 24.2% · cash $-61M |
| Price war | 17% ±13 · share 6.7% · cash $9M | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) | 10% ±11 · share 0.0% · cash $0M | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) |
| Move upmarket | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) |
| Data first | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) | 0% ±0 (n=30) |

## When and why GoPro fails

| strategy | version | failed | median year | unpaid debt | cash below threshold |
|---|---|---|---|---|---|
| Status quo | Alone | 95% | 2028 | 222 | 6 |
| Status quo | With Starman | 92% | 2028 | 0 | 221 |
| Price war | Alone | 100% | 2027 | 238 | 2 |
| Price war | With Starman | 97% | 2028 | 0 | 232 |
| Move upmarket | Alone | 100% | 2027 | 240 | 0 |
| Move upmarket | With Starman | 100% | 2028 | 0 | 240 |
| Data first | Alone | 100% | 2028 | 240 | 0 |
| Data first | With Starman | 100% | 2028 | 0 | 240 |

## The government tender (with Starman)

| government tender | games | survival |
|---|---|---|
| won | 360 | 6% ±2 |
| lost | 600 | 1% ±1 |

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
| Company A | 5516 | 0.0% | 0.0% |
| Company B | 5516 | 0.0% | 0.0% |
| Company C | 5516 | 0.0% | 0.0% |
