# Ship ranking and score-125 conversion (Nov 8, revised)

From the 305 configuration-reference screenshots in photos/ (every ship at Lv80, 6 stars, items Lv20). The raw
transcription is in out/reference_ships.md.

## Converting 100 items to 125: do it, it is never a loss

The refund rule decides it. Converting returns 100% of what the 100 item cost to level, and that refund buys the 125
item back up to a level where it already beats the old item:

| Your 100 item at | The refund takes the 125 item to | 125 vs the old item (×1.25 / ×1.35 / ×1.50 family) |
| ---------------- | -------------------------------- | -------------------------------------------------- |
| Lv10             | Lv8                              | +12% / +21% / +34%                                 |
| Lv12             | Lv10                             | +13% / +22% / +36%                                 |
| Lv14             | Lv12                             | +14% / +23% / +37%                                 |
| Lv20             | Lv17                             | +12% / +21% / +35%                                 |
| Lv25             | Lv21                             | +10% / +19% / +32%                                 |
| Lv30 (maxed)     | Lv25                             | +9% / +18% / +31%                                  |

A maxed 100 item's refund (15,907 Fluid, 3,981 Hyperfluid for Medium) reaches Lv25 on a 125 item, with 117 Fluid and
681 Hyperfluid left over. For the 125 item to lose at equal spend, it would need to be less than ×1.15 better per
level. Every 125 family is at least ×1.24 better than the 100 item it replaces, so the conversion only ever costs the
Molten Alloy. Maxing the 125 item from Lv1 costs ×1.41 the Fluid and ×1.19 the Hyperfluid of maxing a 100 item.

How much better at the same level (Lv1 stats from the Manufacture screens, Lv20 stats ÷ 2.857 where only those were
shown; 125 items grow 9.771% per level, like legendaries):

| Slot                                    | 125 item                                                                                                                                    | Against your 100 items                                                                                                                                        |
| --------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Kinetic L / M / S                       | Gabo / Hofmann or Kowal / Russolo                                                                                                           | Tethys ×1.28, Corvus ×1.54 / Cancer ×1.53, Leo ×1.83 / Rhea ×1.53, Lyra ×1.84 (DPS)                                                                           |
| Beam L / M / S                          | Tatlin / Pollock / Rouault                                                                                                                  | Clotho ×1.24, Iapetus ×1.48, Canes Venatici ×1.71 / Starburst ×1.24, Gemini ×1.46, Capricornus ×1.71 / Phoebe ×1.39, Monoceros ×1.61                          |
| Missile L / M / S                       | Pevsner / Severini / Delvaux                                                                                                                | Miranda ×1.35, Antaeus ×1.38 / Columba ×1.35, Eridanus ×1.68 / Camelopardalis ×1.35, Fornax ×1.68 (you already have Hicks, M 125, which out-damages Severini) |
| Shield L / M / S                        | Dvorak / Naum / Blue Oak                                                                                                                    | Cetus SG, Virgo, Pavo ×1.70                                                                                                                                   |
| Engine L / M / S                        | Kassák / Feininger / Redbud                                                                                                                 | HP ×1.50 / ×1.50 / ×2.40 vs Caelum AE, Coma AE, Grus AE; energy +640 / +450 / +280 (was 430 / 300 / 220)                                                      |
| Resistance, fire control, evasion units | Spruce, White Birch, Ficus (laser); Cycad, Beech (kinetic); Teak, Fargesia, Redwood (missile); Cedar, Delonix (FC); Aspen, Jambul (evasion) | ×1.25                                                                                                                                                         |
| Armor S                                 | White Elm (armor) / Elderberry (resist)                                                                                                     | Carina HP ×1.36 armor ×1.48 / Lepus ×1.36 both                                                                                                                |
| Armor M                                 | Chirico (armor) / Ginzburg (resist)                                                                                                         | Centaurus HP ×0.95 armor ×2.0, Auriga ×1.30/×1.44, Hydra ×1.73/×1.21 / Horologium ×1.30 both                                                                  |
| Armor L                                 | Huelsenbeck (armor) / Schlemmer (resist)                                                                                                    | Nix HP ×1.66 armor ×1.17, Proteus ×1.25/×1.39, Volans ×0.91/×1.94 / Sculptor HP ×1.70 resist ×1.0                                                             |

Conversion costs a 100 item plus Molten Alloy: S 30, M 90, L 150 (engines 60 / 180 / 300). Weapons take blue alloy,
engines red, units green, armor purple; the gold (common) alloy stands in for any of them.

Watch energy. Every 125 item draws about 30% more (L −65 / −52 / −46 against −50 / −40 / −35), but a 125 engine gives
about 49% more. A ship short of energy needs its engine converted first; the planner skips conversions that would leave
a ship below zero.

Which to convert first: `python nsa.py upgrades --from-plan --alloy-weapons 891 --alloy-engine 653 --alloy-units 946
--alloy-armor 1050 --alloy-common 572` lists them in order of gain per alloy (add `--fluid` and `--hyperfluid` to also
spend those). A test run with your stock and the plan's fleets started with armor plates and shields on Fleet 1 and
engines (Feininger on Undead Zeus +1.1%, Redbud on Puck (enhanced) +1.6% for Fleet 3), then weapons. Argo's Pollock GRG ×2 and Rouault GRG are in the data at Lv30.

## Which ships to go after

