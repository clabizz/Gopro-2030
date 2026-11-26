# Report: ai-20261126-135537-pilot3

Mode **ai**, model `claude-haiku-5-5`, 240 games (30 per cell), commit `7f11d44`, cost $0.147.
Label: pilot3 · overrides: — · forced GoPro levers: —

Worlds: **1** Ban stays · Memory normal from 2027 · AI rising; **2** Ban stays · Memory normal from 2027 · AI collapsing; **3** Ban stays · Memory stays high · AI rising; **4** Ban stays · Memory stays high · AI collapsing; **5** Ban lifted 2027 · Memory normal from 2027 · AI rising; **6** Ban lifted 2027 · Memory normal from 2027 · AI collapsing; **7** Ban lifted 2027 · Memory stays high · AI rising; **8** Ban lifted 2027 · Memory stays high · AI collapsing

Differences under about 20 points are within noise at 30 games per cell (spec §11).

_Runs out of funds_ means GoPro needs more money than it has or than its parent has committed: not a forecast of bankruptcy (spec §5).

## Survival to 2030: GoPro with Starman

| strategy | world 1 | world 8 |
|---|---|---|
| Status quo | 10% ±11 · share 58.9% · cash $719M | 7% ±9 · share 53.4% · cash $260M |
| Price war | 3% ±6 · share 81.2% · cash $0M | 3% ±6 · share 79.1% · cash $0M |
| Move upmarket | 0% ±0 (n=30) | 0% ±0 (n=30) |
| Data first | 0% ±0 (n=30) | 0% ±0 (n=30) |

## When and why GoPro runs out of funds

| strategy | version | ran out of funds | median year | unpaid debt | cash and credit used up | cash below threshold |
|---|---|---|---|---|---|---|
| Status quo | With Starman | 92% | 2027 | 0 | 55 | 0 |
| Price war | With Starman | 97% | 2027 | 0 | 58 | 0 |
| Move upmarket | With Starman | 100% | 2027 | 0 | 60 | 0 |
| Data first | With Starman | 100% | 2027 | 0 | 60 | 0 |

## The government tender (with Starman)

| government tender | games | survival |
|---|---|---|
| won | 123 | 3% ±3 |
| lost | 117 | 3% ±3 |

## How the rivals played, by GoPro's strategy

| GoPro strategy | rival | avg price change | launches per year | R&D | marketing |
|---|---|---|---|---|---|
| Status quo | Company B | +1.0% | 2.44 | 23% | 12% |
| Status quo | Company C | -0.7% | 2.78 | 24% | 12% |
| Price war | Company B | +0.5% | 2.35 | 24% | 12% |
| Price war | Company C | -0.8% | 2.74 | 24% | 11% |
| Move upmarket | Company B | +1.7% | 2.36 | 23% | 11% |
| Move upmarket | Company C | +0.2% | 2.77 | 24% | 11% |
| Data first | Company B | +1.6% | 2.41 | 23% | 12% |
| Data first | Company C | +0.3% | 2.79 | 24% | 11% |

## Answer quality

| firm | decisions | clamped | fallback |
|---|---|---|---|
| Company A | 526 | 0.0% | 0.0% |
| Company B | 526 | 0.0% | 0.0% |
| Company C | 526 | 0.0% | 0.0% |

## What the agents said (a sample: illustrations, not causes; spec §15)

- **Status quo, With Starman, world 1, 2027, Company A:** Cash is near zero and the company is slipping; cut everyday price slightly to hold share, launch across all segments for newness, and keep R&D high to close the quality gap with Company B. _Other ideas:_ Seek a bank loan or equity injection; pursue the government tender with stronger technology; reduce reliance on shops.
- **Status quo, With Starman, world 8, 2027, Company A:** Cash is near zero, so spend cautiously while keeping quality and launches to hold share against Company B's quality lead; modest pro price rise for margin. _Other ideas:_ Pursue government tender seriously; seek cheaper memory supply and grow subscriber archive licensing.
- **Status quo, With Starman, world 1, 2027, Company C:** Match Company B's everyday pricing pressure, refresh all segments since novelty fades, and keep R&D, scale and data investment to protect quality and margins. _Other ideas:_ Pursue Zone 1 import duty relief and expand subscriber bundles for renewal.
- **Price war, With Starman, world 1, 2027, Company C:** Rival B is strong on quality and price; launch across segments to refresh novelty, cut everyday price slightly, and invest in R&D, brand, scale and data to defend share and margin. _Other ideas:_ Pursue a cheaper everyday model to counter Company A and seek partnerships with phone makers.
- **Price war, With Starman, world 1, 2026, Company A:** Cash is thin and covenants are at risk, so I cut prices to regain share in price-sensitive segments while launching the pro model to fill our empty segment. Modest R&D and marketing keep quality and brand from eroding. _Other ideas:_ Renegotiate debt covenants early; source memory chips on fixed contracts; push subscriber renewal campaigns.
- **Price war, With Starman, world 1, 2027, Company A:** Cash is negative and we must survive; cut prices to win share, launch new models to refresh range novelty, and invest in quality and scale to lower costs. _Other ideas:_ Seek a debt facility or equity, and prioritise the government tender with better technology.
- **Move upmarket, With Starman, world 1, 2027, Company C:** Keep prices steady to hold share, launch in all segments to refresh novelty, invest in R&D and brand to keep quality and reach pace with Company B. _Other ideas:_ Push quality harder to close the gap with Company B; explore subscription bundles.
- **Move upmarket, With Starman, world 1, 2027, Company A:** Cash is near zero with a small credit line, so spend must stay within revenue. Prioritise pro quality via R&D and two launches to rebuild range novelty, while modest marketing and scale support margins. _Other ideas:_ Seek a bridging loan or cut costly everyday SKUs; pursue the government tender with pro-grade models.
- **Move upmarket, With Starman, world 1, 2027, Company A:** Cash is near zero with a small credit line; we must protect runway while focusing R&D on pro quality to catch Company B and defend the premium segment. _Other ideas:_ Seek a cash injection or partner, pursue the government tender, and cut losing everyday spend.
- **Data first, With Starman, world 1, 2026, Company B:** Memory costs are high, so I keep prices firm and invest in R&D and scale. Zone 1 launch restriction means I favour Zone 2 marketing and gradual brand defence. _Other ideas:_ Lobby to lift the Zone 1 launch restriction; diversify memory sourcing; expand subscriptions.
- **Data first, With Starman, world 8, 2027, Company C:** Our margins are thin and rivals B and A outclass our quality; cut everyday price slightly, launch in mid-segments, lift R&D and brand in Zone 1 while investing in scale and data for margin. _Other ideas:_ Pursue partnerships with shops, buy cheaper memory chips via long contracts, and consider exiting the pro segment.
- **Data first, With Starman, world 8, 2027, Company B:** Last year lost heavily on cost and R&D; trim everyday price slightly to defend share, keep launches across segments for novelty, moderate spend, and invest in scale and data to cut costs and boost licensing income. _Other ideas:_ Negotiate memory chip contracts, lower import duty exposure, and consider selling more direct to save shop margin.

## Cost

1,621,406 tokens in, 207,311 out, 2,712,232 read from cache; $0.147 across 1 batches.
