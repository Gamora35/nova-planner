# Ship tables

Made by `python rank_ships.py` from data/reference_ships.json: every ship at Lv80, items Lv20, in a standard fleet (Crescent Front, Sceptrum Front, Argo Main, Troy Main, Mechanical Rear, Yz Rear, Athena Rear, Undead Zeus Flagship) against the opponent of data/calibration.json. Your hulls carry Lv20 score-125 items and so do the newer ships (items125 in reference_ships.json: their reference items with every non-125 piece swapped for its 125 counterpart).

Tank: extra fleet damage with the ship in the front row (it keeps the others alive while it holds). Damage: the same in the main or rear row. Soak: the opponent's raw damage the ship takes before it dies. Grades: A at 70% or more of the best in that column, B 50%, C 30%, D below. Leadership: the reference screen's figure (about 2x your hulls' now).

## Tanks (front row)

|  # | Ship                | Class | Owned | Value | Grade | Per 100 lead |   Soak | Lead | Note                        |
| -: | ------------------- | ----- | ----- | ----: | ----- | -----------: | -----: | ---: | --------------------------- |
|  1 | Crescent            | BB    | yes   |  4.6M | A     |         1.18 | 138.3M |  387 |                             |
|  2 | Max                 | DN    |       |  3.8M | A     |         1.00 |  79.5M |  379 |                             |
|  3 | Antu'valu           | BB    | yes   |  2.7M | B     |         0.74 | 139.4M |  371 |                             |
|  4 | Spectral Aether     | DN    |       |  2.5M | B     |         0.51 |  41.7M |  498 | condition not met: 1.8M     |
|  5 | Dzta'madr           | CL    | yes   |  2.4M | B     |         1.24 |  24.3M |  198 | condition not met: 2.1M     |
|  6 | Agony Hecate        | BB    | yes   |  2.4M | B     |         0.64 |  56.3M |  380 |                             |
|  7 | Ares                | BB    |       |  2.2M | C     |         0.73 |  32.3M |  307 |                             |
|  8 | Hunter              | BB    | yes   |  2.2M | C     |         0.75 |  67.6M |  287 |                             |
|  9 | Flame Peak          | DN    |       |  2.1M | C     |         0.40 |  19.6M |  534 | condition not met: 1.8M     |
| 10 | Xin                 | DN    |       |  2.0M | C     |         0.39 |  50.3M |  495 |                             |
| 11 | Mycenae             | BB    | yes   |  1.9M | C     |         0.51 |  20.2M |  365 |                             |
| 12 | Heimdall            | DN    |       |  1.7M | C     |         0.44 |  13.1M |  393 | without carried ships: 0.9M |
| 13 | Pacificator         | BB    | yes   |  1.6M | C     |         0.48 |  22.5M |  335 | condition not met: 1.3M     |
| 14 | Lura                | DN    | yes   |  1.4M | C     |         0.37 |  39.7M |  380 |                             |
| 15 | Yz                  | CL    | yes   |  1.2M | D     |         0.51 |  15.5M |  234 |                             |
| 16 | Mechanical          | CL    | yes   |  1.0M | D     |         0.53 |  26.5M |  185 |                             |
| 17 | Honor               | DN    |       |  0.9M | D     |         0.24 |  26.1M |  380 |                             |
| 18 | Labarum             | CL    |       |  0.8M | D     |         0.33 |  23.8M |  259 |                             |
| 19 | Tigris              | BB    | yes   |  0.8M | D     |         0.30 |  26.5M |  281 |                             |
| 20 | Grim Eclipse        | BB    |       |  0.8M | D     |         0.24 |  15.8M |  345 | condition not met: 0.6M     |
| 21 | Ner                 | BB    |       |  0.8M | D     |         0.23 |   9.7M |  361 | condition not met: 0.6M     |
| 22 | Troy                | DD    | yes   |  0.8M | D     |         0.63 |  12.7M |  127 |                             |
| 23 | Sceptrum            | BB    | yes   |  0.7M | D     |         0.26 |  21.9M |  281 |                             |
| 24 | Shadow Nox          | CL    | yes   |  0.7M | D     |         0.26 |  13.0M |  264 |                             |
| 25 | Musca Borealis      | CL    | yes   |  0.6M | D     |         0.34 |  19.1M |  187 |                             |
| 26 | Fury Zelos          | DD    |       |  0.6M | D     |         0.24 |   5.9M |  263 |                             |
| 27 | Undead Zeus         | CL    | yes   |  0.5M | D     |         0.25 |   9.9M |  198 |                             |
| 28 | Nebula              | CL    | yes   |  0.5M | D     |         0.27 |  13.1M |  184 |                             |
| 29 | Argo                | DD    | yes   |  0.5M | D     |         0.38 |   6.0M |  125 |                             |
| 30 | Athena              | CL    | yes   |  0.4M | D     |         0.20 |   5.0M |  187 |                             |
| 31 | Poseidon Industrial | CL    |       |  0.3M | D     |         0.14 |   5.8M |  253 | condition not met: 0.3M     |
| 32 | Apollo Industrial   | DD    |       |  0.3M | D     |         0.24 |   5.1M |  126 | condition not met: 0.3M     |
| 33 | Pyxis               | DD    | yes   |  0.2M | D     |         0.22 |   7.1M |  113 |                             |
| 34 | Ophion              | DD    | yes   |  0.2M | D     |         0.21 |   6.6M |  109 |                             |
| 35 | Caelum              | DD    | yes   |  0.2M | D     |         0.20 |   5.9M |  109 |                             |
| 36 | Desolate Nesoi      | FF    | yes   |  0.2M | D     |         0.21 |   3.8M |   87 |                             |
| 37 | Puck                | FF    | yes   |  0.2M | D     |         0.25 |   5.5M |   75 |                             |
| 38 | Demeter             | FF    | yes   |  0.1M | D     |         0.16 |   3.3M |   72 |                             |

## Damage dealers (main or rear row)

|  # | Ship                | Class | Owned | Value | Grade | Per 100 lead |   Soak | Lead | Note                        |
| -: | ------------------- | ----- | ----- | ----: | ----- | -----------: | -----: | ---: | --------------------------- |
|  1 | Heimdall            | DN    |       |  5.5M | A     |         1.41 |  13.1M |  393 | without carried ships: 2.5M |
|  2 | Ares                | BB    |       |  4.3M | A     |         1.40 |  32.3M |  307 |                             |
|  3 | Flame Peak          | DN    |       |  4.3M | A     |         0.80 |  19.6M |  534 | condition not met: 3.4M     |
|  4 | Mycenae             | BB    | yes   |  4.0M | A     |         1.11 |  20.2M |  365 |                             |
|  5 | Max                 | DN    |       |  4.0M | A     |         1.05 |  79.5M |  379 |                             |
|  6 | Spectral Aether     | DN    |       |  3.7M | A     |         0.75 |  41.7M |  498 | condition not met: 3.0M     |
|  7 | Dzta'madr           | CL    | yes   |  3.6M | A     |         1.82 |  24.3M |  198 | condition not met: 3.1M     |
|  8 | Agony Hecate        | BB    | yes   |  3.4M | A     |         0.89 |  56.3M |  380 |                             |
|  9 | Pacificator         | BB    | yes   |  3.2M | A     |         0.96 |  22.5M |  335 | condition not met: 2.6M     |
| 10 | Ner                 | BB    |       |  3.1M | A     |         0.87 |   9.7M |  361 | condition not met: 2.1M     |
| 11 | Fury Zelos          | DD    |       |  2.9M | B     |         1.12 |   5.9M |  263 |                             |
| 12 | Xin                 | DN    |       |  2.8M | B     |         0.57 |  50.3M |  495 |                             |
| 13 | Yz                  | CL    | yes   |  2.8M | B     |         1.18 |  15.5M |  234 |                             |
| 14 | Antu'valu           | BB    | yes   |  2.4M | B     |         0.64 | 139.4M |  371 |                             |
| 15 | Lura                | DN    | yes   |  2.4M | B     |         0.63 |  39.7M |  380 |                             |
| 16 | Hunter              | BB    | yes   |  2.3M | B     |         0.81 |  67.6M |  287 |                             |
| 17 | Crescent            | BB    | yes   |  2.3M | B     |         0.60 | 138.3M |  387 |                             |
| 18 | Troy                | DD    | yes   |  2.1M | C     |         1.66 |  12.7M |  127 |                             |
| 19 | Argo                | DD    | yes   |  2.1M | C     |         1.67 |   6.0M |  125 |                             |
| 20 | Undead Zeus         | CL    | yes   |  2.0M | C     |         0.99 |   9.9M |  198 |                             |
| 21 | Shadow Nox          | CL    | yes   |  1.8M | C     |         0.68 |  13.0M |  264 |                             |
| 22 | Honor               | DN    |       |  1.8M | C     |         0.47 |  26.1M |  380 |                             |
| 23 | Grim Eclipse        | BB    |       |  1.7M | C     |         0.50 |  15.8M |  345 | condition not met: 1.5M     |
| 24 | Mechanical          | CL    | yes   |  1.7M | C     |         0.93 |  26.5M |  185 |                             |
| 25 | Labarum             | CL    |       |  1.7M | C     |         0.66 |  23.8M |  259 |                             |
| 26 | Tigris              | BB    | yes   |  1.6M | C     |         0.58 |  26.5M |  281 |                             |
| 27 | Athena              | CL    | yes   |  1.6M | C     |         0.86 |   5.0M |  187 |                             |
| 28 | Sceptrum            | BB    | yes   |  1.5M | C     |         0.55 |  21.9M |  281 |                             |
| 29 | Musca Borealis      | CL    | yes   |  1.4M | C     |         0.77 |  19.1M |  187 |                             |
| 30 | Poseidon Industrial | CL    |       |  1.3M | C     |         0.53 |   5.8M |  253 | condition not met: 1.2M     |
| 31 | Nebula              | CL    | yes   |  1.3M | C     |         0.72 |  13.1M |  184 |                             |
| 32 | Apollo Industrial   | DD    |       |  1.1M | D     |         0.90 |   5.1M |  126 | condition not met: 1.0M     |
| 33 | Pyxis               | DD    | yes   |  1.0M | D     |         0.85 |   7.1M |  113 |                             |
| 34 | Ophion              | DD    | yes   |  0.9M | D     |         0.86 |   6.6M |  109 |                             |
| 35 | Caelum              | DD    | yes   |  0.9M | D     |         0.85 |   5.9M |  109 |                             |
| 36 | Puck                | FF    | yes   |  0.8M | D     |         1.08 |   5.5M |   75 |                             |
| 37 | Desolate Nesoi      | FF    | yes   |  0.8M | D     |         0.87 |   3.8M |   87 |                             |
| 38 | Demeter             | FF    | yes   |  0.5M | D     |         0.70 |   3.3M |   72 |                             |

## As flagship

The fleet's gain from the ship's flagship skill when it leads the standard fleet.

| Ship                | Owned | Flagship skill | Note                                                                                                                          |
| ------------------- | ----- | -------------: | ----------------------------------------------------------------------------------------------------------------------------- |
| Shadow Nox          | yes   |         +20.3% |                                                                                                                               |
| Undead Zeus         | yes   |         +17.8% |                                                                                                                               |
| Labarum             |       |         +13.2% |                                                                                                                               |
| Lura                | yes   |          +8.3% |                                                                                                                               |
| Yz                  | yes   |          +8.0% |                                                                                                                               |
| Dzta'madr           | yes   |          +6.6% |                                                                                                                               |
| Puck                | yes   |          +5.4% |                                                                                                                               |
| Apollo Industrial   |       |          +5.2% |                                                                                                                               |
| Ares                |       |          +5.1% |                                                                                                                               |
| Pacificator         | yes   |          +4.6% |                                                                                                                               |
| Mycenae             | yes   |          +4.6% |                                                                                                                               |
| Honor               |       |          +4.6% |                                                                                                                               |
| Xin                 |       |          +4.3% |                                                                                                                               |
| Poseidon Industrial |       |          +4.2% |                                                                                                                               |
| Crescent            | yes   |          +4.0% |                                                                                                                               |
| Grim Eclipse        |       |          +3.8% |                                                                                                                               |
| Sceptrum            | yes   |          +3.7% |                                                                                                                               |
| Argo                | yes   |          +3.3% |                                                                                                                               |
| Agony Hecate        | yes   |          +2.8% |                                                                                                                               |
| Pyxis               | yes   |          +2.8% |                                                                                                                               |
| Antu'valu           | yes   |          +2.8% |                                                                                                                               |
| Nebula              | yes   |          +2.4% |                                                                                                                               |
| Ner                 |       |          +2.2% |                                                                                                                               |
| Demeter             | yes   |          +1.9% |                                                                                                                               |
| Flame Peak          |       |          +1.9% |                                                                                                                               |
| Tigris              | yes   |          +1.8% |                                                                                                                               |
| Spectral Aether     |       |          +1.7% |                                                                                                                               |
| Desolate Nesoi      | yes   |          +1.7% |                                                                                                                               |
| Troy                | yes   |          +1.6% |                                                                                                                               |
| Ophion              | yes   |          +1.6% |                                                                                                                               |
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
