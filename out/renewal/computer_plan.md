# Computer plan

Against the line-up of out/plan.json. Weighted: the gain by Fleet 1 first (settings.json fleet_first: a lower fleet only counts where the fleets above it stay as they are), the score optimize uses. Steps that give their fleet (the highest-ranked one they change) less than 0.01% are left out (--min). From data/computers.json: 1 per enhancement, 1 per destroyed hull. Industrial hulls (Apollo-Indus) take other costs and are left out.

## Legendary computers

**Destroy** (spare hulls, then `python nsa.py destroy "<name>"`): Demeter Lv1, Demeter Lv30, Puck Lv1, Sceptrum Lv1 #1, Sceptrum Lv1 #2, Lura Lv1, Nebula Lv1 #1, Nebula Lv1 #2, Nebula Lv1 #4, Nebula Lv1 #5, Ophion Lv1 #2, Musca Borealis Lv1, Nebula Lv1 #6, Nebula Lv1 #7.

**Convert** (Production):

- 1 universal FF computer from 4 Demeter, 3 Puck

|  # | Ship                   | Where            | Enhancement                                   | With                                               | Alone     |
| -: | ---------------------- | ---------------- | --------------------------------------------- | -------------------------------------------------- | --------- |
|  1 | Dzta'madr              | Fleet 1 Front 3  | Enhance System Coordination skill, fleet part | universal legendary CL from stock                  | F1 +0.01% |
|  2 | Desolate Nesoi         | Fleet 2 Rear 1   | Enhance Weakness Assault skill                | universal legendary FF made from 4 Demeter, 3 Puck | F2 +1.70% |
|  3 | Sceptrum Lv34          | Fleet 3 Front 2  | Radar Precision                               | own computer (destroy Sceptrum Lv1 #1)             | F3 +1.23% |
|  4 | Sceptrum Lv34          | Fleet 3 Front 2  | Enhance Guidance System skill                 | own computer (destroy Sceptrum Lv1 #2)             | F3 +1.31% |
|  5 | Lura                   | Fleet 3 Flagship | Shield Refill                                 | own computer (destroy Lura Lv1)                    | F3 +0.08% |
|  6 | Honor                  | Fleet 4 Front 3  | Airtight Structure                            | own computer                                       | F4 +4.58% |
|  7 | Nebula Lv1 #3          | Fleet 4 Rear 1   | Airtight Structure                            | own computer                                       | F4 +1.29% |
|  8 | Nebula Lv1 #3          | Fleet 4 Rear 1   | Beam Directionality                           | own computer                                       | F4 +3.30% |
|  9 | Nebula Lv1 #3          | Fleet 4 Rear 1   | Shield Refill                                 | own computer (destroy Nebula Lv1 #1)               | F4 +1.02% |
| 10 | Nebula Lv1 #3          | Fleet 4 Rear 1   | Appendant Armor                               | own computer (destroy Nebula Lv1 #2)               | F4 +0.53% |
| 11 | Nebula Lv1 #3          | Fleet 4 Rear 1   | Enhance Tangible Layer skill                  | own computer (destroy Nebula Lv1 #4)               | F4 +0.17% |
| 12 | Nebula Lv1 #3          | Fleet 4 Rear 1   | Enhance Enhanced Firepower skill              | own computer (destroy Nebula Lv1 #5)               | F4 +2.43% |
| 13 | Tigris Lv30            | Fleet 5 Front 3  | Airtight Structure                            | own computer                                       | F5 +3.70% |
| 14 | Musca Borealis (spare) | Fleet 5 Main 1   | Airtight Structure                            | own computer                                       | F5 +1.46% |
| 15 | Musca Borealis (spare) | Fleet 5 Main 1   | Efficient Firepower                           | own computer                                       | F5 +2.14% |
| 16 | Ophion Lv1 #1          | Fleet 5 Rear 1   | Shield Refill                                 | own computer                                       | F5 +1.42% |
| 17 | Ophion Lv1 #1          | Fleet 5 Rear 1   | Efficient Firepower                           | own computer                                       | F5 +2.50% |
| 18 | Ophion Lv1 #1          | Fleet 5 Rear 1   | Radar Disruptor                               | own computer                                       | F5 +1.56% |
| 19 | Ophion Lv1 #1          | Fleet 5 Rear 1   | Enhance Guidance System skill                 | own computer (destroy Ophion Lv1 #2)               | F5 +1.43% |
| 20 | Musca Borealis (spare) | Fleet 5 Main 1   | Radar Disruptor                               | own computer                                       | F5 +1.11% |
| 21 | Musca Borealis (spare) | Fleet 5 Main 1   | Enhance Guidance System skill                 | own computer (destroy Musca Borealis Lv1)          | F5 +1.02% |
| 22 | Nebula Lv30            | Fleet 5 Main 2   | Appendant Armor                               | own computer (destroy Nebula Lv1 #6)               | F5 +0.45% |
| 23 | Nebula Lv30            | Fleet 5 Main 2   | Enhance Tangible Layer skill                  | own computer (destroy Nebula Lv1 #7)               | F5 +0.13% |

Left over: 1 Caelum.

## Epic chips

**Destroy** (spare hulls, then `python nsa.py destroy "<name>"`): Kaunuzoth Lv1 #1, Kaunuzoth Lv1 #2, Kaunuzoth Lv1 #3, Kaunuzoth Lv1 #4.

|  # | Ship      | Where           | Enhancement                      | With                                    | Alone     |
| -: | --------- | --------------- | -------------------------------- | --------------------------------------- | --------- |
| 24 | Kaunuzoth | Fleet 5 Front 1 | Radar Disruptor                  | own computer (destroy Kaunuzoth Lv1 #1) | F5 +1.74% |
| 25 | Kaunuzoth | Fleet 5 Front 1 | Promote Adjustable Fibre         | own computer (destroy Kaunuzoth Lv1 #2) | F5 +2.76% |
| 26 | Kaunuzoth | Fleet 5 Front 1 | Promote Radar Disruptor          | own computer (destroy Kaunuzoth Lv1 #3) | F5 +1.84% |
| 27 | Kaunuzoth | Fleet 5 Front 1 | Enhance Enhanced Firepower skill | own computer (destroy Kaunuzoth Lv1 #4) | F5 +1.53% |

Left over: 2 Chthonians, 10 Ctoggha, 10 Dogoda, 5 Dygra, 4 Krang, 13 Lam, 1 Leshy, 2 Vida; universal: 1 BB.

## All of it together

Weighted +0.02%; F1 +0.01%, F2 +1.70%, F3 +2.62%, F4 +13.58%, F5 +26.99%.

Once you have done some in the game, `python nsa.py apply-computers 1-2` (their numbers) or `all` writes them into data/ships.json and data/computers.json, and destroys the hulls they take.
