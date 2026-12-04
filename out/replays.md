# Fight replays, ship against ship

Each report with the opponent's loadout fought again: our fleets as fought (its setup), the opponent's ships rebuilt from its loadout (bare screen values times its hull's research, ours standing in for theirs, the breakthrough of its level and its enhancements by its stars). Each fleet's fire spreads evenly over the other side's living fleets, the expected value of the game's random pick each round. "Real" is the report, "model" the replay; damage is each fleet's total, life when its last ship fell (+: still there at the end).

Rules: armor_k 900, front 0.71, hit_base 0.3, hit_low 5e+03, hit_up 1e+04, k_ours 1.08, k_theirs 1.63, main 0.15, rear 0.11, res_hull_k 500, res_shd_k 900, true_dmg 0.01 (data/duel.json, fitted to these same reports: in-sample).

## 2026-11-28_GT9904

| | Result | End | Their strength destroyed | Fleet 1 | Fleet 2 | Fleet 3 | Fleet 4 | Fleet 5 |
| :- | :- | :- | :- | :- | :- | :- | :- | :- |
| Real | defeat | 168 s | 60% | 11.25M, 168 s | 1.06M, 108 s | 1.90M, 147 s | 0.60M, 84 s | 0.28M, 96 s |
| Model | victory | 189 s | 100% | 12.21M, 189 s+ (+9%) | 2.17M, 189 s+ (+104%) | 1.34M, 189 s+ (-29%) | 0.62M, 91 s (+2%) | 0.41M, 73 s (+45%) |

Loss 2.277.

## 2026-11-28_GuardianSix

| | Result | End | Their strength destroyed | Fleet 1 | Fleet 2 | Fleet 3 | Fleet 4 | Fleet 5 |
| :- | :- | :- | :- | :- | :- | :- | :- | :- |
| Real | defeat | 240 s | 73% | 20.45M, 240 s | 2.19M, 192 s | 2.33M, 213 s | 0.49M, 90 s | 0.49M, 93 s |
| Model | defeat | 174 s | 53% | 17.61M, 174 s (-14%) | 2.96M, 152 s (+35%) | 1.77M, 161 s (-24%) | 0.61M, 56 s (+25%) | 0.38M, 46 s (-23%) |

Loss 0.956.

## 2026-11-28_KOCMOHAXT

| | Result | End | Their strength destroyed | Fleet 1 | Fleet 2 | Fleet 3 | Fleet 4 | Fleet 5 |
| :- | :- | :- | :- | :- | :- | :- | :- | :- |
| Real | victory | 228 s | 100% | 17.37M, 228 s+ | 2.98M, 210 s | 1.81M, 228 s+ | 0.54M, 87 s | 0.29M, 66 s |
| Model | victory | 162 s | 100% | 15.68M, 162 s+ (-10%) | 2.85M, 162 s+ (-4%) | 1.62M, 162 s+ (-10%) | 0.65M, 86 s (+20%) | 0.42M, 68 s (+44%) |

Loss 0.725.

## 2026-11-28_momoyu

| | Result | End | Their strength destroyed | Fleet 1 | Fleet 2 | Fleet 3 | Fleet 4 | Fleet 5 |
| :- | :- | :- | :- | :- | :- | :- | :- | :- |
| Real | defeat | 156 s | 62% | 16.42M, 156 s | 2.60M, 138 s | 1.61M, 123 s | 0.42M, 36 s | 0.33M, 54 s |
| Model | defeat | 202 s | 63% | 16.05M, 202 s (-2%) | 2.69M, 152 s (+4%) | 1.67M, 182 s (+3%) | 0.55M, 55 s (+32%) | 0.33M, 44 s (-1%) |

Loss 0.824.

## 2026-11-30_Crownstec

| | Result | End | Their strength destroyed | Fleet 1 | Fleet 2 | Fleet 3 | Fleet 4 | Fleet 5 |
| :- | :- | :- | :- | :- | :- | :- | :- | :- |
| Real | defeat | 114 s | 57% | 16.80M, 114 s | 1.90M, 111 s | 1.68M, 108 s | 0.26M, 30 s | 0.35M, 54 s |
| Model | defeat | 117 s | 49% | 16.61M, 117 s (-1%) | 2.66M, 105 s (+40%) | 1.64M, 109 s (-2%) | 0.41M, 42 s (+57%) | 0.24M, 34 s (-32%) |

Loss 0.637.

## 2026-12-02_GT9904

| | Result | End | Their strength destroyed | Fleet 1 | Fleet 2 | Fleet 3 | Fleet 4 | Fleet 5 |
| :- | :- | :- | :- | :- | :- | :- | :- | :- |
| Real | victory | 327 s | 100% | 13.89M, 327 s+ | 2.06M, 138 s | 0.96M, 126 s | 0.23M, 21 s | 0.35M, 60 s |
| Model | victory | 209 s | 100% | 13.69M, 209 s+ (-1%) | 2.29M, 119 s (+11%) | 0.88M, 67 s (-8%) | 0.37M, 41 s (+59%) | 0.13M, 15 s (-63%) |

Loss 1.931.

## 2026-12-02_Kisl

| | Result | End | Their strength destroyed | Fleet 1 | Fleet 2 | Fleet 3 | Fleet 4 | Fleet 5 |
| :- | :- | :- | :- | :- | :- | :- | :- | :- |
| Real | victory | 285 s | 100% | 17.25M, 285 s+ | 1.99M, 114 s | 1.41M, 93 s | 0.44M, 78 s | 0.10M, 15 s |
| Model | defeat | 153 s | 54% | 16.09M, 153 s (-7%) | 2.28M, 93 s (+15%) | 0.83M, 67 s (-41%) | 0.41M, 49 s (-7%) | 0.22M, 33 s (+122%) |

Loss 2.700.

## 2026-12-02_momoyu

| | Result | End | Their strength destroyed | Fleet 1 | Fleet 2 | Fleet 3 | Fleet 4 | Fleet 5 |
| :- | :- | :- | :- | :- | :- | :- | :- | :- |
| Real | defeat | 318 s | 86% | 16.71M, 318 s | 2.66M, 96 s | 1.06M, 60 s | 0.39M, 48 s | 0.16M, 30 s |
| Model | defeat | 246 s | 90% | 18.45M, 246 s (+10%) | 2.84M, 110 s (+7%) | 1.08M, 77 s (+2%) | 0.50M, 54 s (+30%) | 0.25M, 35 s (+53%) |

Loss 0.470.

