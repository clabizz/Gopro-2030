# Report: ai-20261127-195142-bestplan-vs-ai-fixed

Mode **ai**, model `claude-haiku-5-5`, 30 games (30 per cell), commit `6665724`, cost $0.036.
Label: bestplan-vs-ai-fixed · overrides: — · forced GoPro levers: {'price_change': {'EV': -0.1, 'AE': -0.02, 'PC': 0.03}, 'launches': {'EV': 0, 'AE': 2, 'PC': 1}, 'rd': 0.3, 'rd_software': 0.05, 'marketing': 0.06, 'scale': 0.01, 'data': 0.05, 'direct_change': -0.03}

Worlds: **1** Ban stays · Memory normal from 2027 · AI rising; **2** Ban stays · Memory normal from 2027 · AI collapsing; **3** Ban stays · Memory stays high · AI rising; **4** Ban stays · Memory stays high · AI collapsing; **5** Ban lifted 2027 · Memory normal from 2027 · AI rising; **6** Ban lifted 2027 · Memory normal from 2027 · AI collapsing; **7** Ban lifted 2027 · Memory stays high · AI rising; **8** Ban lifted 2027 · Memory stays high · AI collapsing

Differences under about 20 points are within noise at 30 games per cell (spec §11).

_Runs out of funds_ means GoPro needs more money than it has or than its parent has committed: not a forecast of bankruptcy (spec §5).

## Survival to 2030: GoPro with Starman

| strategy | world 1 |
|---|---|
| Status quo | 100% ±0 · share 36.7% · cash $455M · parent $0M |

## When and why GoPro runs out of funds

| strategy | version | ran out of funds | median year | unpaid debt | cash and credit used up | cash below threshold |
|---|---|---|---|---|---|---|
| Status quo | With Starman | 0% | — | 0 | 0 | 0 |

## The government tender (with Starman)

| government tender | games | survival |
|---|---|---|
| won | 16 | 100% ±0 |
| lost | 14 | 100% ±0 |

## How the rivals played, by GoPro's strategy

| GoPro strategy | rival | avg price change | launches per year | R&D | marketing |
|---|---|---|---|---|---|
| Status quo | Company B | -0.6% | 2.15 | 25% | 12% |
| Status quo | Company C | -0.7% | 2.40 | 27% | 13% |

## Answer quality

| firm | decisions | clamped | fallback |
|---|---|---|---|
| Company A | 150 | 0.0% | 0.0% |
| Company B | 150 | 0.0% | 0.0% |
| Company C | 150 | 0.0% | 0.0% |

## What the agents said (a sample: illustrations, not causes; spec §15)

- **Status quo, With Starman, world 1, 2029, Company A:** Market share is the goal and quality lags rivals; boosting R&D, launching in all segments and modest price cut to win share while staying cash positive. _Other ideas:_ Invest in brand-building partnerships and retail presence to lift everyday shelf reach.
- **Status quo, With Starman, world 1, 2029, Company A:** Share is our judged metric; cut everyday price, launch in all segments to refresh stale range novelty, lift R&D and marketing while keeping cash positive and scale for margin. _Other ideas:_ Pursue government tenders, reduce parent dependence, consider acquiring Company C's brand reach.
- **Status quo, With Starman, world 1, 2029, Company C:** Quality trails rivals A and B badly, so heavy R&D and launches are needed; modest everyday price cut and brand spend in Zone 1 defend share while cash remains strong. _Other ideas:_ Invest more aggressively in pro-tier quality to close the gap with Company A.

## Cost

400,465 tokens in, 48,262 out, 715,223 read from cache; $0.036 across 4 batches.
