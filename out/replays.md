# Fight replays, ship against ship

Each report with the opponent's loadout fought again: our fleets as fought (its setup), the opponent's ships rebuilt from its loadout (bare screen values times its hull's research, ours standing in for theirs, the breakthrough of its level and its enhancements by its stars). Each fleet's fire spreads evenly over the other side's living fleets, the expected value of the game's random pick each round. "Real" is the report, "model" the replay; damage is each fleet's total, life when its last ship fell (+: still there at the end).

Rules: armor_k 900, front 0.71, hit_base 0.3, hit_low 5e+03, hit_up 1e+04, k_ours 1.3, k_theirs 1.82, main 0.15, rear 0.11, res_hull_k 500, res_shd_k 900, true_dmg 0, true_theirs 0.0123 (data/duel.json, fitted to these same reports: in-sample).

## 2026-11-28_GT9904

| | Result | End | Their strength destroyed | Fleet 1 | Fleet 2 | Fleet 3 | Fleet 4 | Fleet 5 |
| :- | :- | :- | :- | :- | :- | :- | :- | :- |
| Real | defeat | 168 s | 60% | 11.25M, 168 s | 1.06M, 108 s | 1.90M, 147 s | 0.60M, 84 s | 0.28M, 96 s |
| Model | victory | 218 s | 100% | 12.28M, 218 s+ (+9%) | 2.13M, 218 s+ (+101%) | 1.33M, 218 s+ (-30%) | 0.61M, 81 s (+2%) | 0.41M, 65 s (+45%) |

Loss 3.174.

## 2026-11-28_GuardianSix

| | Result | End | Their strength destroyed | Fleet 1 | Fleet 2 | Fleet 3 | Fleet 4 | Fleet 5 |
| :- | :- | :- | :- | :- | :- | :- | :- | :- |
| Real | defeat | 240 s | 73% | 20.45M, 240 s | 2.19M, 192 s | 2.33M, 213 s | 0.49M, 90 s | 0.49M, 93 s |
| Model | defeat | 152 s | 53% | 17.53M, 152 s (-14%) | 2.93M, 133 s (+34%) | 1.75M, 141 s (-25%) | 0.63M, 50 s (+28%) | 0.39M, 41 s (-21%) |

Loss 1.286.

## 2026-11-28_KOCMOHAXT

| | Result | End | Their strength destroyed | Fleet 1 | Fleet 2 | Fleet 3 | Fleet 4 | Fleet 5 |
| :- | :- | :- | :- | :- | :- | :- | :- | :- |
| Real | victory | 228 s | 100% | 17.37M, 228 s+ | 2.98M, 210 s | 1.81M, 228 s+ | 0.54M, 87 s | 0.29M, 66 s |
| Model | victory | 144 s | 100% | 15.70M, 144 s+ (-10%) | 2.83M, 144 s+ (-5%) | 1.61M, 144 s+ (-11%) | 0.67M, 78 s (+22%) | 0.43M, 63 s (+47%) |

Loss 1.093.

## 2026-11-28_momoyu

| | Result | End | Their strength destroyed | Fleet 1 | Fleet 2 | Fleet 3 | Fleet 4 | Fleet 5 |
| :- | :- | :- | :- | :- | :- | :- | :- | :- |
| Real | defeat | 156 s | 62% | 16.42M, 156 s | 2.60M, 138 s | 1.61M, 123 s | 0.42M, 36 s | 0.33M, 54 s |
| Model | defeat | 192 s | 74% | 16.15M, 192 s (-2%) | 2.67M, 139 s (+3%) | 1.66M, 167 s (+3%) | 0.57M, 49 s (+36%) | 0.34M, 40 s (+3%) |

Loss 0.640.

## 2026-11-30_Crownstec

| | Result | End | Their strength destroyed | Fleet 1 | Fleet 2 | Fleet 3 | Fleet 4 | Fleet 5 |
| :- | :- | :- | :- | :- | :- | :- | :- | :- |
| Real | defeat | 114 s | 57% | 16.80M, 114 s | 1.90M, 111 s | 1.68M, 108 s | 0.26M, 30 s | 0.35M, 54 s |
| Model | defeat | 103 s | 51% | 16.81M, 103 s (+0%) | 2.67M, 92 s (+40%) | 1.65M, 96 s (-2%) | 0.41M, 37 s (+60%) | 0.25M, 31 s (-31%) |

Loss 0.694.

## 2026-12-02_GT9904

| | Result | End | Their strength destroyed | Fleet 1 | Fleet 2 | Fleet 3 | Fleet 4 | Fleet 5 |
| :- | :- | :- | :- | :- | :- | :- | :- | :- |
| Real | victory | 327 s | 100% | 13.89M, 327 s+ | 2.06M, 138 s | 0.96M, 126 s | 0.23M, 21 s | 0.35M, 60 s |
| Model | victory | 255 s | 100% | 13.68M, 255 s+ (-2%) | 2.26M, 107 s (+10%) | 0.89M, 61 s (-7%) | 0.39M, 38 s (+68%) | 0.14M, 14 s (-61%) |

Loss 1.614.

## 2026-12-02_Kisl

| | Result | End | Their strength destroyed | Fleet 1 | Fleet 2 | Fleet 3 | Fleet 4 | Fleet 5 |
| :- | :- | :- | :- | :- | :- | :- | :- | :- |
| Real | victory | 285 s | 100% | 17.25M, 285 s+ | 1.99M, 114 s | 1.41M, 93 s | 0.44M, 78 s | 0.10M, 15 s |
| Model | defeat | 135 s | 54% | 16.02M, 135 s (-7%) | 2.28M, 83 s (+15%) | 0.84M, 60 s (-40%) | 0.41M, 44 s (-5%) | 0.22M, 29 s (+129%) |

Loss 2.999.

## 2026-12-02_momoyu

| | Result | End | Their strength destroyed | Fleet 1 | Fleet 2 | Fleet 3 | Fleet 4 | Fleet 5 |
| :- | :- | :- | :- | :- | :- | :- | :- | :- |
| Real | defeat | 318 s | 86% | 16.71M, 318 s | 2.66M, 96 s | 1.06M, 60 s | 0.39M, 48 s | 0.16M, 30 s |
| Model | defeat | 232 s | 86% | 17.73M, 232 s (+6%) | 2.85M, 99 s (+7%) | 1.11M, 69 s (+4%) | 0.52M, 49 s (+34%) | 0.26M, 31 s (+59%) |

Loss 0.571.

## 2026-12-10_llicariusil

| | Result | End | Their strength destroyed | Fleet 1 | Fleet 2 | Fleet 3 | Fleet 4 | Fleet 5 |
| :- | :- | :- | :- | :- | :- | :- | :- | :- |
| Real | defeat | 150 s | 52% | 14.27M, 150 s | 1.72M, 75 s | 1.44M, 102 s | 0.61M, 81 s | 0.34M, 36 s |
| Model | victory | 148 s | 100% | 16.81M, 148 s+ (+18%) | 3.32M, 148 s+ (+93%) | 1.35M, 110 s (-7%) | 0.81M, 84 s (+33%) | 0.41M, 48 s (+21%) |

Loss 2.194.

