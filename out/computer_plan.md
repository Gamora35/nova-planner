# Computer plan

Against the line-up of data/. Weighted: the gain by Fleet 1 first (settings.json fleet_first: a lower fleet only counts where the fleets above it stay as they are), the score optimize uses. Steps that give their fleet (the highest-ranked one they change) less than 0.01% are left out (--min). From data/computers.json: 1 per enhancement, 1 per destroyed hull. Industrial hulls (Apollo-Indus) take other costs and are left out.

## Legendary computers

**Destroy** (spare hulls, then `python nsa.py destroy "<name>"`): none.

| # | Ship        | Where            | Enhancement                 | With                              | Alone     |
| : | ----------- | ---------------- | --------------------------- | --------------------------------- | --------- |
| 1 | Undead Zeus | Fleet 1 Flagship | Enhance Synced Volley skill | universal legendary CL from stock | F1 +3.84% |
| 2 | Crescent    | Fleet 1 Front 1  | Defense Optimization        | universal legendary BB from stock | F1 +1.06% |
| 3 | Hunter      | Fleet 1 Front 2  | Standard Interference       | own computer                      | F1 +0.56% |
| 4 | Mycenae     | Fleet 1 Front 3  | Airtight Structure          | universal legendary BB from stock | F1 +0.41% |
| 5 | Mechanical  | Fleet 1 Rear 2   | Appendant Armor             | universal legendary CL from stock | F1 +0.04% |

Left over: 1 Caelum, 1 Ophion.

## Epic chips

**Destroy** (spare hulls, then `python nsa.py destroy "<name>"`): none.

| # | Ship | Where | Enhancement | With | Alone |
| : | ---- | ----- | ----------- | ---- | ----- |

Left over: 2 Chthonians, 10 Ctoggha, 10 Dogoda, 5 Dygra, 13 Lam, 1 Leshy, 2 Vida; universal: 1 BB.

## All of it together

Weighted +5.95%; F1 +5.95%, F2 +0.00%, F3 +0.00%, F4 +0.00%, F5 +0.00%.

Once you have done some in the game, `python nsa.py apply-computers 1-2` (their numbers) or `all` writes them into data/ships.json and data/computers.json, and destroys the hulls they take.
