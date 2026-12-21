# GoPro 2030

**Results of the main study: AI agents playing the action-camera market, 2026–2030**

Run: ai-20261127-210401-main · 1,920 games · model Claude Haiku 5.5 · API cost \$1.14  
Plus the fairness check ([reports/bestshot](reports/bestshot/report.md)) · Report written 28 November 2026  
Method: Tranchero et al. (2026), *Strategic Management Journal*

> The same report as a Word file: [GoPro2030_Results.docx](GoPro2030_Results.docx). Back to the project: [README.md](README.md).

## 1. Summary

The study asked which strategy can save GoPro, or make it a leader again, in the action-camera market to 2030. Across 1,920 games the answer is clear and the same in every world tested: a GoPro that stays only in cameras cannot pay its own way by 2030.

- Alone, GoPro runs out of funds in 2026 in all 960 games. This happens before any agent decision: the debt due in 2026 and the real 2026 loss (median −\$219M) leave cash at about −\$129M. Strategy plays no part.
- With Starman (the parent covers every loss), 0 of 960 games end with a camera business that pays its way (profit ≥ 0 and share ≥ 10% in 2030). GoPro “survives” in 100% of games only because the parent pays.
- The strategies differ in how much parent money they need, and the order is the same in all 8 worlds: Data first \$128M (median, 2027–30) < Move upmarket \$247M < Status quo \$306M < Price war \$371M.
- There is a trade-off between share and losses. Price war is the only strategy that keeps a real share (median 4%, ≥ 10% in 71 of 240 games), but it loses the most; the games that hold ≥ 10% share lose a median \$152M in 2030. Data first breaks even (+\$1M median) but as a shell: camera hardware is \$0.5M of its \$50M revenue.
- The mechanism is the same everywhere: R&D scale. GoPro’s revenue falls from \$360M (2026) to \$44–174M (2030); R&D is a share of that shrinking revenue, so GoPro’s quality slides from 75 to about 52 while DJI’s rises to 68. Matching DJI needs about \$200M of hardware R&D a year, against GoPro revenue of about \$300M.
- The fairness check agrees. A search for GoPro’s best possible plan found none that pays its way in any world; only the best world, with two extra tilts in GoPro’s favour, just breaks even (+\$1M).
- What the market does without GoPro: DJI’s share falls from 66% to 52% and Insta360 rises from 13% to 43%. The rivals play the same way whatever GoPro’s strategy.

## 2. What was run

Three AI agents, anonymised as Company A (GoPro), B (DJI) and C (Insta360), each decide 13 levers every year (prices by segment, launches, R&D and its software share, marketing, scale, data licensing, channel mix). A deterministic engine turns their decisions into demand, revenue, costs and cash. 2026 is played with the companies’ real moves; the agents decide from 2027 to 2030.

| Element | Setting |
|---|---|
| GoPro strategies (given to agent A) | Status quo · Price war · Move upmarket · Data first |
| Versions | Alone (real 2025 balance sheet, no refinancing) · With Starman (debt cleared, parent covers every loss) |
| Worlds (scenarios) | 8 = China ban stays / lifted 2027 × memory prices normal / high × AI footage demand rising / collapsing |
| Games | 4 strategies × 2 versions × 8 worlds × 30 games = 1,920 |
| Model | Claude Haiku 5.5, one Message Batch per simulated year; 11,520 AI requests |
| Success bar (With Starman) | In 2030 the camera business pays its own way: profit ≥ 0 and unit share ≥ 10% |
| Failure rule (Alone) | Out of funds when a debt cannot be paid, cash and credit are used up, or cash stays below \$25M two years running |
| Cost | \$1.14 (12.7M input tokens, 1.5M output, 22.9M read from cache) |
| Answer quality | 11,520 AI decisions; 0% clamped, 0% fallback |

“Runs out of funds” means GoPro needs more money than it has or than its parent has committed. It is not a bankruptcy forecast (spec §5).

