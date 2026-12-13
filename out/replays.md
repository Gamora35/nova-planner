# Fight replays, ship against ship

Each report with the opponent's loadout fought again: our fleets as fought (its setup), the opponent's ships rebuilt from its loadout (bare screen values times its hull's research, ours standing in for theirs, the breakthrough of its level and its enhancements by its stars). Each fleet's fire spreads evenly over the other side's living fleets, the expected value of the game's random pick each round. "Real" is the report, "model" the replay; damage is each fleet's total, life when its last ship fell (+: still there at the end).

Rules: armor_k 900, front 0.71, hit_base 0.3, hit_low 5e+03, hit_up 1e+04, k_ours 1.45, k_theirs 1.94, main 0.15, rear 0.11, res_hull_k 500, res_shd_k 900, true_dmg 0, true_theirs 0.0006 (data/duel.json, fitted to these same reports: in-sample).

## 2026-11-28_GT9904

| | Result | End | Their strength destroyed | Fleet 1 | Fleet 2 | Fleet 3 | Fleet 4 | Fleet 5 |
| :- | :- | :- | :- | :- | :- | :- | :- | :- |
| Real | defeat | 168 s | 60% | 11.25M, 168 s | 1.06M, 108 s | 1.90M, 147 s | 0.60M, 84 s | 0.28M, 96 s |
| Model | victory | 204 s | 100% | 12.33M, 204 s+ (+10%) | 2.13M, 204 s+ (+101%) | 1.32M, 204 s+ (-31%) | 0.59M, 70 s (-1%) | 0.40M, 56 s (+40%) |

200 model runs with a random target fleet each round, as the game picks: won 200, Fleet 1 damage 11.63M-12.52M (the middle 80%).

Loss 2.668.

## 2026-11-28_GuardianSix

| | Result | End | Their strength destroyed | Fleet 1 | Fleet 2 | Fleet 3 | Fleet 4 | Fleet 5 |
| :- | :- | :- | :- | :- | :- | :- | :- | :- |
| Real | defeat | 240 s | 73% | 20.45M, 240 s | 2.19M, 192 s | 2.33M, 213 s | 0.49M, 90 s | 0.49M, 93 s |
| Model | defeat | 222 s | 68% | 18.29M, 222 s (-11%) | 3.04M, 178 s (+39%) | 1.80M, 175 s (-23%) | 0.66M, 49 s (+34%) | 0.41M, 40 s (-16%) |

200 model runs with a random target fleet each round, as the game picks: won 0, Fleet 1 damage 16.94M-18.55M (the middle 80%).

Loss 0.530.

## 2026-11-28_KOCMOHAXT

| | Result | End | Their strength destroyed | Fleet 1 | Fleet 2 | Fleet 3 | Fleet 4 | Fleet 5 |
| :- | :- | :- | :- | :- | :- | :- | :- | :- |
| Real | victory | 228 s | 100% | 17.37M, 228 s+ | 2.98M, 210 s | 1.81M, 228 s+ | 0.54M, 87 s | 0.29M, 66 s |
| Model | victory | 130 s | 100% | 15.66M, 130 s+ (-10%) | 2.82M, 130 s+ (-5%) | 1.61M, 130 s+ (-11%) | 0.69M, 77 s (+28%) | 0.45M, 62 s (+54%) |

200 model runs with a random target fleet each round, as the game picks: won 200, Fleet 1 damage 15.02M-15.81M (the middle 80%).

Loss 1.481.

## 2026-11-28_momoyu

| | Result | End | Their strength destroyed | Fleet 1 | Fleet 2 | Fleet 3 | Fleet 4 | Fleet 5 |
| :- | :- | :- | :- | :- | :- | :- | :- | :- |
| Real | defeat | 156 s | 62% | 16.42M, 156 s | 2.60M, 138 s | 1.61M, 123 s | 0.42M, 36 s | 0.33M, 54 s |
| Model | defeat | 179 s | 74% | 16.19M, 179 s (-1%) | 2.72M, 138 s (+5%) | 1.65M, 152 s (+3%) | 0.54M, 44 s (+31%) | 0.33M, 35 s (-2%) |

200 model runs with a random target fleet each round, as the game picks: won 1, Fleet 1 damage 14.31M-16.79M (the middle 80%).

Loss 0.404.

## 2026-11-30_Crownstec

| | Result | End | Their strength destroyed | Fleet 1 | Fleet 2 | Fleet 3 | Fleet 4 | Fleet 5 |
| :- | :- | :- | :- | :- | :- | :- | :- | :- |
| Real | defeat | 114 s | 57% | 16.80M, 114 s | 1.90M, 111 s | 1.68M, 108 s | 0.26M, 30 s | 0.35M, 54 s |
| Model | defeat | 111 s | 57% | 18.35M, 111 s (+9%) | 3.08M, 103 s (+62%) | 1.77M, 101 s (+5%) | 0.42M, 35 s (+64%) | 0.25M, 29 s (-29%) |

200 model runs with a random target fleet each round, as the game picks: won 0, Fleet 1 damage 15.75M-18.72M (the middle 80%).

Loss 0.749.

## 2026-12-02_GT9904

| | Result | End | Their strength destroyed | Fleet 1 | Fleet 2 | Fleet 3 | Fleet 4 | Fleet 5 |
| :- | :- | :- | :- | :- | :- | :- | :- | :- |
| Real | victory | 327 s | 100% | 13.89M, 327 s+ | 2.06M, 138 s | 0.96M, 126 s | 0.23M, 21 s | 0.35M, 60 s |
| Model | victory | 240 s | 100% | 13.72M, 240 s+ (-1%) | 2.24M, 98 s (+9%) | 0.87M, 55 s (-9%) | 0.39M, 35 s (+68%) | 0.14M, 13 s (-60%) |

200 model runs with a random target fleet each round, as the game picks: won 80, Fleet 1 damage 12.35M-13.88M (the middle 80%).

Loss 1.680.

## 2026-12-02_Kisl

| | Result | End | Their strength destroyed | Fleet 1 | Fleet 2 | Fleet 3 | Fleet 4 | Fleet 5 |
| :- | :- | :- | :- | :- | :- | :- | :- | :- |
| Real | victory | 285 s | 100% | 17.25M, 285 s+ | 1.99M, 114 s | 1.41M, 93 s | 0.44M, 78 s | 0.10M, 15 s |
| Model | defeat | 159 s | 68% | 16.93M, 159 s (-2%) | 2.51M, 90 s (+26%) | 0.88M, 59 s (-38%) | 0.43M, 43 s (-1%) | 0.23M, 28 s (+139%) |

200 model runs with a random target fleet each round, as the game picks: won 16, Fleet 1 damage 16.14M-17.26M (the middle 80%).

Loss 2.307.

## 2026-12-02_momoyu

| | Result | End | Their strength destroyed | Fleet 1 | Fleet 2 | Fleet 3 | Fleet 4 | Fleet 5 |
| :- | :- | :- | :- | :- | :- | :- | :- | :- |
| Real | defeat | 318 s | 86% | 16.71M, 318 s | 2.66M, 96 s | 1.06M, 60 s | 0.39M, 48 s | 0.16M, 30 s |
| Model | defeat | 206 s | 75% | 17.63M, 206 s (+6%) | 2.81M, 87 s (+6%) | 1.07M, 61 s (+1%) | 0.50M, 43 s (+28%) | 0.24M, 28 s (+49%) |

200 model runs with a random target fleet each round, as the game picks: won 47, Fleet 1 damage 16.41M-18.38M (the middle 80%).

Loss 0.714.

## 2026-12-10_Backstabber

| | Result | End | Their strength destroyed | Fleet 1 | Fleet 2 | Fleet 3 | Fleet 4 | Fleet 5 |
| :- | :- | :- | :- | :- | :- | :- | :- | :- |
| Real | victory | 141 s | 100% | 18.28M, 141 s+ | 3.96M, 135 s+ | 1.47M, 90 s | 0.57M, 60 s | 0.29M, 39 s |
| Model | victory | 100 s | 100% | 20.79M, 100 s+ (+14%) | 4.10M, 100 s+ (+3%) | 1.65M, 100 s+ (+12%) | 0.85M, 63 s (+49%) | 0.41M, 38 s (+41%) |

200 model runs with a random target fleet each round, as the game picks: won 200, Fleet 1 damage 20.10M-21.08M (the middle 80%).

Loss 0.847.

## 2026-12-10_DKING

| | Result | End | Their strength destroyed | Fleet 1 | Fleet 2 | Fleet 3 | Fleet 4 | Fleet 5 |
| :- | :- | :- | :- | :- | :- | :- | :- | :- |
| Real | defeat | 114 s | 43% | 12.04M, 114 s | 1.78M, 78 s | 0.85M, 48 s | 0.31M, 27 s | 0.03M, 15 s |
| Model | defeat | 144 s | 47% | 16.43M, 144 s (+36%) | 2.57M, 85 s (+44%) | 0.90M, 60 s (+7%) | 0.49M, 46 s (+58%) | 0.24M, 30 s (+606%) |

200 model runs with a random target fleet each round, as the game picks: won 3, Fleet 1 damage 15.71M-16.65M (the middle 80%).

Loss 4.730.

## 2026-12-10_Finan

| | Result | End | Their strength destroyed | Fleet 1 | Fleet 2 | Fleet 3 | Fleet 4 | Fleet 5 |
| :- | :- | :- | :- | :- | :- | :- | :- | :- |
| Real | defeat | 150 s | 62% | 14.47M, 150 s | 2.28M, 93 s | 0.74M, 69 s | 0.08M, 18 s | 0.19M, 27 s |
| Model | victory | 160 s | 100% | 16.56M, 160 s+ (+14%) | 2.73M, 81 s (+20%) | 0.81M, 51 s (+9%) | 0.37M, 38 s (+362%) | 0.19M, 26 s (+2%) |

200 model runs with a random target fleet each round, as the game picks: won 199, Fleet 1 damage 15.69M-16.83M (the middle 80%).

Loss 3.111.

## 2026-12-10_llicariusil

| | Result | End | Their strength destroyed | Fleet 1 | Fleet 2 | Fleet 3 | Fleet 4 | Fleet 5 |
| :- | :- | :- | :- | :- | :- | :- | :- | :- |
| Real | defeat | 150 s | 52% | 14.27M, 150 s | 1.72M, 75 s | 1.44M, 102 s | 0.61M, 81 s | 0.34M, 36 s |
| Model | defeat | 139 s | 41% | 16.63M, 139 s (+17%) | 2.95M, 90 s (+72%) | 1.17M, 67 s (-19%) | 0.68M, 53 s (+11%) | 0.35M, 32 s (+4%) |

200 model runs with a random target fleet each round, as the game picks: won 0, Fleet 1 damage 15.59M-17.02M (the middle 80%).

Loss 0.720.

## 2026-12-12_BudvaD31-defence

| | Result | End | Their strength destroyed | Fleet 1 | Fleet 2 | Fleet 3 | Fleet 4 | Fleet 5 |
| :- | :- | :- | :- | :- | :- | :- | :- | :- |
| Real | victory | 276 s | 100% | 20.49M, 276 s+ | 2.28M, 123 s | 0.91M, 90 s | 0.58M, 72 s | 0.15M, 30 s |
| Model | victory | 222 s | 100% | 18.79M, 222 s+ (-8%) | 2.80M, 100 s (+23%) | 1.05M, 67 s (+15%) | 0.57M, 47 s (-1%) | 0.30M, 31 s (+98%) |

200 model runs with a random target fleet each round, as the game picks: won 176, Fleet 1 damage 17.87M-18.86M (the middle 80%).

Loss 0.747.

## 2026-12-12_BudvaD31

| | Result | End | Their strength destroyed | Fleet 1 | Fleet 2 | Fleet 3 | Fleet 4 | Fleet 5 |
| :- | :- | :- | :- | :- | :- | :- | :- | :- |
| Real | defeat | 216 s | 72% | 17.14M, 216 s | 1.95M, 102 s | 0.98M, 84 s | 0.40M, 33 s | 0.40M, 42 s |
| Model | victory | 222 s | 100% | 18.79M, 222 s+ (+10%) | 2.80M, 100 s (+44%) | 1.05M, 67 s (+7%) | 0.57M, 47 s (+43%) | 0.30M, 31 s (-24%) |

200 model runs with a random target fleet each round, as the game picks: won 176, Fleet 1 damage 17.87M-18.86M (the middle 80%).

Loss 0.738.

