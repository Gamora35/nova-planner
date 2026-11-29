# Fight replays, ship against ship

Each report with the opponent's loadout fought again: our fleets as fought (its setup), the opponent's ships rebuilt from its loadout (bare screen values times its hull's research, ours standing in for theirs, the breakthrough of its level and its enhancements by its stars). Each fleet's fire spreads evenly over the other side's living fleets, the expected value of the game's random pick each round. "Real" is the report, "model" the replay; damage is each fleet's total, life when its last ship fell (+: still there at the end).

Rules: armor_k 707, front 0.754, hit_base 0.443, hit_low 5e+03, hit_up 1e+04, k_ours 1.55, k_theirs 3.1, main 0.174, rear 0.0443, res_hull_k 191, res_shd_k 900 (data/duel.json, fitted to these same reports: in-sample).

## 2026-11-28_GT9904

| | Result | End | Their strength destroyed | Fleet 1 | Fleet 2 | Fleet 3 | Fleet 4 | Fleet 5 |
| :- | :- | :- | :- | :- | :- | :- | :- | :- |
| Real | defeat | 168 s | 60% | 11.25M, 168 s | 1.06M, 108 s | 1.90M, 147 s | 0.60M, 84 s | 0.28M, 96 s |
| Model | defeat | 210 s | 52% | 11.21M, 210 s (-0%) | 1.81M, 185 s (+70%) | 1.28M, 173 s (-32%) | 0.56M, 57 s (-7%) | 0.36M, 41 s (+28%) |

Loss 1.409.

## 2026-11-28_GuardianSix

| | Result | End | Their strength destroyed | Fleet 1 | Fleet 2 | Fleet 3 | Fleet 4 | Fleet 5 |
| :- | :- | :- | :- | :- | :- | :- | :- | :- |
| Real | defeat | 240 s | 73% | 20.45M, 240 s | 2.19M, 192 s | 2.33M, 213 s | 0.49M, 90 s | 0.49M, 93 s |
| Model | defeat | 180 s | 47% | 16.83M, 180 s (-18%) | 2.65M, 161 s (+21%) | 1.76M, 134 s (-25%) | 0.61M, 38 s (+25%) | 0.35M, 29 s (-28%) |

Loss 1.225.

## 2026-11-28_KOCMOHAXT

| | Result | End | Their strength destroyed | Fleet 1 | Fleet 2 | Fleet 3 | Fleet 4 | Fleet 5 |
| :- | :- | :- | :- | :- | :- | :- | :- | :- |
| Real | victory | 228 s | 100% | 17.37M, 228 s+ | 2.98M, 210 s | 1.81M, 228 s+ | 0.54M, 87 s | 0.29M, 66 s |
| Model | victory | 202 s | 100% | 16.01M, 202 s+ (-8%) | 2.54M, 202 s+ (-15%) | 1.72M, 202 s+ (-5%) | 0.60M, 57 s (+11%) | 0.38M, 45 s (+28%) |

Loss 0.269.

## 2026-11-28_momoyu

| | Result | End | Their strength destroyed | Fleet 1 | Fleet 2 | Fleet 3 | Fleet 4 | Fleet 5 |
| :- | :- | :- | :- | :- | :- | :- | :- | :- |
| Real | defeat | 156 s | 62% | 16.42M, 156 s | 2.60M, 138 s | 1.61M, 123 s | 0.42M, 36 s | 0.33M, 54 s |
| Model | defeat | 140 s | 41% | 14.64M, 140 s (-11%) | 2.37M, 123 s (-9%) | 1.60M, 113 s (-1%) | 0.48M, 34 s (+16%) | 0.27M, 25 s (-20%) |

Loss 0.445.