## 3. Result 1: GoPro alone

All 960 games end in 2026, all for the same reason: unpaid debt. The table is identical for every strategy and world (0% reach 2030).

| Measure (GoPro, 2026, Alone) | Median | Range across 960 games |
|---|---|---|
| Revenue | \$360M | \$296M to \$508M |
| Profit | −\$219M | −\$254M to −\$188M |
| Cash at year end | −\$129M | −\$165M to −\$98M |
| Reached 2030 | 0 of 960 | — |

Because 2026 is played with GoPro’s real moves and its real debt schedule, the Alone result is decided by history, not by any strategy. It says that GoPro’s balance sheet at the end of 2025, without refinancing, does not get through 2026. It cannot rank strategies.

## 4. Result 2: GoPro with Starman

With the parent covering every loss, nothing ends a game early, so the comparison is on outcomes in 2030 and on how much money the parent puts in.

| Strategy | Pays its way | Median 2030 share | Best game share | Median 2030 profit | Median parent money 2027–30 | Quality 2030 GoPro / DJI |
|---|---|---|---|---|---|---|
| Status quo | 0 / 240 | 0.4% | 16.9% | −\$47M | \$306M | 52 / 68 |
| Price war | 0 / 240 | 4.0% | 29.8% | −\$72M | \$371M | 52 / 68 |
| Move upmarket | 0 / 240 | 0.0% | 0.7% | −\$20M | \$247M | 53 / 68 |
| Data first | 0 / 240 | 0.0% | 7.3% | +\$1M | \$128M | 51 / 68 |

![Parent money 2027–2030 With Starman by strategy: median and 10th–90th percentile](reports/figures/parent_money_by_strategy.png)

### What we can observe

- No strategy meets the bar. In every one of the 960 games either the share is below 10% or the business loses money, usually both.
- The ranking on parent money is completely stable: Data first is the cheapest and Move upmarket second in all 8 worlds; Status quo and Price war swap third and fourth place depending on the world.
- Share and profit pull in opposite directions. Price war holds ≥ 10% share in 71 of 240 games (Status quo: 2; the others: 0), but those games lose a median \$152M in 2030. Its whiskers are also the widest: the parent may need up to about \$700M (90th percentile).
- Data first is cheap because it gives up on cameras. By 2030 its median revenue is \$50M: subscriptions \$16M, footage licences \$10M, hardware \$0.5M. It breaks even as an archive and subscription shell, not as a camera company.
- Move upmarket is the worst for share (best game 0.7%): the pro segment is too small to carry GoPro’s costs, and quality in pro is where DJI is strongest.
- Best single game in 2030 by profit: Data first +\$48M, Price war +\$38M, Move upmarket +\$19M, Status quo +\$12M; none of these combines profit with a 10% share.

## 5. Why: revenue falls and quality follows

The same chain runs in every strategy. Revenue falls after 2026; R&D is set as a share of that shrinking revenue; less R&D means lower quality; lower quality means fewer buyers and less revenue the next year.

![GoPro revenue by strategy With Starman 2026–2030](reports/figures/gopro_revenue_by_strategy.png)

![Camera quality index 2026–2030: GoPro DJI Insta360](reports/figures/quality_index.png)

| GoPro, With Starman (median) | 2026 | 2027 | 2028 | 2029 | 2030 |
|---|---|---|---|---|---|
| Revenue, Status quo | \$360M | \$278M | \$197M | \$119M | \$81M |
| Revenue, Price war | \$360M | \$326M | \$276M | \$214M | \$174M |
| Profit, Status quo | −\$219M | −\$108M | −\$80M | −\$67M | −\$47M |
| Profit, Data first | −\$219M | −\$77M | −\$19M | −\$17M | +\$1M |
| Quality, all strategies | 75 | 69–71 | 62–65 | 56–58 | 51–53 |
| GoPro units sold (all strategies) | 1.11M | 0.60M | 0.38M | 0.03M | 0.01M |

