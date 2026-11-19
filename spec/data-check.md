# Data check: what exists, and what it changes

19 Nov 2026. Step 1 of the build plan: only the data that could change the design. Figures are from web searches of filings and press; each needs one more read of the original document before it goes into `config.py`.

## Verdict

| Question | Found? | Changes the plan? |
|---|---|---|
| a. 2023 and 2024 shares, same source as 2022/2025 | **No** | **Yes**: calibration needs another anchor |
| b. GoPro: cash, debt, subscribers | **Yes** | **Yes**: GoPro is in far worse shape than the spec assumes |
| c. Insta360: revenue, R&D, marketing | **Yes** | No |
| d. Starman: new cash into GoPro? | **No new cash** | **Yes**: the "recapitalised" version must change |

## a. Market shares 2023–2024

- Jiqian Consulting (via 36Kr) gives only **2022** (GoPro 84%) and **Q1–Q3 2025** (DJI 66%, GoPro 18%, Insta360 13%).
- The only Jiqian figure for 2023–2024 found is a **revenue** share (DJI from ~8% in 2023 to 44% in 2024), not a unit share.
- Other sources contradict each other: one ranks GoPro first, Insta360 second and DJI third in 2023 (Insta360 prospectus); another gives Insta360 28→36%, GoPro 38→30%, DJI 19→13% (no named research firm); Frost & Sullivan's 2025 panoramic numbers differ from Jiqian's.

**Proposal (plan B):** calibrate on what each company reports itself, which is consistent year to year:
- GoPro revenue: 2024 $801.5M → 2025 $651.5M (10-K); 2023 from the same 10-K (to read).
- Insta360 revenue: 2025 ¥9.74B (+75%); 2023 and 2024 from its prospectus and 2024 report.
- Jiqian shares as the two endpoints only: 2022 and 2025.

**A new out-of-sample test comes for free:** GoPro's first nine months of 2026 are already reported (revenue −33%, hardware −41%). The engine, given 2026's real moves, should reproduce that drop.

## b. GoPro's real position

| Item | Figure | Source |
|---|---|---|
| Revenue | 2025 $651.5M (2024 $801.5M) | 10-K FY2025 |
| R&D | 2025 $126.8M (2024 $185.9M, 2023 $165.7M) | 10-K |
| Marketing | −37% in 2025 | 10-K |
| Direct (GoPro.com) share of revenue | 26% (2024 25%, 2023 30%) | 10-K |
| International share of revenue | 52% | 10-K |
| Memory component prices | "+80%" | 10-K risk factors |
| Subscribers | 2.36M end 2025 (−7%) | 10-K summary |
| Subscriber retention | 68% (Q4 2025) | 10-K summary; spec had 67% ✓ |
| Subscription revenue | $83.3M in 9 months of 2026 (≈ $47 per subscriber per year; spec had $45 ✓) | 10-Q Q3 2026 |
| Cash | **$49.7M** end 2025 → **$33.5M** at 30 Sep 2026 | 10-Q Q3 2026 |
| Debt | **$92.2M**, all short-term (credit agreements, $20M notes, $20M convertible debentures) | 10-Q Q3 2026 |
| 9-month 2026 | revenue $300.2M (−33%), net loss $213.3M | 10-Q Q3 2026 |
| Going concern | "substantial doubt … has not been alleviated"; covenant breaches expected | 10-Q Q3 2026 |
| 2025 net loss | restated to $92.6M (10-K/A, internal-control issue) | 10-K/A |

**What this changes:**
- GoPro starts the game nearly out of cash. In the "alone" version most strategies will likely fail within one or two years, so **the failure threshold and the debt rule (open decisions 5 and 7) decide most of the results.** They need settling before the engine is built.
- The starting values for the channel lever (26% direct) and the subscription numbers are now real, not assumed.
- The memory scenario is confirmed by the company itself (+80%).

## c. Insta360 (listed on the STAR market as Arashi Vision)

2025 annual report (April 2026): revenue ¥9.74B (+75%), net profit ¥929M (−7%), R&D ¥1.53B (15.7% of revenue, +97%), sales expenses ¥1.68B (+103%). An earlier February release gave slightly different numbers (¥9.86B, ¥964M); use the annual report. Revenue includes products outside action cameras.

## d. Starman deal

- GoPro shareholders get $285M in cash ($1.14 a share) plus about 10% of the combined company.
- About $92M of GoPro debt is repaid at closing, funded by the buyer (Midtown Equities commits up to $395M).
- **That money "is not available to fund the Company's operations."** GoPro's own cash at closing goes first to vested options and stock units.
- Closing targeted by 31 Dec 2026; either side can walk away after that date, with a $10M fee in some cases.

**What this changes:** the spec's recapitalised version ("debt zero, **more cash**") is half wrong. Per the filings it is: **debt zero, little or no cash, government segment access, owned by a parent whose willingness to fund losses is unknown.** Two consequences:
1. The version should be called "With Starman" rather than "recapitalised", and its starting cash should be close to zero.
2. Whether Starman covers losses becomes the key assumption: a parent credit line of $0 / $X / $Y as a sensitivity, not a fixed number.

Timing fits the design: the deal closes at the end of 2026, so "alone" and "with Starman" are identical in 2026 and split from 2027, like the worlds.

## Decisions this creates

1. **Calibration plan B** (company-reported revenue 2023–2025 + Jiqian endpoints), with the 2026 nine months as the extra test. Agree?
2. **The Starman version:** debt zero, starting cash ≈ 0, and a parent credit line as a sensitivity ($0 / $50M / $150M proposed). Agree, and which base value?
3. **Open decisions 5 and 7 (failure rule, debt at maturity)** become urgent, because GoPro alone starts below where most reasonable thresholds would sit.

## Sources

- 36Kr on Jiqian Consulting: https://eu.36kr.com/en/p/3636212201899268 · https://eu.36kr.com/en/p/3852600341822082
- Futu on domestic brands' share: https://news.futunn.com/en/post/64143300/
- GoPro 10-K FY2025: https://www.sec.gov/Archives/edgar/data/1500435/000150043526000006/gpro-20251231.htm
- GoPro 10-K/A summary: https://www.stocktitan.net/sec-filings/GPRO/10-k-a-go-pro-inc-amends-annual-report-f520c57f5501.html
- GoPro 10-Q Q3 2026: https://www.sec.gov/Archives/edgar/data/0001500435/000150043526000076/gpro-20260930.htm
- GoPro 8-K on the merger: https://www.sec.gov/Archives/edgar/data/0001500435/000162828026059839/gpro2026-09x01exhibit991.htm
- Newsshooter on the merger: https://www.newsshooter.com/2026/09/01/gopro-to-merge-with-starman-optical-in-285-million-deal-pivots-toward-ai-and-defense-markets/
- Insta360 2025 results: https://eu.36kr.com/en/p/3787521613421828 · https://news.futunn.com/en/post/68928905/
