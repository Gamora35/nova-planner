# Computer plan

Against the line-up of data/. Weighted: the gain by Fleet 1 first (settings.json fleet_first: a lower fleet only counts where the fleets above it stay as they are), the score optimize uses. Steps that give their fleet (the highest-ranked one they change) less than 0.01% are left out (--min). From data/computers.json: 1 per enhancement, 1 per destroyed hull. Industrial hulls (Apollo-Indus) take other costs and are left out.

## Legendary computers

**Destroy** (spare hulls, then `python nsa.py destroy "<name>"`): none.

| # | Ship       | Where          | Enhancement     | With                              | Alone     |
| : | ---------- | -------------- | --------------- | --------------------------------- | --------- |
| 1 | Shadow Nox | Fleet 3 Rear 1 | Radar Disruptor | universal legendary CL from stock | F3 +3.77% |

Left over: 5 Caelum, 1 Pyxis.

## Epic chips

**Destroy** (spare hulls, then `python nsa.py destroy "<name>"`): none.

| # | Ship | Where | Enhancement | With | Alone |
| : | ---- | ----- | ----------- | ---- | ----- |

Left over: 1 Byagoona, 5 Chthonians, 13 Ctoggha, 13 Dogoda, 7 Dygra, 1 Gloon, 1 Inpesca, 2 Koliada, 5 Krang, 1 Kthaw'keth, 16 Lam, 2 Leshy, 3 Posvist, 4 Vida; universal: 1 BB.

## All of it together

Weighted +0.0000%; F1 +0.00%, F2 +0.00%, F3 +3.77%, F4 +0.00%, F5 +0.00%.

Once you have done some in the game, `python nsa.py apply-computers 1-2` (their numbers) or `all` writes them into data/ships.json and data/computers.json, and destroys the hulls they take.
