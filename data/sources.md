# Data collected for the engine (step 3)

19 Nov 2026. Every value that goes into `config.py` with the tag DATA, and where it came from. "Derived" means computed from the cited numbers; "approx." means the source was ambiguous and the value is our best reading.

## GoPro (company A) — 10-K FY2025, 10-Q Q3 2026

| Item | 2023 | 2024 | 2025 | Source |
|---|---|---|---|---|
| Revenue ($M) | 1,005.5 | 801.5 | 651.5 | 10-K |
| Camera units shipped (M) | 2.984 | 2.431 | 1.826 | 10-K |
| Average selling price ($) | | | 357 (+8.2%) | 10-K |
| Hardware / subscription & service revenue ($M) | | | 545.3 / 106.3 | 10-K |
| Gross margin | 32.2% | 33.8% | 33.6% | 10-K |
| R&D ($M) | 165.7 | 185.9 | 126.8 | 10-K |
| Sales & marketing ($M) | | 160.6 | 100.8 | 10-K |
| General & administrative ($M) | | 59.8 | 56.4 | 10-K |
| Net loss ($M) | | 432.3 | 93.5 (restated 92.6 in 10-K/A) | 10-K, 10-K/A |
| Cash, 31 Dec ($M) | | 102.8 | 49.7 | 10-K |
| GoPro.com share of revenue | 30% | 25% | 26% | 10-K |
| US share of GoPro revenue | | 36.3% | 47.6% | 10-K |
| Subscribers (M), retention | | | 2.36, 68% | 10-K |
| 9 months 2026 vs 2025 | revenue $300.2M (−33.3%), hardware $216.9M (−41.4%) | | | 10-Q Q3 2026 — **out-of-sample test, never used to calibrate** |
| 9 months 2026 vs 2025, costs | hardware cost of revenue 222.8 vs 271.8 (camera margin −2.7% vs 26.6%); subscriptions 83.3 revenue, 29.2 cost; R&D 82.5, S&M 73.5, G&A 36.4; operating loss −144.2, net loss −213.3; operating cash −52.5 (working capital +85); cash 33.5 at 30 Sep | | | 10-Q Q3 2026, statements read by a fetch agent 27 Nov 2026. The camera margin **is used** to fit the memory premium |

**Debt at 31 Dec 2025** (10-K debt notes):
- 2025 Term Loan: $49.8M outstanding, SOFR + 7.5% (≈ 11.5%), matures 22 Jan 2028, $9.55M due within 12 months.
- 2021 revolving credit facility: matures June 2027 (a 2026 fee letter required repayment by 5 Jan 2027), SOFR + 3.5% (≈ 7.5%). Balance at year-end not stated in what we read; **approx. $14.7M**, the balance reported at 30 Sep 2026.
- The $20M notes and $20M convertible debentures were issued during 2026, after the simulation's start, so they are not in the starting debt.

**Production:** US-bound cameras are made in Thailand, outside China (CFO statement; press says the tariff there is 0%).

## Insta360 (company C) — Arashi Vision, STAR market

| Item | 2023 | 2024 | 2025 | Source |
|---|---|---|---|---|
| Revenue (¥B) | 3.64 | 5.57 (+53%) | 9.74 (+75%) | stockanalysis, annual report |
| R&D (¥B) | | 0.777 (≈14%) | 1.53 (15.7%) | Baidu Baike, 36Kr |
| Sales expenses (¥B) | | | 1.68 | 36Kr |
| Net profit (¥B) | | | 0.929 | annual report |
| Consumer smart-imaging share of revenue | | | ≈ 88% (TTM) | stockanalysis |
| Overseas share of revenue | | | ≈ 69–70% | stockanalysis, Baidu Baike |

**Perimeter problem:** ¥9.74B ≈ $1.35B, far more than 13% of the action-camera market would earn. Insta360's revenue covers 360 cameras and products outside Jiqian's perimeter. So **Insta360's revenue calibrates growth (×1.53, ×1.75), not level**; its starting revenue in the model is derived from its share.

## The market

| Item | Value | Source |
|---|---|---|
| Shares 2022 | GoPro 84% | Jiqian via 36Kr |
| Shares Q1–Q3 2025 | DJI 66%, GoPro 18%, Insta360 13% | Jiqian via 36Kr |
| Market size 2025, Jiqian perimeter | **≈ 10.1M units**, derived: GoPro 1.826M ÷ 18% | derived |
| Action cameras 2025 (IDC) | > 8M, +61% | IDC via ChannelLife / itbrief |
| Handheld smart cameras 2025 (IDC, incl. gimbals and 360) | 16.65M, +83%; DJI 10.4M, Insta360 > 3.4M | IDC via itbrief |

The 61% growth (2024 → 2025) is IDC's; Jiqian gives no totals. The model's 10% yearly growth for 2026–2030 stays an assumption.

## Starting prices (US list prices, approx.)

| Segment | GoPro | DJI | Insta360 |
|---|---|---|---|
| Everyday (EV) | 219 (HERO) | 299 (Osmo Nano) | 449 (GO Ultra) |
| Action enthusiasts (AE) | 399 (HERO13 Black) | 369 (Osmo Action 6, launch) | 400 (Ace Pro 2) |
| Pro creators (PC) | 599 (Mission 1) | 549 (Osmo 360, unconfirmed) | 550 (X5) |

From retail listings and reviews (Tom's Guide, The Gadgeteer, retailers, Nov 2026), not official press releases. MAX2 is $499.99.

## Not found (stay placeholders)

- DJI's action-camera revenue and costs (private): derived from its share × market × price.
- Insta360 subscribers.
- US tariff rates on action cameras from China in 2026 (IEEPA status unclear): provisional 25%.
- Size of the government segment Starman opens.
- Cost of one product launch.
- The 50% revenue share on video licensing.

## Calibration targets (plan B)

GoPro units 2023–2025 and revenue 2023–2025; GoPro gross margin 2023–2025; Insta360 revenue growth 2024 and 2025; Jiqian shares 2022 and 2025. Test, never fitted: GoPro's first nine months of 2026.

## Sources

- GoPro 10-K FY2025: https://www.sec.gov/Archives/edgar/data/1500435/000150043526000006/gpro-20251231.htm
- GoPro 10-Q Q3 2026: https://www.sec.gov/Archives/edgar/data/0001500435/000150043526000076/gpro-20260930.htm
- Insta360 revenue: https://stockanalysis.com/quote/sha/688775/revenue/
- Insta360 2025 results: https://eu.36kr.com/en/p/3787521613421828
- Arashi Vision (Baidu Baike): https://baike.baidu.com/en/item/Arashi%20Vision%20Inc./1001864
- Jiqian via 36Kr: https://eu.36kr.com/en/p/3636212201899268
- IDC handheld smart cameras 2025: https://itbrief.com.au/story/global-handheld-smart-camera-shipments-jump-83-in-2025
- GoPro production outside China: https://www.digitalcameraworld.com/cameras/action-cameras/gopro-best-at-avoiding-tariffs-or-has-it-made-a-catastrophically-bad-bet-here-too
- Prices: https://www.tomsguide.com/us/best-action-cameras,review-3046.html · https://the-gadgeteer.com/2026/11/08/black-friday-camera-deals-november-2026/
- GoPro LIT HERO, announced 23 Sep 2025, on sale 21 Oct 2025, $269.99: https://www.techradar.com/cameras/action-cameras/gopro-lit-hero-review , https://petapixel.com/2025/09/23/gopro-lit-hero-action-camera-aims-to-capitalize-on-trendy-retro-vibes
