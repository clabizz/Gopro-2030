# Archive: runs the current results replace

Each run was made on an earlier engine. Kept for the record; none of them is a result. The current results are
`reports/ai-20261127-210401-main` (main study) and `reports/bestshot` (fairness check).

| Run | Engine commit | What it showed, and why it's replaced |
|---|---|---|
| dryrun-calibrated | 09cc041 | First rule-agent run of all 1,920 games after calibration. Calibration redone later. |
| dryrun-20261126-235018-fade, dryrun-20261127-001731-subs | 96f3a75 | Rule agents with fading momentum and fixed subscriptions. Engine changed after. |
| ai-…-pilot, pilot2, pilot3 | 7f11d44 | First AI pilots. Engine fixes and new segment constants came after. |
| ai-…-pilot4 | 1a99885 | R&D with diminishing returns. |
| ai-…-pilot5 | 6265b36 | 1 of 30 reach 2030. Started the fix branch: 2026 was played by the agents, not with the real moves. |
| ai-…-pilot6-branch | 520cd64 | 2026 played with real moves: 9 of 30 reach 2030. Costs not yet checked against the 10-Q. |
| ai-…-pilot7-costs | 65c29bb | Real camera margin: 15 of 30 reach 2030, but 13 survivors are shells (share under 7%). |
| ai-…-pilot8-archive-goal | ab1754d | Archive sales capped, GoPro judged on a real camera business: 1 of 30. |
| ai-…-pilot9-overheads | 514cf16 | Overheads half fixed, half following revenue: 1 of 30. Then the parent became an unlimited backstop (6665724). |
| ai-20261127-195142-bestplan-vs-ai-fixed | 6665724 | GoPro forced to the search's best plan against AI rivals: 27 of 30 succeed. Run before every firm got the same R&D efficiency (8a1be90); under the old one each GoPro R&D dollar bought about twice DJI's quality, so this win is an engine artefact. |

Raw runs of these, and of the calibration, recognition and referee experiments, are in `results/archive/`, which is
not in git (except bestplan-vs-ai-fixed). `results/archive/ai-20261127-165606-bestplan-vs-ai` is invalid: `--force`
then overwrote GoPro's real 2026 moves.
