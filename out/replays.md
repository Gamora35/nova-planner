# Fight replays, ship against ship

Each report with the opponent's loadout fought again: our fleets as fought (its setup), the opponent's ships rebuilt from its loadout (bare screen values times its hull's research, ours standing in for theirs, the breakthrough of its level and its enhancements by its stars). Each fleet's fire spreads evenly over the other side's living fleets, the expected value of the game's random pick each round. "Real" is the report, "model" the replay; damage is each fleet's total, life when its last ship fell (+: still there at the end).

Rules: armor_k 900, front 0.71, hit_base 0.3, hit_low 5e+03, hit_up 1e+04, k_ours 1.42, k_theirs 1.8, main 0.15, rear 0.11, res_hull_k 500, res_shd_k 900, true_dmg 0, true_theirs 0.0067 (data/duel.json, fitted to these same reports: in-sample).

## 2026-11-28_GT9904

| | Result | End | Their strength destroyed | Fleet 1 | Fleet 2 | Fleet 3 | Fleet 4 | Fleet 5 |
| :- | :- | :- | :- | :- | :- | :- | :- | :- |
| Real | defeat | 168 s | 60% | 11.25M, 168 s | 1.06M, 108 s | 1.90M, 147 s | 0.60M, 84 s | 0.28M, 96 s |
| Model | victory | 207 s | 100% | 12.31M, 207 s+ (+9%) | 2.12M, 207 s+ (+100%) | 1.32M, 207 s+ (-31%) | 0.60M, 75 s (+0%) | 0.40M, 60 s (+42%) |

Loss 2.771.

## 2026-11-28_GuardianSix

| | Result | End | Their strength destroyed | Fleet 1 | Fleet 2 | Fleet 3 | Fleet 4 | Fleet 5 |
| :- | :- | :- | :- | :- | :- | :- | :- | :- |
| Real | defeat | 240 s | 73% | 20.45M, 240 s | 2.19M, 192 s | 2.33M, 213 s | 0.49M, 90 s | 0.49M, 93 s |
| Model | defeat | 219 s | 68% | 18.29M, 219 s (-11%) | 3.02M, 163 s (+38%) | 1.80M, 177 s (-23%) | 0.67M, 52 s (+37%) | 0.43M, 42 s (-14%) |

Loss 0.545.

## 2026-11-28_KOCMOHAXT

| | Result | End | Their strength destroyed | Fleet 1 | Fleet 2 | Fleet 3 | Fleet 4 | Fleet 5 |
| :- | :- | :- | :- | :- | :- | :- | :- | :- |
| Real | victory | 228 s | 100% | 17.37M, 228 s+ | 2.98M, 210 s | 1.81M, 228 s+ | 0.54M, 87 s | 0.29M, 66 s |
| Model | victory | 132 s | 100% | 15.64M, 132 s+ (-10%) | 2.82M, 132 s+ (-5%) | 1.61M, 132 s+ (-11%) | 0.71M, 83 s (+30%) | 0.47M, 67 s (+58%) |

Loss 1.473.

## 2026-11-28_momoyu

| | Result | End | Their strength destroyed | Fleet 1 | Fleet 2 | Fleet 3 | Fleet 4 | Fleet 5 |
| :- | :- | :- | :- | :- | :- | :- | :- | :- |
| Real | defeat | 156 s | 62% | 16.42M, 156 s | 2.60M, 138 s | 1.61M, 123 s | 0.42M, 36 s | 0.33M, 54 s |
| Model | defeat | 197 s | 74% | 16.45M, 197 s (+0%) | 2.70M, 138 s (+4%) | 1.66M, 158 s (+3%) | 0.56M, 47 s (+35%) | 0.34M, 37 s (+2%) |

Loss 0.619.

## 2026-11-30_Crownstec

| | Result | End | Their strength destroyed | Fleet 1 | Fleet 2 | Fleet 3 | Fleet 4 | Fleet 5 |
| :- | :- | :- | :- | :- | :- | :- | :- | :- |
| Real | defeat | 114 s | 57% | 16.80M, 114 s | 1.90M, 111 s | 1.68M, 108 s | 0.26M, 30 s | 0.35M, 54 s |
| Model | defeat | 112 s | 57% | 18.35M, 112 s (+9%) | 3.01M, 102 s (+58%) | 1.80M, 104 s (+7%) | 0.44M, 37 s (+71%) | 0.26M, 31 s (-26%) |

Loss 0.741.

## 2026-12-02_GT9904

| | Result | End | Their strength destroyed | Fleet 1 | Fleet 2 | Fleet 3 | Fleet 4 | Fleet 5 |
| :- | :- | :- | :- | :- | :- | :- | :- | :- |
| Real | victory | 327 s | 100% | 13.89M, 327 s+ | 2.06M, 138 s | 0.96M, 126 s | 0.23M, 21 s | 0.35M, 60 s |
| Model | victory | 239 s | 100% | 13.66M, 239 s+ (-2%) | 2.25M, 103 s (+9%) | 0.89M, 59 s (-7%) | 0.41M, 38 s (+74%) | 0.15M, 14 s (-57%) |

Loss 1.591.

## 2026-12-02_Kisl

| | Result | End | Their strength destroyed | Fleet 1 | Fleet 2 | Fleet 3 | Fleet 4 | Fleet 5 |
| :- | :- | :- | :- | :- | :- | :- | :- | :- |
| Real | victory | 285 s | 100% | 17.25M, 285 s+ | 1.99M, 114 s | 1.41M, 93 s | 0.44M, 78 s | 0.10M, 15 s |
| Model | defeat | 162 s | 68% | 16.87M, 162 s (-2%) | 2.58M, 96 s (+29%) | 0.90M, 62 s (-36%) | 0.44M, 45 s (+2%) | 0.24M, 30 s (+147%) |

Loss 2.308.

## 2026-12-02_momoyu

| | Result | End | Their strength destroyed | Fleet 1 | Fleet 2 | Fleet 3 | Fleet 4 | Fleet 5 |
| :- | :- | :- | :- | :- | :- | :- | :- | :- |
| Real | defeat | 318 s | 86% | 16.71M, 318 s | 2.66M, 96 s | 1.06M, 60 s | 0.39M, 48 s | 0.16M, 30 s |
| Model | defeat | 222 s | 75% | 17.87M, 222 s (+7%) | 2.84M, 92 s (+7%) | 1.10M, 65 s (+4%) | 0.51M, 46 s (+32%) | 0.25M, 29 s (+55%) |

Loss 0.656.

## 2026-12-10_llicariusil

| | Result | End | Their strength destroyed | Fleet 1 | Fleet 2 | Fleet 3 | Fleet 4 | Fleet 5 |
| :- | :- | :- | :- | :- | :- | :- | :- | :- |
| Real | defeat | 150 s | 52% | 14.27M, 150 s | 1.72M, 75 s | 1.44M, 102 s | 0.61M, 81 s | 0.34M, 36 s |
| Model | defeat | 142 s | 41% | 16.67M, 142 s (+17%) | 2.98M, 95 s (+73%) | 1.20M, 71 s (-17%) | 0.70M, 56 s (+14%) | 0.36M, 34 s (+6%) |

Loss 0.721.