### What we can observe

- GoPro starts 2026 with the best quality (75 vs DJI 62) and loses it by 2028 in every strategy. Quality falls by about 6 points a year whatever the agent does with R&D (14% to 24% of revenue on average).
- The gap is about money, not choices. The engine gives every firm the same quality per R&D dollar. Holding DJI’s ~68 takes about \$200M of hardware R&D a year; GoPro’s revenue is about \$300M and the R&D lever is capped at 35% (about \$100M), which holds roughly 47.
- Losses shrink over time only because GoPro shrinks. Status quo goes from −\$219M to −\$47M as revenue falls, not because the business improves.

## 6. The market without GoPro

![Market share of units 2025–2030: GoPro DJI Insta360](reports/figures/market_share.png)

| 2030, With Starman (median) | GoPro (A) | DJI (B) | Insta360 (C) |
|---|---|---|---|
| Unit share | 0–4% | 49–53% | 39–45% |
| Revenue | \$44–174M | \$2.6–2.8B | \$2.6–2.8B |
| Profit | −\$72M to +\$1M | −\$238M to −\$279M | +\$37M to +\$79M |
| Quality index | 51–53 | 68 | 41 |

### What we can observe

- The market grows from about 10.2M cameras (2026) to 14.3M (2030), but GoPro’s units fall from 1.1M to almost zero.
- Insta360 is the real winner of the simulation: share from 13% to 43%, revenue from \$0.8B to \$2.7B, and the only rival in profit in 2030. It gains share with the lowest quality index, so other drivers (launches, prices, novelty) carry it; this was not investigated further.
- DJI loses share (66% → 52%) and loses money every year (median −\$265M in 2030; cash from \$1.7B to \$0.26B). Its AI agent spends about half its revenue on R&D, marketing, scale and data. See the caveats in section 10.
- The rivals do not react to GoPro’s strategy. Their average levers are the same to the second decimal whichever strategy GoPro plays (e.g. DJI R&D 26%, marketing 11%, about 2.1 launches a year).

## 7. Worlds and the government tender

| Factor (With Starman, all strategies) | Median parent money 2027–30 | Difference |
|---|---|---|
| AI footage demand rising / collapsing | \$224M / \$298M | collapsing costs +\$74M |
| Memory prices normal from 2027 / stay high | \$250M / \$281M | high memory costs +\$31M |
| China ban stays / lifted 2027 | \$266M / \$256M | about the same |
| Government tender won / lost (356 / 604 games) | \$268M / \$256M | no help |

### What we can observe

- The worlds change the bill, not the verdict. The cheapest world (5: ban lifted, memory normal, AI rising, \$200M) and the most expensive (2: ban stays, memory normal, AI collapsing, \$311M) both end with a median GoPro share under 1%.
- AI footage demand is the largest outside factor, because footage licensing is one of GoPro’s few sources of revenue that does not depend on camera sales.
- Winning the tender does not change the outcome. Games where GoPro won it need no less parent money than games where it lost.

## 8. How the GoPro agent played

Average levers chosen by Company A, 2027–2030, With Starman:

| Strategy | Price change EV / AE / PC | Launches per year EV / AE / PC | R&D | Marketing | Data licensing |
|---|---|---|---|---|---|
| Status quo | −6% / −3% / −1% | 0.5 / 1.0 / 0.7 | 23% | 10% | 9% |
| Price war | −13% / −9% / −6% | 0.7 / 0.9 / 0.1 | 19% | 9% | 8% |
| Move upmarket | 0% / +1% / +3% | 0.0 / 0.5 / 1.2 | 24% | 9% | 9% |
| Data first | −1% / −1% / 0% | 0.0 / 0.6 / 0.3 | 14% | 6% | 13% |

