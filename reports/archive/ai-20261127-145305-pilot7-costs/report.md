# Report: ai-20261127-145305-pilot7-costs

Mode **ai**, model `claude-haiku-5-5`, 30 games (30 per cell), commit `65c29bb`, cost $0.035.
Label: pilot7-costs · overrides: — · forced GoPro levers: —

Worlds: **1** Ban stays · Memory normal from 2027 · AI rising; **2** Ban stays · Memory normal from 2027 · AI collapsing; **3** Ban stays · Memory stays high · AI rising; **4** Ban stays · Memory stays high · AI collapsing; **5** Ban lifted 2027 · Memory normal from 2027 · AI rising; **6** Ban lifted 2027 · Memory normal from 2027 · AI collapsing; **7** Ban lifted 2027 · Memory stays high · AI rising; **8** Ban lifted 2027 · Memory stays high · AI collapsing

Differences under about 20 points are within noise at 30 games per cell (spec §11).

_Runs out of funds_ means GoPro needs more money than it has or than its parent has committed: not a forecast of bankruptcy (spec §5).

## Survival to 2030: GoPro with Starman

| strategy | world 1 |
|---|---|
| Status quo | 50% ±18 · share 1.4% · cash $0M |

## When and why GoPro runs out of funds

| strategy | version | ran out of funds | median year | unpaid debt | cash and credit used up | cash below threshold |
|---|---|---|---|---|---|---|
| Status quo | With Starman | 50% | 2030 | 0 | 15 | 0 |

## The government tender (with Starman)

| government tender | games | survival |
|---|---|---|
| won | 12 | 33% ±27 |
| lost | 18 | 61% ±23 |

## How the rivals played, by GoPro's strategy

| GoPro strategy | rival | avg price change | launches per year | R&D | marketing |
|---|---|---|---|---|---|
| Status quo | Company B | +0.7% | 1.88 | 23% | 11% |
| Status quo | Company C | +0.7% | 2.49 | 27% | 14% |

## Answer quality

| firm | decisions | clamped | fallback |
|---|---|---|---|
| Company A | 148 | 0.0% | 0.0% |
| Company B | 148 | 0.0% | 0.0% |
| Company C | 148 | 2.0% | 0.0% |

## What the agents said (a sample: illustrations, not causes; spec §15)

- **Status quo, With Starman, world 1, 2029, Company A:** Share is only 4%; cut everyday price slightly, launch in mass and action segments for novelty, keep quality investment, and build brand in Zone 1 while sustaining cash via footage licensing. _Other ideas:_ Consider exiting pro segment, or seeking a partner to gain shop distribution and scale.
- **Status quo, With Starman, world 1, 2029, Company A:** Share is only 8%; cut everyday price slightly, launch new models in two segments to refresh range novelty, and keep brand and scale building for cost gains. _Other ideas:_ Pursue a partnership with a shop chain or smartphone maker to expand everyday distribution.
- **Status quo, With Starman, world 1, 2029, Company C:** Cut everyday price to counter Company B and fight for share, launch across segments to refresh novelty, raise quality via R&D, build Zone 1 brand, and invest in scale and data for margin. _Other ideas:_ Pursue Zone 1 brand harder, expand subscriptions, and watch Company B's Zone 1 launch restriction.

## Cost

393,056 tokens in, 47,503 out, 687,586 read from cache; $0.035 across 4 batches.

## Reading (27 Nov 2026, against pilot 6 on the same branch before the cost fix)

| | pilot 6 (`5516079`) | pilot 7 (`65c29bb`, costs from the 10-Q) |
|---|---|---|
| reach 2030 | 9 / 30 | **15 / 30** |
| survivors' 2030 share | 10.6–65.8%, median 25.5% | **median 1.5%**: 13 of 15 under 7%, two at 23–25% |
| survivors' 2030 camera revenue | $363M–$3.4B | **$2M–$113M** for 13 of 15 |
| GoPro median share 2026 / 27 / 28 / 29 / 30 | 10.2 / 6.6 / 11.4 / 17.0 / 25.5 | 9.9 / 4.3 / 4.8 / 3.1 / 1.4 |
| GoPro median quality 2026 → 2030 | 80.5 → 76.5 | 77.2 → **58.2** (DJI 69.7) |
| footage sold, 2027 | $220M | $258M (data lever 10%, was 6%) |
| fallback answers | 0 / 408 | 0 / 444 |

More games survive, but most survivors are a shell: GoPro sells almost no cameras and lives on the footage archive,
subscriptions and a cost base that shrinks with revenue. Two of 30 games are real recoveries.

Why quality falls: the agents keep R&D at 20% of a shrinking revenue (about $72M in 2027) and launch two models a
year; each launch now takes $15M out of hardware R&D, so little is left for quality and it decays 10% a year. In
pilot 6 the same launches were paid on top and R&D bought quality in full. The $15M per launch is a placeholder.

What this means for the study: survival to 2030 no longer measures saving GoPro. It needs either a survival rule that
requires a real camera business (open item: active in a segment, or a minimum share) or ranking on 2030 share and cash.
