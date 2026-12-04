# Wafers

The fleets of data/. Weighted: the gain by Fleet 1 first (settings.json fleet_first: a lower fleet only counts where the fleets above it stay as they are), the score optimize uses; the fleet columns are each fleet's damage before it falls.

## Where to mount the spare wafers

Best 12 spots for each spare wafer; "in place of" sends the wafer there to the spares.

### Republic Reserve Wafer Shield I [damage taken +13%]

| Ship        | Position         | In place of | Weighted |     F1 |     F2 |     F3 |     F4 |     F5 |
| ----------- | ---------------- | ----------- | -------: | -----: | -----: | -----: | -----: | -----: |
| Puck Lv35   | Fleet 5 Flagship | empty slot  | -0.0000% | +0.00% | +0.00% | +0.00% | +0.00% | -0.04% |
| Tigris Lv30 | Fleet 5 Front 3  | empty slot  | -0.0000% | +0.00% | +0.00% | +0.00% | +0.00% | -0.30% |
| Nebula Lv30 | Fleet 5 Main 2   | empty slot  | -0.0000% | +0.00% | +0.00% | +0.00% | +0.00% | -0.48% |
| Caelum Lv30 | Fleet 4 Flagship | empty slot  | -0.0000% | +0.00% | +0.00% | +0.00% | -0.05% | +0.00% |
| Athena      | Fleet 4 Rear 2   | empty slot  | -0.0000% | +0.00% | +0.00% | +0.00% | -0.11% | +0.00% |
| Ophion Lv42 | Fleet 4 Main 1   | empty slot  | -0.0000% | +0.00% | +0.00% | +0.00% | -0.14% | +0.00% |
| Antu'valu   | Fleet 4 Front 4  | empty slot  | -0.0000% | +0.00% | +0.00% | +0.00% | -0.56% | +0.00% |
| Nebula Lv31 | Fleet 4 Front 1  | empty slot  | -0.0000% | +0.00% | +0.00% | +0.00% | -0.72% | +0.00% |
| Puck Lv60   | Fleet 4 Front 2  | empty slot  | -0.0000% | +0.00% | +0.00% | +0.00% | -0.84% | +0.00% |
| Lura        | Fleet 3 Flagship | empty slot  | -0.0000% | +0.00% | +0.00% | -0.03% | +0.00% | +0.00% |
| Shadow Nox  | Fleet 3 Rear 1   | empty slot  | -0.0000% | +0.00% | +0.00% | -0.13% | +0.00% | +0.00% |
| Ophion Lv43 | Fleet 3 Main 4   | empty slot  | -0.0000% | +0.00% | +0.00% | -0.15% | +0.00% | +0.00% |

## Overloads to remove first

Each fitted wafer's overload, by what the fleets gain without it: Reconstruct from the top. An overload that works outside fights only (maintenance, FTL) is not here: it costs nothing in a fight. +0.00% on a missile or kinetic overload: the ship carries none of those guns, so it costs only once you fit some.

|  # | Wafer                                                  | Ship                             | Overload          | Weighted |       F1 |       F2 |       F3 |       F4 |       F5 |
| -: | ------------------------------------------------------ | -------------------------------- | ----------------- | -------: | -------: | -------: | -------: | -------: | -------: |
|  1 | Republic Damage Boost Wafer I [laser -18%]             | Crescent (Fleet 1 Front 1)       | damage.beam -0.18 |   +0.09% |   +0.09% |   +0.02% |   +0.03% |   +0.03% |   +0.04% |
|  2 | Republic Bedrock Wafer I [armor -17%]                  | Sceptrum Lv37 (Fleet 2 Front 2)  | armor_pct -0.17   |   +0.07% |   +0.07% |   +0.40% |   +0.07% |   +0.04% |   +0.03% |
|  3 | Republic Projectile Shield Break I [evasion -500]      | Desolate Nesoi (Fleet 2 Rear 1)  | evd -500          |   +0.02% |   +0.02% |   +0.18% |   +0.03% |   +0.02% |   +0.02% |
|  4 | Republic Destroyer Special Attack I [resistances -17%] | Demeter Lv65 (Fleet 2 Rear 2)    | res_pct -0.17     |   +0.02% |   +0.02% |   +0.16% |   +0.02% |   +0.01% |   +0.01% |
|  5 | Republic Guided Shield Break I [shield -25%]           | Musca Borealis (Fleet 2 Front 3) | shd_pct -0.25     | +0.0052% | +0.0052% |   +0.03% | +0.0047% | +0.0031% | +0.0027% |
|  6 | Republic Battleship Special Attack I [shield -25%]     | Argo Lv80 #1 (Fleet 1 Rear 3)    | shd_pct -0.25     | +0.0042% | +0.0042% | -0.0000% |   +0.00% |   +0.00% | +0.0000% |
|  7 | Republic Focused Shield Break I [missile -18%]         | Undead Zeus (Fleet 1 Flagship)   | damage.mis -0.18  |   +0.00% |   +0.00% |   +0.00% |   +0.00% |   +0.00% |   +0.00% |
|  8 | Scavenger Bedrock Wafer I [missile -18%]               | Pyxis (Fleet 1 Main 1)           | damage.mis -0.18  |   +0.00% |   +0.00% |   +0.00% |   +0.00% |   +0.00% |   +0.00% |
|  9 | Republic Damage Boost Wafer I [missile -18%]           | Argo Lv80 #2 (Fleet 1 Main 2)    | damage.mis -0.18  |   +0.00% |   +0.00% |   +0.00% |   +0.00% |   +0.00% |   +0.00% |
| 10 | Republic Maintenance Wafer I [kinetic -18%]            | Pacificator (Fleet 2 Flagship)   | damage.kin -0.18  |   +0.00% |   +0.00% |   +0.00% |   +0.00% |   +0.00% |   +0.00% |
| 11 | Republic Reserve Wafer Shield I [missile -18%]         | Nebula Lv75 (Fleet 2 Front 1)    | damage.mis -0.18  |   +0.00% |   +0.00% |   +0.00% |   +0.00% |   +0.00% |   +0.00% |
| 12 | Republic Reserve Wafer Shield I [missile -18%]         | Agony Hecate (Fleet 2 Main 2)    | damage.mis -0.18  |   +0.00% |   +0.00% |   +0.00% |   +0.00% |   +0.00% |   +0.00% |
| 13 | Republic Dreadnought Special Attack I [damage -15%]    | Sceptrum Lv33 (Fleet 3 Front 2)  | damage -0.15      |   -0.01% |   -0.01% | -0.0066% |   +0.55% | +0.0032% | +0.0076% |
| 14 | Republic Damage Boost Wafer I [accuracy -500]          | Troy (Fleet 2 Rear 3)            | acu -500          |   -0.01% |   -0.01% |   +0.58% |   +0.03% |   +0.03% |   +0.04% |

No overload in fights: Republic Command Wafer I [maintenance +8%] (Dzta'madr); Republic Dreadnought Special Attack I [FTL -15%] (Hunter); Republic Resonance Wafer Shield I [maintenance +8%] (Mechanical).