EV = everyday cameras, AE = action enthusiasts, PC = pro creators.

- The agent followed its brief. Price war cuts prices hardest, Move upmarket launches pro cameras and nothing for everyday buyers, Data first spends least on R&D and most on data licensing.
- Its own words match the numbers, e.g. under Data first in 2028: cameras are “a shrinking sideline; cut R&D and marketing to minimum, maximise footage licensing”. Under Move upmarket it repeatedly suggests exiting the everyday and action segments.
- All 11,520 answers were valid JSON within the allowed ranges: none was clamped and none fell back to a rule.

## 9. Fairness check: GoPro’s best possible plan

To rule out that the AI agent simply played badly, a search (no API calls) looked for GoPro’s best year-by-year levers in every world against rule-based rivals, With Starman: 300 random plans and 1,500 improvement steps per world, each plan scored on 8 games.

| World | Best plan: 2030 share | 2030 profit | Parent money 2027–30 | Pays its way |
|---|---|---|---|---|
| 1 (best) | 10.0% | −\$12M | \$159M | no |
| 2 | 10.0% | −\$85M | \$315M | no |
| 3 | 10.0% | −\$163M | \$623M | no |
| 4 | 10.0% | −\$241M | \$762M | no |
| 5 | 10.0% | −\$104M | \$424M | no |
| 6 | 10.1% | −\$128M | \$360M | no |
| 7 | 10.0% | −\$250M | \$923M | no |
| 8 | 10.0% | −\$259M | \$901M | no |
| 1 + tender always won | 10.0% | −\$3M | \$146M | no |
| 1 + tender won + overheads fully follow revenue | 10.0% | +\$1M | \$44M | yes |

### What we can observe

- Even the best plan fails in all 8 worlds under the study’s rules. The best plans give up on quality: cheap everyday cameras (about −19% a year), little R&D and marketing, and a 10% share sold at about a 20% gross margin, which does not cover costs.
- Only two extra favours together make it break even, and then only just (+\$1M at 10% share, quality 50 vs DJI 69).
- An earlier “GoPro can win” result was an engine artefact. Before every firm got the same R&D efficiency, each GoPro R&D dollar bought 1.24 quality points against DJI’s 0.67; the best plan then won in 27 of 30 games against AI rivals. That run is archived and is not a result.

## 10. Caveats and limits

- Alone is not a strategy result. It is decided in 2026 by real moves and the debt schedule, before any agent acts. The planned robustness check with refinancing allowed (1-year rollover at 15%) has not been run yet.
- The rivals’ accounts look harsher than reality. In the engine DJI loses money every year (about −\$260M already in 2026, with real moves) and Insta360 loses money until 2030. The real companies are profitable. This means the bar “profit ≥ 0” may be harder in the engine than in the real market, for everyone. It does not change the comparison between GoPro strategies, but it weakens the absolute statement.
- Insta360’s rise is not explained. It gains 30 points of share with the lowest quality index. Before presenting the market picture, the drivers should be checked.
- The parent only covers losses. A parent that invests up front (R&D at DJI’s scale, about \$250M a year) or a business outside cameras, subscriptions, footage and the tender is outside the engine. The engine can say that staying in cameras on GoPro’s own money fails; it cannot say what the alternative earns.
- One model, 30 games per cell. Differences under about 20 points in survival rates are noise; here every rate is 0% or 100%, so noise does not matter for the verdict. A second model has not been tested.
- Anonymity is imperfect. In the recognition test, GoPro was named in 33% of answers, all from Company C’s view and with low confidence; DJI and Insta360 were never named.
- Sensitivity runs (spec §11) are still to do: cash threshold, camera cost ±20%, US share, market growth 0% / 20%, segment split, tender always won/lost, Starman credit line \$0 / \$150M, forced copying of rivals’ strengths.
- Code version. The run report says commit 6665724 plus uncommitted changes; those changes (shared R&D efficiency, MOMENTUM 0, --force fix, API timeout) were committed afterwards as 8a1be90. 41 tests pass.

