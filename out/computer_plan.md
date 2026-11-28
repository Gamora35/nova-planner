# Computer plan

Against the line-up of data/. Weighted: the gain by settings.json fleet_weights (F1 1, F2 0.13, F3 0.1, F4 0.014, F5 0.0006), the score optimize uses. Steps worth less than 0.01% weighted are left out (--min). From data/computers.json: 1 per enhancement, 1 per destroyed hull. Industrial hulls (Apollo-Indus) take other costs and are left out.

## Legendary computers

**Destroy** (spare hulls, then `python nsa.py destroy "<name>"`): none.

| # | Ship        | Where          | Enhancement                      | With                              | Weighted alone |
| : | ----------- | -------------- | -------------------------------- | --------------------------------- | -------------: |
| 1 | Troy        | Fleet 2 Main 1 | Missile Directionality           | universal legendary DD from stock |         +0.25% |
| 2 | Caelum Lv30 | Fleet 4 Rear 1 | Enhance Enhanced Firepower skill | own computer                      |         +0.04% |

Left over: 1 Caelum, 1 Ophion.

## Epic chips

**Destroy** (spare hulls, then `python nsa.py destroy "<name>"`): none.

| # | Ship | Where | Enhancement | With | Weighted alone |
| : | ---- | ----- | ----------- | ---- | -------------: |

Left over: 2 Chthonians, 10 Ctoggha, 10 Dogoda, 5 Dygra, 13 Lam, 1 Leshy, 2 Vida; universal: 1 BB.

## All of it together

Weighted +0.29%; F1 +0.00%, F2 +1.90%, F3 +0.00%, F4 +3.21%, F5 +0.00%.

Once you have done some in the game, `python nsa.py apply-computers 1-2` (their numbers) or `all` writes them into data/ships.json and data/computers.json, and destroys the hulls they take.
