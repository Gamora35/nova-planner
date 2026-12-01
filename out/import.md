# Screenshots imported

By `python nsa.py import-fight photos/capture-2026-12-02-0030`. Each problem names the screenshot to look at; fix the loadout file by hand, then `python nsa.py import-fight <the same screenshots> --learn` keeps its item icons for next time.

## The fight report against (USSx)momoyu

Written to data/fights/2026-12-02_momoyu.json.

To check:

- Fleet 5, Lam (Main): no life read from Smart Analysis (Time of Survival)
- Fleet 5, Chthonians (Main): no life read from Smart Analysis (Time of Survival)
- Fleet 5, Puck (Front): no damage read from Smart Analysis (Damage Dealt)
- Fleet 5, Puck (Front): no life read from Smart Analysis (Time of Survival)
- Fleet 5, Antu'valu (Front): no damage read from Smart Analysis (Damage Dealt)
- Fleet 5, Antu'valu (Front): no life read from Smart Analysis (Time of Survival)
- Fleet 5, Ophion (Main): no damage read from Smart Analysis (Damage Dealt)
- Fleet 5, Ophion (Main): no life read from Smart Analysis (Time of Survival)
- Fleet 5, Dygra (Main): no damage read from Smart Analysis (Damage Dealt)
- Fleet 5, Dygra (Main): no life read from Smart Analysis (Time of Survival)
- Fleet 5, Athena (Rear): no damage read from Smart Analysis (Damage Dealt)
- Fleet 5, Athena (Rear): no life read from Smart Analysis (Time of Survival)
- Fleet 5, Lam (Rear): no damage read from Smart Analysis (Damage Dealt)
- Fleet 5, Lam (Rear): no life read from Smart Analysis (Time of Survival)
- Fleet 5, Fleet 5 StreGhthonians (Main): no damage read from Smart Analysis (Damage Dealt)
- Fleet 5, Fleet 5 StreGhthonians (Main): no life read from Smart Analysis (Time of Survival)
- Fleet 5, Puck (Flagship) #2: no damage read from Smart Analysis (Damage Dealt)
- Fleet 5, Puck (Flagship) #2: no life read from Smart Analysis (Time of Survival)
- Fleet 5, Tigris (Front) #2: no damage read from Smart Analysis (Damage Dealt)
- Fleet 5, Tigris (Front) #2: no life read from Smart Analysis (Time of Survival)
- Fleet 5, Koliada (Front) #2: no damage read from Smart Analysis (Damage Dealt)
- Fleet 5, Koliada (Front) #2: no life read from Smart Analysis (Time of Survival)
- Fleet 5, Vida (Front) #2: no damage read from Smart Analysis (Damage Dealt)
- Fleet 5, Vida (Front) #2: no life read from Smart Analysis (Time of Survival)
- Fleet 5, Nebula (Main) #2: no damage read from Smart Analysis (Damage Dealt)
- Fleet 5, Nebula (Main) #2: no life read from Smart Analysis (Time of Survival)
- Fleet 5, Dogoda (Rear) #2: no damage read from Smart Analysis (Damage Dealt)
- Fleet 5, Dogoda (Rear) #2: no life read from Smart Analysis (Time of Survival)
- Fleet 5, Vida (Rear) #2: no damage read from Smart Analysis (Damage Dealt)
- Fleet 5, Vida (Rear) #2: no life read from Smart Analysis (Time of Survival)
- our side: the result screen's lists have 44 ships of the 45 it counts (a list not opened, or cut at the bottom)

## momoyu (0001-0415)

39 ships: fleet 1 13, fleet 2 9, fleet 3 17. Written to data/fights/loadouts/2026-12-02_momoyu.json.

Legendary icons without a name: L2, L44, L49, L124, L125, L126, L127, L129, L130, L131, L132, on icon_sheets/new_2026-12-02_momoyu.png. Name them in icon_sheets/LegendaryItems ("L123 = Russolo GC"), then `python3 nsa.py name-icons` writes the names into the loadouts and data/icons.json.

To check on the images:

- 0062: weapons slot 3: the type (mis) by the icons it looks like and the accuracy (an icon not known yet, or like known ones of two types)
- 0118: weapons slot 2: legendary L131, not named yet (name it in icon_sheets/LegendaryItems)
- 0118: weapons slot 2: the type (mis) by the icons it looks like and the accuracy (an icon not known yet, or like known ones of two types)
- 0118: weapons slot 3: the type (mis) by the icons it looks like and the accuracy (an icon not known yet, or like known ones of two types)
- 0165: units slot 1: the level (10) read once or two ways ('LVIO', 'Lv.10R')
- 0179: units slot 3: the level (10) read once or two ways ('LV.TO', 'LV.10')
- 0179: units slot 4: legendary L132, not named yet (name it in icon_sheets/LegendaryItems)
- 0179: weapons slot 3: the type (mis) by the icons it looks like and the accuracy (an icon not known yet, or like known ones of two types)
- 0193: weapons slot 5: the level (10) read once or two ways ('[v.io', 'Lv.10')
- 0212: armor slot 4: the level (1) read once or two ways ('Lv.1o', 'Lv.10')
- 0001: 22 screens neither a fleet, ship nor report screen, left out (0001, 0288, 0289, 0290, 0291, 0292, 0293, 0330 ...)
- 0007: matches none of the report's fleets: left out
- 0017: matches none of the report's fleets: left out
- 0025: matches none of the report's fleets: left out
- 0032: matches none of the report's fleets: left out
- 0037: matches none of the report's fleets: left out
- 0043: matches none of the report's fleets: left out
- 0049: Kthaw'keth: no row (not in the report's fleet 1)
- 0055: Vida: no row (not in the report's fleet 1)
- 0062: Tigris: no row (not in the report's fleet 1)
- 0132: Athena: no row (not in the report's fleet 1)
- 0049: fleet 1: the report lists Ophion, no screen for them
- 0140: Argo: no row (not in the report's fleet 3)
- 0152: Yz: no row (not in the report's fleet 3)
- 0165: Athena: no row (not in the report's fleet 3)
- 0243: Leshy: not in the report's fleet 2 list (cut off at its end?): row Rear, the list's last, guessed
- fleet 4 of the report: no ship screens

