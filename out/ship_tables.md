# Ship tables

Made by `python rank_ships.py` from data/reference_ships.json: every ship at Lv80, items Lv20, in a standard fleet (Crescent Front, Sceptrum Front, Argo Main, Troy Main, Mechanical Rear, Yz Rear, Athena Rear, Undead Zeus Flagship) against the opponent of data/calibration.json. Your hulls carry Lv20 score-125 items and so do the newer ships (items125 in reference_ships.json: their reference items with every non-125 piece swapped for its 125 counterpart).

Tank: extra fleet damage with the ship in the front row (it keeps the others alive while it holds). Damage: the same in the main or rear row. Soak: the opponent's raw damage the ship takes before it dies. Grades: A at 70% or more of the best in that column, B 50%, C 30%, D below. Leadership: the reference screen's figure (about 2x your hulls' now).

## Tanks (front row)

|  # | Ship                | Class | Owned | Value | Grade | Per 100 lead |   Soak | Lead | Note                        |
| -: | ------------------- | ----- | ----- | ----: | ----- | -----------: | -----: | ---: | --------------------------- |
|  1 | Crescent            | BB    | yes   | 10.8M | A     |         2.80 | 119.3M |  387 |                             |
|  2 | Max                 | DN    |       |  9.3M | A     |         2.46 |  69.3M |  379 |                             |
|  3 | Antu'valu           | BB    | yes   |  6.4M | B     |         1.74 | 130.3M |  371 |                             |
|  4 | Spectral Aether     | DN    |       |  6.3M | B     |         1.27 |  39.3M |  498 | condition not met: 4.5M     |
|  5 | Agony Hecate        | BB    | yes   |  5.7M | B     |         1.50 |  50.5M |  380 |                             |
|  6 | Xin                 | DN    |       |  5.1M | C     |         1.03 |  49.6M |  495 |                             |
|  7 | Flame Peak          | DN    |       |  5.1M | C     |         0.96 |  17.7M |  534 | condition not met: 4.4M     |
|  8 | Hunter              | BB    | yes   |  5.1M | C     |         1.78 |  58.8M |  287 |                             |
|  9 | Dzta'madr           | CL    | yes   |  5.0M | C     |         2.51 |  21.3M |  198 | condition not met: 4.2M     |
| 10 | Ares                | BB    |       |  4.8M | C     |         1.56 |  25.7M |  307 |                             |
| 11 | Pacificator         | BB    | yes   |  4.5M | C     |         1.34 |  23.7M |  335 | condition not met: 3.6M     |
| 12 | Mycenae             | BB    | yes   |  4.2M | C     |         1.16 |  17.0M |  365 |                             |
| 13 | Heimdall            | DN    |       |  4.2M | C     |         1.06 |  11.9M |  393 | without carried ships: 2.2M |
| 14 | Lura                | DN    | yes   |  3.6M | C     |         0.96 |  37.7M |  380 |                             |
| 15 | Yz                  | CL    | yes   |  2.9M | D     |         1.22 |  14.0M |  234 |                             |
| 16 | Mechanical          | CL    | yes   |  2.4M | D     |         1.31 |  24.0M |  185 |                             |
| 17 | Honor               | DN    |       |  2.1M | D     |         0.55 |  22.5M |  380 |                             |
| 18 | Labarum             | CL    |       |  2.0M | D     |         0.79 |  22.5M |  259 |                             |
| 19 | Troy                | DD    | yes   |  2.0M | D     |         1.58 |  12.0M |  127 |                             |
| 20 | Tigris              | BB    | yes   |  1.9M | D     |         0.69 |  22.9M |  281 |                             |
| 21 | Ner                 | BB    |       |  1.9M | D     |         0.52 |   8.1M |  361 | condition not met: 1.4M     |
| 22 | Sceptrum            | BB    | yes   |  1.8M | D     |         0.64 |  20.2M |  281 |                             |
| 23 | Grim Eclipse        | BB    |       |  1.8M | D     |         0.52 |  13.1M |  345 | condition not met: 1.3M     |
| 24 | Shadow Nox          | CL    | yes   |  1.7M | D     |         0.63 |  11.8M |  264 |                             |
| 25 | Fury Zelos          | DD    |       |  1.5M | D     |         0.57 |   5.6M |  263 |                             |
| 26 | Musca Borealis      | CL    | yes   |  1.4M | D     |         0.76 |  15.8M |  187 |                             |
| 27 | Undead Zeus         | CL    | yes   |  1.2M | D     |         0.61 |   8.8M |  198 |                             |
| 28 | Nebula              | CL    | yes   |  1.2M | D     |         0.64 |  11.4M |  184 |                             |
| 29 | Argo                | DD    | yes   |  1.1M | D     |         0.91 |   5.4M |  125 |                             |
| 30 | Athena              | CL    | yes   |  0.9M | D     |         0.50 |   4.6M |  187 |                             |
| 31 | Poseidon Industrial | CL    |       |  0.8M | D     |         0.33 |   5.4M |  253 | condition not met: 0.7M     |
| 32 | Apollo Industrial   | DD    |       |  0.8M | D     |         0.60 |   4.8M |  126 | condition not met: 0.7M     |
| 33 | Pyxis               | DD    | yes   |  0.6M | D     |         0.53 |   6.5M |  113 |                             |
| 34 | Ophion              | DD    | yes   |  0.6M | D     |         0.53 |   6.1M |  109 |                             |
| 35 | Caelum              | DD    | yes   |  0.5M | D     |         0.49 |   5.4M |  109 |                             |
| 36 | Desolate Nesoi      | FF    | yes   |  0.4M | D     |         0.51 |   3.6M |   87 |                             |
| 37 | Puck                | FF    | yes   |  0.4M | D     |         0.57 |   4.8M |   75 |                             |
| 38 | Demeter             | FF    | yes   |  0.3M | D     |         0.40 |   3.1M |   72 |                             |

## Damage dealers (main or rear row)

|  # | Ship                | Class | Owned | Value | Grade | Per 100 lead |   Soak | Lead | Note                        |
| -: | ------------------- | ----- | ----- | ----: | ----- | -----------: | -----: | ---: | --------------------------- |
|  1 | Heimdall            | DN    |       | 13.2M | A     |         3.36 |  11.9M |  393 | without carried ships: 5.9M |
|  2 | Flame Peak          | DN    |       |  9.9M | A     |         1.86 |  17.7M |  534 | condition not met: 8.3M     |
|  3 | Mycenae             | BB    | yes   |  9.6M | A     |         2.62 |  17.0M |  365 |                             |
|  4 | Max                 | DN    |       |  9.6M | A     |         2.52 |  69.3M |  379 |                             |
|  5 | Ares                | BB    |       |  9.5M | A     |         3.09 |  25.7M |  307 |                             |
|  6 | Spectral Aether     | DN    |       |  9.1M | A     |         1.83 |  39.3M |  498 | condition not met: 7.3M     |
|  7 | Pacificator         | BB    | yes   |  8.8M | A     |         2.62 |  23.7M |  335 | condition not met: 7.1M     |
|  8 | Dzta'madr           | CL    | yes   |  7.8M | A     |         3.94 |  21.3M |  198 | condition not met: 6.7M     |
|  9 | Agony Hecate        | BB    | yes   |  7.7M | A     |         2.03 |  50.5M |  380 |                             |
| 10 | Ner                 | BB    |       |  7.6M | A     |         2.10 |   8.1M |  361 | condition not met: 5.0M     |
| 11 | Fury Zelos          | DD    |       |  7.0M | A     |         2.66 |   5.6M |  263 |                             |
| 12 | Xin                 | DN    |       |  6.8M | B     |         1.37 |  49.6M |  495 |                             |
| 13 | Yz                  | CL    | yes   |  6.6M | B     |         2.84 |  14.0M |  234 |                             |
| 14 | Lura                | DN    | yes   |  5.9M | B     |         1.56 |  37.7M |  380 |                             |
| 15 | Hunter              | BB    | yes   |  5.6M | B     |         1.95 |  58.8M |  287 |                             |
| 16 | Crescent            | BB    | yes   |  5.5M | B     |         1.41 | 119.3M |  387 |                             |
| 17 | Antu'valu           | BB    | yes   |  5.4M | B     |         1.45 | 130.3M |  371 |                             |
| 18 | Troy                | DD    | yes   |  5.0M | B     |         3.94 |  12.0M |  127 |                             |
| 19 | Argo                | DD    | yes   |  5.0M | B     |         3.98 |   5.4M |  125 |                             |
| 20 | Undead Zeus         | CL    | yes   |  4.8M | C     |         2.41 |   8.8M |  198 |                             |
| 21 | Shadow Nox          | CL    | yes   |  4.3M | C     |         1.61 |  11.8M |  264 |                             |
| 22 | Mechanical          | CL    | yes   |  4.2M | C     |         2.26 |  24.0M |  185 |                             |
| 23 | Honor               | DN    |       |  4.1M | C     |         1.08 |  22.5M |  380 |                             |
| 24 | Labarum             | CL    |       |  4.0M | C     |         1.56 |  22.5M |  259 |                             |
| 25 | Grim Eclipse        | BB    |       |  4.0M | C     |         1.15 |  13.1M |  345 | condition not met: 3.4M     |
| 26 | Athena              | CL    | yes   |  3.8M | C     |         2.04 |   4.6M |  187 |                             |
| 27 | Tigris              | BB    | yes   |  3.8M | C     |         1.35 |  22.9M |  281 |                             |
| 28 | Sceptrum            | BB    | yes   |  3.8M | C     |         1.34 |  20.2M |  281 |                             |
| 29 | Musca Borealis      | CL    | yes   |  3.3M | C     |         1.78 |  15.8M |  187 |                             |
| 30 | Poseidon Industrial | CL    |       |  3.2M | C     |         1.28 |   5.4M |  253 | condition not met: 2.9M     |
| 31 | Nebula              | CL    | yes   |  3.2M | C     |         1.72 |  11.4M |  184 |                             |
| 32 | Apollo Industrial   | DD    |       |  2.8M | D     |         2.24 |   4.8M |  126 | condition not met: 2.6M     |
| 33 | Pyxis               | DD    | yes   |  2.3M | D     |         2.03 |   6.5M |  113 |                             |
| 34 | Ophion              | DD    | yes   |  2.3M | D     |         2.09 |   6.1M |  109 |                             |
| 35 | Caelum              | DD    | yes   |  2.2M | D     |         2.06 |   5.4M |  109 |                             |
| 36 | Puck                | FF    | yes   |  1.9M | D     |         2.49 |   4.8M |   75 |                             |
| 37 | Desolate Nesoi      | FF    | yes   |  1.8M | D     |         2.08 |   3.6M |   87 |                             |
| 38 | Demeter             | FF    | yes   |  1.3M | D     |         1.75 |   3.1M |   72 |                             |

## As flagship

The fleet's gain from the ship's flagship skill when it leads the standard fleet.

| Ship                | Owned | Flagship skill | Note                                                                                                                          |
| ------------------- | ----- | -------------: | ----------------------------------------------------------------------------------------------------------------------------- |
| Shadow Nox          | yes   |         +20.4% |                                                                                                                               |
| Undead Zeus         | yes   |         +17.9% |                                                                                                                               |
| Labarum             |       |         +13.3% |                                                                                                                               |
| Lura                | yes   |         +10.9% |                                                                                                                               |
| Yz                  | yes   |          +8.0% |                                                                                                                               |
| Dzta'madr           | yes   |          +6.5% |                                                                                                                               |
| Puck                | yes   |          +5.3% |                                                                                                                               |
| Apollo Industrial   |       |          +5.3% |                                                                                                                               |
| Ares                |       |          +5.0% |                                                                                                                               |
| Mycenae             | yes   |          +4.6% |                                                                                                                               |
| Honor               |       |          +4.6% |                                                                                                                               |
| Pacificator         | yes   |          +4.6% |                                                                                                                               |
| Xin                 |       |          +4.3% |                                                                                                                               |
| Poseidon Industrial |       |          +4.3% |                                                                                                                               |
| Crescent            | yes   |          +4.0% |                                                                                                                               |
| Grim Eclipse        |       |          +3.8% |                                                                                                                               |
| Sceptrum            | yes   |          +3.7% |                                                                                                                               |
| Argo                | yes   |          +3.3% |                                                                                                                               |
| Agony Hecate        | yes   |          +3.3% |                                                                                                                               |
| Pyxis               | yes   |          +2.8% |                                                                                                                               |
| Antu'valu           | yes   |          +2.8% |                                                                                                                               |
| Nebula              | yes   |          +2.4% |                                                                                                                               |
| Ner                 |       |          +2.2% |                                                                                                                               |
| Demeter             | yes   |          +1.9% |                                                                                                                               |
| Tigris              | yes   |          +1.9% |                                                                                                                               |
| Flame Peak          |       |          +1.9% |                                                                                                                               |
| Desolate Nesoi      | yes   |          +1.8% |                                                                                                                               |
| Spectral Aether     |       |          +1.7% |                                                                                                                               |
| Ophion              | yes   |          +1.6% |                                                                                                                               |
| Troy                | yes   |          +1.6% |                                                                                                                               |
| Hunter              | yes   |          +1.5% |                                                                                                                               |
| Max                 |       |          +1.5% |                                                                                                                               |
| Caelum              | yes   |          +1.3% |                                                                                                                               |
| Athena              | yes   |          +1.3% |                                                                                                                               |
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
