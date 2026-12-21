# GoPro 2030

Three AI agents, standing in for GoPro, DJI and Insta360 without their names, play the action-camera market from 2026 to 2030 inside a simulation that applies the market's rules. Four GoPro strategies × alone / with the Starman deal × 8 worlds × 30 games = 1,920 games. Method: Tranchero et al. (2026), *Strategic Management Journal*.

> **📄 Results: [RESULTS.md](RESULTS.md)**, the full report with tables and charts, readable here on GitHub.  
> Word version: [GoPro2030_Results.docx](GoPro2030_Results.docx).

## The finding (27 Nov 2026)

A GoPro that stays only in cameras can't pay its own way by 2030. Alone it runs out of funds in 2026 in all 960 games (the debt due and the real 2026 loss come before any decision). With Starman, where the parent covers every loss, none of the 960 games ends 2030 with profit ≥ 0 and a camera share of at least 10%; the parent puts in a median $128–371M by strategy. The reason is R&D scale: matching DJI's quality takes about $200M of hardware R&D a year, against GoPro's revenue of about $300M. A search for GoPro's best plan in every world, with extra help on top, confirms it (only the best world, with the tender always won and overheads that shrink with revenue, just breaks even).

**Read first:** [RESULTS.md](RESULTS.md) (the full results report), then [reports/ai-20261127-210401-main/report.md](reports/ai-20261127-210401-main/report.md) (main study, notes at the end) and [reports/bestshot/report.md](reports/bestshot/report.md) (fairness check). Earlier pilots, made on earlier engines, are in [reports/archive/](reports/archive/README.md) with one line each on what changed.

The full design is in [spec/spec.md](spec/spec.md) (Italian); the formulas are in [spec/assumptions.md](spec/assumptions.md).

## Where things are

| Folder / file | What it holds |
|---|---|
| `RESULTS.md` | **the results report** (also as `GoPro2030_Results.docx`); its charts are in `reports/figures/` |
| `spec/` | the spec, the formulas, the data check |
| `data/companies/` | **one file per company** (`gopro.toml`, `dji.toml`, `insta360.toml`): every starting number, tagged data / derived / estimate, and the confidential briefing notes. Edit these to change a company. |
| `data/real_moves.toml` | what the companies actually did in 2023–2026, used for calibration and the 2026 test |
| `data/sources.md` | where every real number came from |
| `data/agent_view_example.txt` | exactly what an agent is shown in one year (`python3 -m sim.agents`) |
| `config.py` | every other number: market, segments, scenarios, survival rules, calibrated weights, API settings |
| `data/calibrated.json` | written by `python3 -m sim.calibrate`: fitted weights and each firm's quality, software, brand and novelty at the end of the 2022–2025 replay. The game starts from it. |
| `sim/engine.py`, `sim/demand.py` | the market rules |
| `sim/agents.py` | what each agent sees (`view`), the prompt, the fixed rule-based agents |
| `sim/llm.py` | the only place the program talks to an AI model |
| `sim/run.py` | runs games: dry run, one-game test, batch runs, resume |
| `sim/calibrate.py` | fits the engine to 2023–2025 and runs the 2026 test |
| `sim/recognition.py` | checks whether the model can tell who the companies are |
| `sim/report.py` | turns a run into tables and a short report |
| `sim/bestshot.py` | the fairness check: searches GoPro's best plan in every world, no API calls (`python3 -m sim.bestshot`) |
| `sim/referee.py` | experiment: an AI referee instead of the market equations (not used in the main study) |
| `research_notes/` | notes behind `reports/Contratto GoPro Starman.md`, the reading of the merger agreement |
| `tests/` | `python3 -m unittest discover tests` |
| `visuals/` | dashboard, animated explainer and game view, built before the results on invented mock data (`visuals/mock_data/`), and still showing it |
| `reports/` | the current results (main study, fairness check, merger agreement); `reports/archive/` holds runs made on earlier engines. **In git.** |
| `results/` | raw runs: every decision, every batch answer, every year. **Not in git** (large, rebuildable), except the main study's; older runs in `results/archive/`. |

## Setup

```bash
pip install -r requirements.txt
```

Put the API key in a file named `.env` in this folder (it is git-ignored):

```
ANTHROPIC_API_KEY=...
BUDGET_USD=10
```

## Running, in order

| Step | Command | Cost |
|---|---|---|
| Whole engine with fixed rules | `python3 -m sim.run --dry-run` | free |
| Recognition test | `python3 -m sim.recognition` | ≈ $0.01 |
| Calibration and the 2026 test | `python3 -m sim.calibrate` | free |
| One game with the AI agents | `python3 -m sim.run test` | ≈ $0.002 |
| Pilot: one cell, 30 games | `python3 -m sim.run --games 30 --strategies "Status quo" --versions "With Starman" --worlds 1 --label pilot` | ≈ $0.10 |
| Main study, 1,920 games | `python3 -m sim.run --label main` | ≈ $1.15 |
| Fairness check | `python3 -m sim.bestshot` | free, ≈ 6 min |
| A run stopped half way | `python3 -m sim.run --resume results/<run folder>` | only what is left |
| Report for any run | `python3 -m sim.report results/<run folder>` | free |

Every AI run makes one Message Batch per simulated year, saves each batch's answers as they arrive, and stops before any batch that would pass `BUDGET_USD`.

## Sensitivity runs (spec §11)

All on "Status quo" and "Data first", in the best and worst worlds: add `--strategies "Status quo,Data first" --worlds 1,8 --label <name>` and one of:

| Question | Option |
|---|---|
| Cash threshold (runs out of funds) ×0.5 / ×1.5 | `--set CASH_THRESHOLD=12.5` / `--set CASH_THRESHOLD=37.5` |
| Camera cost −20% / +20% | `--set 'BASE_COST={"EV": 88, "AE": 160, "PC": 240}'` / `--set 'BASE_COST={"EV": 132, "AE": 240, "PC": 360}'` |
| Zone 1 share of demand 25% / 40% | `--set US_SHARE=0.25` / `--set US_SHARE=0.40` |
| Market growth 0% / 20% | `--set GROWTH=0.0` / `--set GROWTH=0.20` |
| Segments 50 / 35 / 15 | `--set 'SEGMENT_SHARE={"EV": 0.50, "AE": 0.35, "PC": 0.15}'` |
| Government tender always won / lost | `--versions "With Starman" --set GOV_P_MIN=1.0 --set GOV_P_MAX=1.0` / `... GOV_P_MIN=0.0 --set GOV_P_MAX=0.0` |
| Cap on the losses Starman covers: $0 / $150M (default: no cap) | `--versions "With Starman" --set STARMAN_CREDIT_LINE=0` / `=150` |
| GoPro may refinance at 15% | `--versions Alone --refinance` (all 4 strategies) |
| GoPro copies rivals' strengths | `--strategies "Status quo" --force scale=0.15` / `--force rd_software=1.0` / `--force scale=0.0 --force rd_software=0.0` |
| Second model | `--model <model id>` (rerun the recognition test with it first) |

## What to show (the visuals)

After a run, `python3 -m sim.report` copies `games.csv` and `paths.csv` into `reports/<run>/`. They have the same columns as `visuals/mock_data/`, so the dashboard, explainer and game view can show real results by swapping in those two files. Not done yet: the pages still show mock data (with a banner saying so) and the older wording "recapitalised" for what is now "With Starman".
