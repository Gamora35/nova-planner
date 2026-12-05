# Ship tables

Made by `python rank_ships.py` from data/reference_ships.json: every ship at Lv80, items Lv20, in a standard fleet (Crescent Front, Sceptrum Front, Argo Main, Troy Main, Mechanical Rear, Yz Rear, Athena Rear, Undead Zeus Flagship) against the opponent of data/calibration.json. Your hulls carry Lv20 score-125 items and so do the newer ships (items125 in reference_ships.json: their reference items with every non-125 piece swapped for its 125 counterpart).

Tank: extra fleet damage with the ship in the front row (it keeps the others alive while it holds). Damage: the same in the main or rear row. Soak: the opponent's raw damage the ship takes before it dies. Grades: A at 70% or more of the best in that column, B 50%, C 30%, D below. Leadership: the reference screen's figure (about 2x your hulls' now).

## Tanks (front row)

|  # | Ship                | Class | Owned | Value | Grade | Per 100 lead |   Soak | Lead | Note                        |
| -: | ------------------- | ----- | ----- | ----: | ----- | -----------: | -----: | ---: | --------------------------- |
|  1 | Crescent            | BB    | yes   |  5.2M | A     |         1.33 | 124.3M |  387 |                             |
|  2 | Max                 | DN    |       |  4.7M | A     |         1.23 |  69.2M |  379 |                             |
|  3 | Antu'valu           | BB    | yes   |  4.1M | A     |         1.11 | 132.9M |  371 |                             |
|  4 | Pacificator         | BB    | yes   |  3.1M | B     |         0.93 |  36.4M |  335 | condition not met: 2.5M     |
|  5 | Spectral Aether     | DN    |       |  3.0M | B     |         0.60 |  39.4M |  498 | condition not met: 2.3M     |
|  6 | Agony Hecate        | BB    | yes   |  2.9M | B     |         0.76 |  51.3M |  380 |                             |
|  7 | Dzta'madr           | CL    | yes   |  2.8M | B     |         1.41 |  20.3M |  198 | condition not met: 2.5M     |
|  8 | Xin                 | DN    |       |  2.8M | B     |         0.56 |  54.4M |  495 |                             |
|  9 | Flame Peak          | DN    |       |  2.7M | B     |         0.50 |  17.9M |  534 | condition not met: 2.3M     |
| 10 | Hunter              | BB    | yes   |  2.5M | C     |         0.86 |  57.7M |  287 |                             |
| 11 | Mycenae             | BB    | yes   |  2.4M | C     |         0.65 |  18.0M |  365 |                             |
| 12 | Ares                | BB    |       |  2.4M | C     |         0.77 |  24.6M |  307 |                             |
| 13 | Heimdall            | DN    |       |  2.2M | C     |         0.56 |  12.0M |  393 | without carried ships: 1.2M |
| 14 | Lura                | DN    | yes   |  1.9M | C     |         0.50 |  39.4M |  380 |                             |
| 15 | Yz                  | CL    | yes   |  1.5M | D     |         0.65 |  14.0M |  234 |                             |
| 16 | Mechanical          | CL    | yes   |  1.2M | D     |         0.64 |  23.9M |  185 |                             |
| 17 | Honor               | DN    |       |  1.1M | D     |         0.28 |  23.2M |  380 |                             |
| 18 | Labarum             | CL    |       |  1.1M | D     |         0.41 |  23.1M |  259 |                             |
| 19 | Troy                | DD    | yes   |  1.1M | D     |         0.83 |  12.0M |  127 |                             |
| 20 | Ner                 | BB    |       |  1.0M | D     |         0.29 |   8.5M |  361 | condition not met: 0.8M     |
| 21 | Grim Eclipse        | BB    |       |  1.0M | D     |         0.29 |  13.7M |  345 | condition not met: 0.7M     |
| 22 | Tigris              | BB    | yes   |  1.0M | D     |         0.35 |  22.8M |  281 |                             |
| 23 | Sceptrum            | BB    | yes   |  0.9M | D     |         0.32 |  19.9M |  281 |                             |
| 24 | Shadow Nox          | CL    | yes   |  0.8M | D     |         0.32 |  11.5M |  264 |                             |
| 25 | Fury Zelos          | DD    |       |  0.8M | D     |         0.32 |   5.7M |  263 |                             |
| 26 | Musca Borealis      | CL    | yes   |  0.7M | D     |         0.38 |  15.2M |  187 |                             |
| 27 | Undead Zeus         | CL    | yes   |  0.6M | D     |         0.31 |   8.4M |  198 |                             |
| 28 | Argo                | DD    | yes   |  0.6M | D     |         0.48 |   5.4M |  125 |                             |
| 29 | Nebula              | CL    | yes   |  0.6M | D     |         0.33 |  11.4M |  184 |                             |
| 30 | Athena              | CL    | yes   |  0.5M | D     |         0.27 |   4.7M |  187 |                             |
| 31 | Poseidon Industrial | CL    |       |  0.4M | D     |         0.18 |   5.4M |  253 | condition not met: 0.4M     |
| 32 | Apollo Industrial   | DD    |       |  0.4M | D     |         0.32 |   4.8M |  126 | condition not met: 0.4M     |
| 33 | Pyxis               | DD    | yes   |  0.3M | D     |         0.28 |   6.6M |  113 |                             |
| 34 | Ophion              | DD    | yes   |  0.3M | D     |         0.28 |   6.2M |  109 |                             |
| 35 | Caelum              | DD    | yes   |  0.3M | D     |         0.26 |   5.5M |  109 |                             |
| 36 | Desolate Nesoi      | FF    | yes   |  0.2M | D     |         0.27 |   3.6M |   87 |                             |
| 37 | Puck                | FF    | yes   |  0.2M | D     |         0.31 |   5.0M |   75 |                             |
| 38 | Demeter             | FF    | yes   |  0.1M | D     |         0.21 |   3.1M |   72 |                             |

## Damage dealers (main or rear row)

|  # | Ship                | Class | Owned | Value | Grade | Per 100 lead |   Soak | Lead | Note                        |
| -: | ------------------- | ----- | ----- | ----: | ----- | -----------: | -----: | ---: | --------------------------- |
|  1 | Heimdall            | DN    |       |  6.0M | A     |         1.52 |  12.0M |  393 | without carried ships: 3.2M |
|  2 | Max                 | DN    |       |  6.0M | A     |         1.57 |  69.2M |  379 |                             |
|  3 | Flame Peak          | DN    |       |  5.2M | A     |         0.97 |  17.9M |  534 | condition not met: 4.0M     |
|  4 | Mycenae             | BB    | yes   |  5.1M | A     |         1.40 |  18.0M |  365 |                             |
|  5 | Pacificator         | BB    | yes   |  4.8M | A     |         1.44 |  36.4M |  335 | condition not met: 4.0M     |
|  6 | Spectral Aether     | DN    |       |  4.3M | A     |         0.86 |  39.4M |  498 | condition not met: 3.6M     |
|  7 | Agony Hecate        | BB    | yes   |  4.3M | A     |         1.13 |  51.3M |  380 |                             |
|  8 | Ner                 | BB    |       |  4.0M | B     |         1.11 |   8.5M |  361 | condition not met: 2.7M     |
|  9 | Xin                 | DN    |       |  3.9M | B     |         0.80 |  54.4M |  495 |                             |
| 10 | Ares                | BB    |       |  3.9M | B     |         1.28 |  24.6M |  307 |                             |
| 11 | Antu'valu           | BB    | yes   |  3.9M | B     |         1.05 | 132.9M |  371 |                             |
| 12 | Crescent            | BB    | yes   |  3.9M | B     |         1.00 | 124.3M |  387 |                             |
| 13 | Dzta'madr           | CL    | yes   |  3.7M | B     |         1.89 |  20.3M |  198 | condition not met: 3.4M     |
| 14 | Fury Zelos          | DD    |       |  3.7M | B     |         1.39 |   5.7M |  263 |                             |
| 15 | Hunter              | BB    | yes   |  3.4M | B     |         1.18 |  57.7M |  287 |                             |
| 16 | Yz                  | CL    | yes   |  3.4M | B     |         1.45 |  14.0M |  234 |                             |
| 17 | Lura                | DN    | yes   |  3.0M | B     |         0.79 |  39.4M |  380 |                             |
| 18 | Troy                | DD    | yes   |  2.7M | C     |         2.11 |  12.0M |  127 |                             |
| 19 | Argo                | DD    | yes   |  2.6M | C     |         2.07 |   5.4M |  125 |                             |
| 20 | Undead Zeus         | CL    | yes   |  2.4M | C     |         1.21 |   8.4M |  198 |                             |
| 21 | Shadow Nox          | CL    | yes   |  2.0M | C     |         0.77 |  11.5M |  264 |                             |
| 22 | Athena              | CL    | yes   |  2.0M | C     |         1.07 |   4.7M |  187 |                             |
| 23 | Mechanical          | CL    | yes   |  2.0M | C     |         1.08 |  23.9M |  185 |                             |
| 24 | Honor               | DN    |       |  2.0M | C     |         0.52 |  23.2M |  380 |                             |
| 25 | Labarum             | CL    |       |  1.9M | C     |         0.75 |  23.1M |  259 |                             |
| 26 | Tigris              | BB    | yes   |  1.8M | C     |         0.64 |  22.8M |  281 |                             |
| 27 | Grim Eclipse        | BB    |       |  1.8M | D     |         0.51 |  13.7M |  345 | condition not met: 1.5M     |
| 28 | Sceptrum            | BB    | yes   |  1.7M | D     |         0.61 |  19.9M |  281 |                             |
| 29 | Poseidon Industrial | CL    |       |  1.7M | D     |         0.66 |   5.4M |  253 | condition not met: 1.3M     |
| 30 | Musca Borealis      | CL    | yes   |  1.4M | D     |         0.77 |  15.2M |  187 |                             |
| 31 | Nebula              | CL    | yes   |  1.3M | D     |         0.73 |  11.4M |  184 |                             |
| 32 | Apollo Industrial   | DD    |       |  1.3M | D     |         1.05 |   4.8M |  126 | condition not met: 1.0M     |
| 33 | Pyxis               | DD    | yes   |  1.0M | D     |         0.85 |   6.6M |  113 |                             |
| 34 | Ophion              | DD    | yes   |  0.9M | D     |         0.87 |   6.2M |  109 |                             |
| 35 | Caelum              | DD    | yes   |  0.9M | D     |         0.84 |   5.5M |  109 |                             |
| 36 | Puck                | FF    | yes   |  0.8M | D     |         1.06 |   5.0M |   75 |                             |
| 37 | Desolate Nesoi      | FF    | yes   |  0.8M | D     |         0.88 |   3.6M |   87 |                             |
| 38 | Demeter             | FF    | yes   |  0.5M | D     |         0.71 |   3.1M |   72 |                             |

## As flagship

The fleet's gain from the ship's flagship skill when it leads the standard fleet.

| Ship                | Owned | Flagship skill | Note                                                                                                                          |
| ------------------- | ----- | -------------: | ----------------------------------------------------------------------------------------------------------------------------- |
| Shadow Nox          | yes   |         +18.2% |                                                                                                                               |
| Undead Zeus         | yes   |         +17.9% |                                                                                                                               |
| Labarum             |       |         +13.3% |                                                                                                                               |
| Lura                | yes   |         +11.3% |                                                                                                                               |
| Yz                  | yes   |          +7.5% |                                                                                                                               |
| Dzta'madr           | yes   |          +6.9% |                                                                                                                               |
| Puck                | yes   |          +6.3% |                                                                                                                               |
| Apollo Industrial   |       |          +6.1% |                                                                                                                               |
| Ares                |       |          +5.1% |                                                                                                                               |
| Pacificator         | yes   |          +4.7% |                                                                                                                               |
| Xin                 |       |          +4.2% |                                                                                                                               |
| Mycenae             | yes   |          +4.2% |                                                                                                                               |
| Honor               |       |          +4.2% |                                                                                                                               |
| Poseidon Industrial |       |          +4.1% |                                                                                                                               |
| Crescent            | yes   |          +4.0% |                                                                                                                               |
| Grim Eclipse        |       |          +3.7% |                                                                                                                               |
| Sceptrum            | yes   |          +3.6% |                                                                                                                               |
| Argo                | yes   |          +3.6% |                                                                                                                               |
| Antu'valu           | yes   |          +3.0% |                                                                                                                               |
| Pyxis               | yes   |          +2.7% |                                                                                                                               |
| Agony Hecate        | yes   |          +2.6% |                                                                                                                               |
| Nebula              | yes   |          +2.4% |                                                                                                                               |
| Ner                 |       |          +2.2% |                                                                                                                               |
| Demeter             | yes   |          +2.1% |                                                                                                                               |
| Desolate Nesoi      | yes   |          +1.9% |                                                                                                                               |
| Spectral Aether     |       |          +1.9% |                                                                                                                               |
| Flame Peak          |       |          +1.9% |                                                                                                                               |
| Tigris              | yes   |          +1.6% |                                                                                                                               |
| Troy                | yes   |          +1.6% |                                                                                                                               |
| Caelum              | yes   |          +1.5% |                                                                                                                               |
| Hunter              | yes   |          +1.5% |                                                                                                                               |
| Max                 |       |          +1.4% |                                                                                                                               |
| Athena              | yes   |          +1.3% |                                                                                                                               |
| Ophion              | yes   |          +1.3% |                                                                                                                               |
| Mechanical          | yes   |          +1.2% |                                                                                                                               |
| Fury Zelos          |       |          +0.0% | Transition Repeater (-30% fleet damage taken in FTL cooldown) only guards against an ambush after a jump: no value in a fight |
| Musca Borealis      | yes   |          +0.0% | FTL +12% only                                                                                                                 |
| Heimdall            |       |          +0.0% | no flagship skill                                                                                                             |

## Conditions

- Demeter: Safety Sanctuary +59% only while its shield holds (counted half)
- Poseidon Industrial: Cruiser Damage Matrix (+140% vs DD/BB) needs 3+ cruisers in the fleet
- Pacificator: Battleship Consolidation (+30% final damage to battleships) needs 3+ battleships alive
- Apollo Industrial: Battleship Cohort (+100% damage) needs 2+ destroyers in the fleet
- Dzta'madr: System Coordination needs 3+ cruisers; Protection Force: fleet takes -50% damage for the first 12 s, while Dzta'madr cannot attack
- Flame Peak: Dreadnought Synergy (+90% damage, +40% armor pen) needs 2+ dreadnoughts; Firepower Conversion counted at ~1,000 comprehensive rating
- Spectral Aether: Dread Protection (DD/CL armor +40%) needs 2+ dreadnoughts
- Ner: second Energy Amplification (+135% damage) needs 3+ battleships
- Xin: Battle Escalation (+39%) goes to the fleet's highest-strength ship, assumed Xin itself
- Heimdall: mothership: the two carried ships are an assumption (see carries)
- Grim Eclipse: Dominating Guidance (fleet missile damage +32%) needs 3+ battleships
