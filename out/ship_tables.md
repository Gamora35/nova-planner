# Ship tables

Made by `python rank_ships.py` from data/reference_ships.json: every ship at Lv80, items Lv20, in a standard fleet (Crescent Front, Sceptrum Front, Argo Main, Troy Main, Mechanical Rear, Yz Rear, Athena Rear, Undead Zeus Flagship) against the opponent of data/calibration.json. Your hulls carry Lv20 score-125 items and so do the newer ships (items125 in reference_ships.json: their reference items with every non-125 piece swapped for its 125 counterpart).

Tank: extra fleet damage with the ship in the front row (it keeps the others alive while it holds). Damage: the same in the main or rear row. Soak: the opponent's raw damage the ship takes before it dies. Grades: A at 70% or more of the best in that column, B 50%, C 30%, D below. Leadership: the reference screen's figure (about 2x your hulls' now).

## Tanks (front row)

|  # | Ship                | Class | Owned | Value | Grade | Per 100 lead |   Soak | Lead | Note                        |
| -: | ------------------- | ----- | ----- | ----: | ----- | -----------: | -----: | ---: | --------------------------- |
|  1 | Crescent            | BB    | yes   |  4.3M | A     |         1.10 | 138.3M |  387 |                             |
|  2 | Max                 | DN    |       |  3.1M | A     |         0.83 |  79.5M |  379 |                             |
|  3 | Spectral Aether     | DN    |       |  2.6M | B     |         0.51 |  41.7M |  498 | condition not met: 1.6M     |
|  4 | Dzta'madr           | CL    | yes   |  2.4M | B     |         1.23 |  24.3M |  198 | condition not met: 2.1M     |
|  5 | Flame Peak          | DN    |       |  2.3M | B     |         0.44 |  19.6M |  534 | condition not met: 1.9M     |
|  6 | Ares                | BB    |       |  2.2M | B     |         0.72 |  32.3M |  307 |                             |
|  7 | Pacificator         | BB    | yes   |  2.1M | C     |         0.63 |  32.6M |  335 | condition not met: 1.6M     |
|  8 | Agony Hecate        | BB    | yes   |  2.1M | C     |         0.55 |  56.3M |  380 |                             |
|  9 | Mycenae             | BB    | yes   |  2.0M | C     |         0.56 |  20.2M |  365 |                             |
| 10 | Antu'valu           | BB    | yes   |  2.0M | C     |         0.54 | 139.4M |  371 |                             |
| 11 | Heimdall            | DN    |       |  1.8M | C     |         0.47 |  13.1M |  393 | without carried ships: 1.0M |
| 12 | Xin                 | DN    |       |  1.7M | C     |         0.34 |  50.3M |  495 |                             |
| 13 | Hunter              | BB    | yes   |  1.5M | C     |         0.52 |  67.6M |  287 |                             |
| 14 | Yz                  | CL    | yes   |  1.3M | C     |         0.56 |  15.5M |  234 |                             |
| 15 | Lura                | DN    | yes   |  1.2M | D     |         0.32 |  39.7M |  380 |                             |
| 16 | Mechanical          | CL    | yes   |  0.9M | D     |         0.50 |  26.5M |  185 |                             |
| 17 | Ner                 | BB    |       |  0.9M | D     |         0.25 |   9.7M |  361 | condition not met: 0.7M     |
| 18 | Grim Eclipse        | BB    |       |  0.9M | D     |         0.26 |  15.8M |  345 | condition not met: 0.7M     |
| 19 | Troy                | DD    | yes   |  0.9M | D     |         0.69 |  12.7M |  127 |                             |
| 20 | Honor               | DN    |       |  0.9M | D     |         0.23 |  26.1M |  380 |                             |
| 21 | Labarum             | CL    |       |  0.8M | D     |         0.32 |  23.8M |  259 |                             |
| 22 | Tigris              | BB    | yes   |  0.8M | D     |         0.28 |  26.5M |  281 |                             |
| 23 | Shadow Nox          | CL    | yes   |  0.8M | D     |         0.29 |  13.0M |  264 |                             |
| 24 | Fury Zelos          | DD    |       |  0.7M | D     |         0.26 |   5.9M |  263 |                             |
| 25 | Musca Borealis      | CL    | yes   |  0.7M | D     |         0.36 |  19.1M |  187 |                             |
| 26 | Sceptrum            | BB    | yes   |  0.7M | D     |         0.24 |  21.9M |  281 |                             |
| 27 | Undead Zeus         | CL    | yes   |  0.6M | D     |         0.28 |   9.9M |  198 |                             |
| 28 | Nebula              | CL    | yes   |  0.5M | D     |         0.29 |  13.1M |  184 |                             |
| 29 | Argo                | DD    | yes   |  0.5M | D     |         0.42 |   6.0M |  125 |                             |
| 30 | Athena              | CL    | yes   |  0.4M | D     |         0.23 |   5.0M |  187 |                             |
| 31 | Poseidon Industrial | CL    |       |  0.4M | D     |         0.15 |   5.8M |  253 | condition not met: 0.3M     |
| 32 | Apollo Industrial   | DD    |       |  0.3M | D     |         0.27 |   5.1M |  126 | condition not met: 0.3M     |
| 33 | Pyxis               | DD    | yes   |  0.3M | D     |         0.24 |   7.1M |  113 |                             |
| 34 | Ophion              | DD    | yes   |  0.3M | D     |         0.23 |   6.6M |  109 |                             |
| 35 | Caelum              | DD    | yes   |  0.2M | D     |         0.22 |   5.9M |  109 |                             |
| 36 | Desolate Nesoi      | FF    | yes   |  0.2M | D     |         0.24 |   3.8M |   87 |                             |
| 37 | Puck                | FF    | yes   |  0.2M | D     |         0.27 |   5.5M |   75 |                             |
| 38 | Demeter             | FF    | yes   |  0.1M | D     |         0.17 |   3.3M |   72 |                             |

## Damage dealers (main or rear row)

|  # | Ship                | Class | Owned | Value | Grade | Per 100 lead |   Soak | Lead | Note                        |
| -: | ------------------- | ----- | ----- | ----: | ----- | -----------: | -----: | ---: | --------------------------- |
|  1 | Heimdall            | DN    |       |  5.1M | A     |         1.29 |  13.1M |  393 | without carried ships: 2.6M |
|  2 | Max                 | DN    |       |  4.4M | A     |         1.15 |  79.5M |  379 |                             |
|  3 | Flame Peak          | DN    |       |  4.4M | A     |         0.82 |  19.6M |  534 | condition not met: 3.2M     |
|  4 | Mycenae             | BB    | yes   |  4.2M | A     |         1.15 |  20.2M |  365 |                             |
|  5 | Ares                | BB    |       |  3.9M | A     |         1.27 |  32.3M |  307 |                             |
|  6 | Spectral Aether     | DN    |       |  3.8M | A     |         0.76 |  41.7M |  498 | condition not met: 3.1M     |
|  7 | Pacificator         | BB    | yes   |  3.7M | A     |         1.11 |  32.6M |  335 | condition not met: 3.0M     |
|  8 | Agony Hecate        | BB    | yes   |  3.7M | A     |         0.96 |  56.3M |  380 |                             |
|  9 | Dzta'madr           | CL    | yes   |  3.4M | A     |         1.72 |  24.3M |  198 | condition not met: 3.0M     |
| 10 | Ner                 | BB    |       |  3.3M | A     |         0.91 |   9.7M |  361 | condition not met: 2.2M     |
| 11 | Xin                 | DN    |       |  3.1M | A     |         0.62 |  50.3M |  495 |                             |
| 12 | Fury Zelos          | DD    |       |  2.9M | B     |         1.09 |   5.9M |  263 |                             |
| 13 | Yz                  | CL    | yes   |  2.8M | B     |         1.20 |  15.5M |  234 |                             |
| 14 | Antu'valu           | BB    | yes   |  2.7M | B     |         0.73 | 139.4M |  371 |                             |
| 15 | Hunter              | BB    | yes   |  2.6M | B     |         0.90 |  67.6M |  287 |                             |
| 16 | Crescent            | BB    | yes   |  2.6M | B     |         0.67 | 138.3M |  387 |                             |
| 17 | Lura                | DN    | yes   |  2.4M | B     |         0.64 |  39.7M |  380 |                             |
| 18 | Troy                | DD    | yes   |  2.2M | C     |         1.71 |  12.7M |  127 |                             |
| 19 | Undead Zeus         | CL    | yes   |  2.1M | C     |         1.05 |   9.9M |  198 |                             |
| 20 | Argo                | DD    | yes   |  2.0M | C     |         1.63 |   6.0M |  125 |                             |
| 21 | Honor               | DN    |       |  1.7M | C     |         0.45 |  26.1M |  380 |                             |
| 22 | Mechanical          | CL    | yes   |  1.7M | C     |         0.92 |  26.5M |  185 |                             |
| 23 | Shadow Nox          | CL    | yes   |  1.7M | C     |         0.64 |  13.0M |  264 |                             |
| 24 | Labarum             | CL    |       |  1.7M | C     |         0.65 |  23.8M |  259 |                             |
| 25 | Grim Eclipse        | BB    |       |  1.6M | C     |         0.47 |  15.8M |  345 | condition not met: 1.4M     |
| 26 | Tigris              | BB    | yes   |  1.6M | C     |         0.57 |  26.5M |  281 |                             |
| 27 | Athena              | CL    | yes   |  1.6M | C     |         0.84 |   5.0M |  187 |                             |
| 28 | Sceptrum            | BB    | yes   |  1.5M | C     |         0.54 |  21.9M |  281 |                             |
| 29 | Musca Borealis      | CL    | yes   |  1.4M | C     |         0.75 |  19.1M |  187 |                             |
| 30 | Poseidon Industrial | CL    |       |  1.3M | D     |         0.51 |   5.8M |  253 | condition not met: 1.0M     |
| 31 | Nebula              | CL    | yes   |  1.2M | D     |         0.67 |  13.1M |  184 |                             |
| 32 | Apollo Industrial   | DD    |       |  1.0M | D     |         0.80 |   5.1M |  126 | condition not met: 0.9M     |
| 33 | Pyxis               | DD    | yes   |  0.9M | D     |         0.78 |   7.1M |  113 |                             |
| 34 | Ophion              | DD    | yes   |  0.9M | D     |         0.78 |   6.6M |  109 |                             |
| 35 | Caelum              | DD    | yes   |  0.8M | D     |         0.77 |   5.9M |  109 |                             |
| 36 | Puck                | FF    | yes   |  0.7M | D     |         0.98 |   5.5M |   75 |                             |
| 37 | Desolate Nesoi      | FF    | yes   |  0.7M | D     |         0.76 |   3.8M |   87 |                             |
| 38 | Demeter             | FF    | yes   |  0.5M | D     |         0.63 |   3.3M |   72 |                             |

## As flagship

The fleet's gain from the ship's flagship skill when it leads the standard fleet.

| Ship                | Owned | Flagship skill | Note                                                                                                                          |
| ------------------- | ----- | -------------: | ----------------------------------------------------------------------------------------------------------------------------- |
| Shadow Nox          | yes   |         +18.4% |                                                                                                                               |
| Undead Zeus         | yes   |         +17.6% |                                                                                                                               |
| Labarum             |       |         +13.3% |                                                                                                                               |
| Lura                | yes   |          +8.6% |                                                                                                                               |
| Yz                  | yes   |          +7.5% |                                                                                                                               |
| Dzta'madr           | yes   |          +6.8% |                                                                                                                               |
| Ares                |       |          +5.2% |                                                                                                                               |
| Puck                | yes   |          +5.0% |                                                                                                                               |
| Apollo Industrial   |       |          +4.9% |                                                                                                                               |
| Pacificator         | yes   |          +4.8% |                                                                                                                               |
| Xin                 |       |          +4.2% |                                                                                                                               |
| Mycenae             | yes   |          +4.2% |                                                                                                                               |
| Honor               |       |          +4.2% |                                                                                                                               |
| Crescent            | yes   |          +4.0% |                                                                                                                               |
| Poseidon Industrial |       |          +3.8% |                                                                                                                               |
| Grim Eclipse        |       |          +3.7% |                                                                                                                               |
| Sceptrum            | yes   |          +3.7% |                                                                                                                               |
| Argo                | yes   |          +3.0% |                                                                                                                               |
| Antu'valu           | yes   |          +2.9% |                                                                                                                               |
| Pyxis               | yes   |          +2.6% |                                                                                                                               |
| Agony Hecate        | yes   |          +2.5% |                                                                                                                               |
| Nebula              | yes   |          +2.4% |                                                                                                                               |
| Ner                 |       |          +2.2% |                                                                                                                               |
| Flame Peak          |       |          +1.9% |                                                                                                                               |
| Spectral Aether     |       |          +1.8% |                                                                                                                               |
| Tigris              | yes   |          +1.7% |                                                                                                                               |
| Demeter             | yes   |          +1.7% |                                                                                                                               |
| Troy                | yes   |          +1.6% |                                                                                                                               |
| Hunter              | yes   |          +1.5% |                                                                                                                               |
| Desolate Nesoi      | yes   |          +1.5% |                                                                                                                               |
| Max                 |       |          +1.4% |                                                                                                                               |
| Ophion              | yes   |          +1.3% |                                                                                                                               |
| Caelum              | yes   |          +1.3% |                                                                                                                               |
| Mechanical          | yes   |          +1.2% |                                                                                                                               |
| Athena              | yes   |          +1.1% |                                                                                                                               |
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
