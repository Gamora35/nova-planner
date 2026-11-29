# Fight replays, ship against ship

Each report with the opponent's loadout fought again: our fleets as fought (its setup), the opponent's ships rebuilt from its loadout (bare screen values times its hull's research, ours standing in for theirs, the breakthrough of its level and its enhancements by its stars). Each fleet's fire spreads evenly over the other side's living fleets, the expected value of the game's random pick each round. "Real" is the report, "model" the replay; damage is each fleet's total, life when its last ship fell (+: still there at the end).

Rules: armor_k 604, front 0.734, hit_base 0.479, hit_low 5e+03, hit_up 1e+04, k_ours 1.58, k_theirs 3.15, main 0.178, rear 0.0432, res_hull_k 196, res_shd_k 900 (data/duel.json, fitted to these same reports: in-sample).

## 2026-11-28_GT9904

| | Result | End | Their strength destroyed | Fleet 1 | Fleet 2 | Fleet 3 | Fleet 4 | Fleet 5 |
| :- | :- | :- | :- | :- | :- | :- | :- | :- |
| Real | defeat | 168 s | 60% | 11.25M, 168 s | 1.06M, 108 s | 1.90M, 147 s | 0.60M, 84 s | 0.28M, 96 s |
| Model | defeat | 211 s | 52% | 11.25M, 211 s (-0%) | 1.79M, 182 s (+69%) | 1.31M, 172 s (-31%) | 0.58M, 56 s (-4%) | 0.37M, 41 s (+32%) |

100 model runs with a random target fleet each round, as the game picks: won 0, Fleet 1 damage 10.37M-11.39M (the middle 80%).

Loss 1.373.

## 2026-11-28_GuardianSix

| | Result | End | Their strength destroyed | Fleet 1 | Fleet 2 | Fleet 3 | Fleet 4 | Fleet 5 |
| :- | :- | :- | :- | :- | :- | :- | :- | :- |
| Real | defeat | 240 s | 73% | 20.45M, 240 s | 2.19M, 192 s | 2.33M, 213 s | 0.49M, 90 s | 0.49M, 93 s |
| Model | defeat | 185 s | 47% | 16.86M, 185 s (-18%) | 2.63M, 160 s (+20%) | 1.80M, 137 s (-23%) | 0.65M, 38 s (+31%) | 0.37M, 28 s (-25%) |

100 model runs with a random target fleet each round, as the game picks: won 0, Fleet 1 damage 15.96M-17.05M (the middle 80%).

Loss 1.188.

## 2026-11-28_KOCMOHAXT

| | Result | End | Their strength destroyed | Fleet 1 | Fleet 2 | Fleet 3 | Fleet 4 | Fleet 5 |
| :- | :- | :- | :- | :- | :- | :- | :- | :- |
| Real | victory | 228 s | 100% | 17.37M, 228 s+ | 2.98M, 210 s | 1.81M, 228 s+ | 0.54M, 87 s | 0.29M, 66 s |
| Model | victory | 209 s | 100% | 15.91M, 209 s+ (-8%) | 2.55M, 209 s+ (-14%) | 1.77M, 209 s+ (-2%) | 0.63M, 58 s (+15%) | 0.40M, 44 s (+35%) |

100 model runs with a random target fleet each round, as the game picks: won 100, Fleet 1 damage 15.09M-15.83M (the middle 80%).

Loss 0.279.

## 2026-11-28_momoyu

| | Result | End | Their strength destroyed | Fleet 1 | Fleet 2 | Fleet 3 | Fleet 4 | Fleet 5 |
| :- | :- | :- | :- | :- | :- | :- | :- | :- |
| Real | defeat | 156 s | 62% | 16.42M, 156 s | 2.60M, 138 s | 1.61M, 123 s | 0.42M, 36 s | 0.33M, 54 s |
| Model | defeat | 142 s | 41% | 15.04M, 142 s (-8%) | 2.36M, 122 s (-9%) | 1.63M, 113 s (+2%) | 0.51M, 34 s (+23%) | 0.28M, 25 s (-15%) |

100 model runs with a random target fleet each round, as the game picks: won 0, Fleet 1 damage 13.95M-15.09M (the middle 80%).

Loss 0.452.