Graded in two roles, since a fleet needs both: as a **tank** in the front row (what the fleet gains while it holds the
opponent's fire and the others keep shooting) and as a **damage dealer** in the main or rear row. Each ship goes, at
Lv80, into a standard fleet of your hulls at the same level and fights the opponent fitted in data/calibration.json
the way `nsa.py` fights. **Soak** is the opponent's raw damage a ship takes before it dies. The full tables are in
out/ship_tables.md; `python rank_ships.py` makes them again from data/reference_ships.json.

**Like for like.** Every ship carries Lv20 score-125 items. Your hulls are computed by the planner from ships.json
(all enhancements on, the kinds of items you fit now); its DPS with score-100 items matches the reference screens within
1–2%. The newer ships' reference items are all identified (slot icons against the Manufacture screens), and every
non-125 piece is swapped for its 125 counterpart: Max, Ares, Honor, Heimdall, Dzta'madr and Grim Eclipse were on score-100
or epic gear and gain ×1.26–1.48 DPS; Spectral Aether's score-110 cannons ×1.22. Pacificator, Flame Peak, Labarum, Shadow
Nox, Ner, Xin, Antu'valu and Fury Zelos were 125 already (apart from a unit or two).

In the model a row's fire is split evenly among its living ships, so a very tough ship doesn't shield its row-mates;
it takes over their share once they are gone. That is why Antu'valu, with by far the biggest soak, isn't the top tank.

### Not owned

| Ship                                     | Tank    | Damage   |   Soak | Lead | Verdict                                                                                                                   |
| ---------------------------------------- | ------- | -------- | -----: | ---: | ------------------------------------------------------------------------------------------------------------------------- |
| **Max** (DN)                             | A 10.6M | A 11.6M  |  69.3M |  379 | Go after: the best new tank by far (second only to your Crescent), and a strong damage dealer; cruisers +32% final damage |
| **Flame Peak** (DN)                      | B 6.7M  | A 13.6M  |  17.7M |  534 | Go after: the best damage dealer that rests on no assumption. Pair it with Lura for Dreadnought Synergy (10.8M without)   |
| **Ares** (BB)                            | C 6.1M  | A 12.8M  |  25.7M |  307 | Go after: on 125 items the third-best damage dealer, for little leadership                                                |
| **Spectral Aether** (DN)                 | B 8.0M  | A 11.9M  |  39.3M |  498 | Go after: strong in both rows; with a second dreadnought destroyers and cruisers get +40% armor                           |
| **Pacificator** (BB)                     | C 5.4M  | A 11.3M  |  23.7M |  335 | Good damage dealer, very accurate (its battleship buff needs 3+ battleships)                                              |
| **Dzta'madr** (CL)                       | C 5.7M  | A 9.6M   |  21.3M |  198 | Good cheap support: the most value per leadership of the new ships                                                        |
| **Antu'valu** (BB)                       | B 7.3M  | B 7.1M   | 130.3M |  371 | Pure tank: the biggest soak of all, little damage                                                                         |
| **Fury Zelos** (DD)                      | D       | B 9.3M   |   5.6M |  263 | Damage dealer for main or rear only; very fragile                                                                         |
| **Ner** (BB)                             | D       | B 9.2M   |   8.1M |  361 | Only in a fleet with 3+ battleships (6.1M without)                                                                        |
| **Xin** (DN)                             | C 5.9M  | B 8.5M   |  49.6M |  495 | Tough, but accuracy 4.1K hits only about 22%, and the leadership is high                                                  |
| **Heimdall** (DN)                        | C 5.4M  | A 18.2M* |  11.9M |  393 | *Only if its bays carry two of your ships that fight beside it (alone 8.1M, B). Find out how the bays work first          |
| **Shadow Nox** (CL)                      | D       | C 5.8M   |  11.8M |  264 | Flagship only: +20%, the best flagship skill (Undead Zeus +17%), for a missile fleet                                      |
| **Labarum** (CL)                         | D       | C 5.6M   |  22.5M |  259 | Flagship only: +13%                                                                                                       |
| Honor, Grim Eclipse, Poseidon Industrial | D       | C–D      |        |      | Skip                                                                                                                      |

### Your own hulls on the same scale
**Crescent** is the best tank of all 38 (13.1M, soak 119M), Max the only one close. **Mycenae** is the fourth-best
damage dealer (12.7M), **Agony Hecate** grades B in both roles, **Yz** and **Lura** are next. **Troy** and **Argo** give
the most damage per leadership of all. Undead Zeus is the second-best flagship. Your calibration says the model
overrates Troy and Argo (damage factors 0.55 and 0.66).

So for your fleets: Crescent holds a front by itself; **Max** is the next front-liner to get (Spectral Aether or
Antu'valu after it), and **Flame Peak**, **Ares**, **Spectral Aether** and **Pacificator** the damage dealers that add
the most.

## Still unknown or assumed
- **Heimdall's bays**: whether they carry your own ships, which, and if their leadership counts. Change `carries` in
  data/reference_ships.json and run `python rank_ships.py` again when you know.
- **Fury Zelos's and Dzta'madr's engines** (no screenshot): taken as Feininger PE, which their FTL of 111 fits.
- **The newer ships' screen multipliers**: what a swapped item adds is counted at the base multipliers (no
  enhancements), so those ships are, if anything, slightly understated.
- **125 upgrade costs for Small and Large**: estimated from the Medium table (Hicks).
- **What a conversion takes as material**: `same_kind` in costs.json.

## Limits
- The opponent's evasion of 6,000 is a big lever. A ship with accuracy under 6K hits under 30%, so accurate hulls
  (Flame Peak, Pacificator, Ner, Undead Zeus) rank high and inaccurate ones (Xin, Grim Eclipse, Musca, Sceptrum) low.
- As in nsa.py, damage to shields counts the same as damage to hull, so shield penetration is slightly negative and
  kill speed isn't rewarded.
- Subweapon strikes (Troy, Argo, Fury Zelos) never miss in the model. Your reports put Argo and Troy below that.
- These are hull-against-hull values at full level and gear, not what a newly obtained ship does at Lv1.
