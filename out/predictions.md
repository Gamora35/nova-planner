# Predictions

Each fight report as the calibration before it expected it (at the common fire level, as the planner sees a fight: the average opponent, not that one's loadout or kills): the honest test of the model. calibrate adds the reports it hasn't seen before it fits them; `python nsa.py predict` does it without fitting.

5 predictions: the result right in 3; the opponent destroyed off by 21 points on average; outcome loss 23.35 per report (the fit's measure, lower is better).

| Fleet | Damage: typical miss | model against report | Life: typical miss | model against report |
| --- | --- | --- | --- | --- |
| 1 | 6% | +12% | 78% | -40% |
| 2 | 19% | -4% | 42% | -30% |
| 3 | 33% | -29% | 39% | -19% |
| 4 | 39% | -17% | 70% | -2% |
| 5 | 87% | -36% | 54% | -10% |

| Report | Calibration | Model | Result: model | report | Destroyed: model | report | Fight: model | report | Loss |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-11-30_Crownstec | 2026-11-28 22:11 | pool | lost | lost | 63% | 57% | 140 s | 114 s | 11.70 |
| 2026-12-02_GT9904 | 2026-11-28 22:11 | pool | won | won | 100% | 100% | 184 s | 327 s | 32.36 |
| 2026-12-02_KOCMOHAXT | 2026-11-28 22:11 | pool | lost | won | 53% | 100% | 117 s | 207 s | 28.19 |
| 2026-12-02_Kisl | 2026-11-28 22:11 | pool | lost | won | 64% | 100% | 132 s | 285 s | 19.27 |
| 2026-12-02_momoyu | 2026-11-28 22:11 | pool | lost | lost | 72% | 86% | 144 s | 318 s | 25.22 |