## 11. Conclusion

What the results support: a GoPro that stays only in action cameras cannot pay its own way by 2030, alone or with a parent that only covers losses, in any of the 8 worlds and under any of the 4 strategies. Alone it does not get through 2026; with Starman it survives only on the parent’s money (\$128–371M median by strategy), and even the best plan a search could find does not change that.

Among the four strategies, Data first costs the parent least but abandons cameras; Price war keeps the most share but costs the most; Status quo and Move upmarket are dominated. None makes GoPro a leader again.

What they do not show: what a different GoPro would earn — one where Starman invests in R&D at DJI’s scale, or moves the business outside cameras. That is where the story “GoPro must change with Starman” begins, and it needs its own evidence.

### Suggested next steps

- Run the sensitivity set in spec §11 (roughly \$0.05–0.15 each at the main study’s cost per game), starting with refinancing for Alone and the Starman credit line.
- Check the rivals’ cost structure and Insta360’s share drivers before presenting the market picture.
- If the professor agrees, add a “parent invests” version (R&D funded above the 35% cap) to test the alternative directly.

## Appendix A. With Starman, every world

Median 2030 unit share · median parent money 2027–30, 30 games per cell. All 960 games survive to 2030 because the parent covers every loss.

| World | Status quo | Price war | Move upmarket | Data first |
|---|---|---|---|---|
| 1 Ban stays · memory normal · AI rising | 0.7% · \$277M | 6.9% · \$271M | 0.0% · \$213M | 0.0% · \$109M |
| 2 Ban stays · memory normal · AI collapsing | 0.8% · \$353M | 5.6% · \$389M | 0.0% · \$289M | 0.0% · \$197M |
| 3 Ban stays · memory high · AI rising | 0.1% · \$252M | 5.7% · \$464M | 0.0% · \$222M | 0.0% · \$113M |
| 4 Ban stays · memory high · AI collapsing | 0.1% · \$322M | 5.0% · \$559M | 0.0% · \$304M | 0.0% · \$176M |
| 5 Ban lifted · memory normal · AI rising | 0.7% · \$243M | 2.8% · \$220M | 0.0% · \$196M | 0.0% · \$71M |
| 6 Ban lifted · memory normal · AI collapsing | 0.7% · \$318M | 3.2% · \$302M | 0.0% · \$266M | 0.0% · \$145M |
| 7 Ban lifted · memory high · AI rising | 0.2% · \$326M | 1.1% · \$516M | 0.0% · \$236M | 0.0% · \$87M |
| 8 Ban lifted · memory high · AI collapsing | 0.1% · \$391M | 0.8% · \$524M | 0.0% · \$291M | 0.0% · \$151M |

“Ban lifted” = from 2027; “memory normal” = from 2027.

## Appendix B. Where the files are

| What | Where in the project |
|---|---|
| Main study report and tables | [reports/ai-20261127-210401-main/](reports/ai-20261127-210401-main/) ([report.md](reports/ai-20261127-210401-main/report.md), games.csv, paths.csv) |
| Raw run: every decision and every year | [results/ai-20261127-210401-main/](results/ai-20261127-210401-main/) (decisions.csv, years.csv, batches/) |
| Fairness check | [reports/bestshot/report.md](reports/bestshot/report.md) |
| Earlier pilots (superseded) | [reports/archive/README.md](reports/archive/README.md) |
| Design and formulas | [spec/spec.md](spec/spec.md) (Italian), [spec/assumptions.md](spec/assumptions.md) |

Figures in sections 5–8 were recomputed from the raw run files for this report; the tables in sections 4 and 9 match [reports/ai-20261127-210401-main/report.md](reports/ai-20261127-210401-main/report.md) and [reports/bestshot/report.md](reports/bestshot/report.md).
