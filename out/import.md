# Screenshots imported

By `python nsa.py import-fight photos/capture-2026-12-10-2242`. Each problem names the screenshot to look at; fix the loadout file by hand, then `python nsa.py import-fight <the same screenshots> --learn` keeps its item icons for next time.

## The fight report against (USSx)DKING

Written to data/fights/2026-12-10_DKING.json.

To check:

- Fleet 2, Sceptrum (Main): no life read from Smart Analysis (Time of Survival)
- Fleet 3, Tigris (Front): no damage read from Smart Analysis (Damage Dealt)
- Fleet 5, Vida (Main): no life read from Smart Analysis (Time of Survival)
- Fleet 5, Tinric (Front): no life read from Smart Analysis (Time of Survival)
- Fleet 5, Tigris (Front): no damage read from Smart Analysis (Damage Dealt)
- Fleet 5, Tigris (Front): no life read from Smart Analysis (Time of Survival)
- our side: the result screen's lists have 36 ships of the 45 it counts (a list not opened, or cut at the bottom)
- the opponent: the result screen's lists have 35 ships of the 45 it counts (a list not opened, or cut at the bottom)
- the opponent's fleet 2 (AЛ.BA 2): its ships not read from the result screen (open it there)
- the opponent's fleet 3 (НЛВА 2): its ships not read from the result screen (open it there)
- the opponent's fleet 4 (AЛ BA 3): its ships not read from the result screen (open it there)
- the opponent's fleet 5 (НЛBA 2): its ships not read from the result screen (open it there)
- the opponent's fleet 6 (ÁM BA 2): its ships not read from the result screen (open it there)
- the opponent's fleet 9 (HA.BA 4): its ships not read from the result screen (open it there)
- the opponent's fleet 10 (ÁЯBA 5): its ships not read from the result screen (open it there)
- the opponent's fleet 11 (AABA 5): its ships not read from the result screen (open it there)

## [USSX]DKING (0001-0473)

41 ships: fleet 1 11, fleet 13 7, fleet 7 12, fleet 8 11. Written to data/fights/loadouts/2026-12-10_DKING.json.

Legendary icons without a name: L138, L139, on icon_sheets/new_2026-12-10_DKING.png. Name them in icon_sheets/LegendaryItems ("L123 = Russolo GC"), then `python3 nsa.py name-icons` writes the names into the loadouts and data/icons.json.

To check on the images:

- 0059: weapons slot 3: the type (mis) by the icons it looks like and the accuracy (an icon not known yet, or like known ones of two types)
- 0066: units slot 3: the level (3) read once or two ways ('LV.3Ô', 'Lv:30')
- 0077: engine slot 1: legendary L138, not named yet (name it in icon_sheets/LegendaryItems)
- 0101: engine slot 1: legendary L138, not named yet (name it in icon_sheets/LegendaryItems)
- 0116: weapons slot 1: legendary L139, not named yet (name it in icon_sheets/LegendaryItems)
- 0116: weapons slot 1: the type (mis) by the icons it looks like and the accuracy (an icon not known yet, or like known ones of two types)
- 0149: weapons slot 3: the type (mis) by the icons it looks like and the accuracy (an icon not known yet, or like known ones of two types)
- 0230: units slot 3: the level (1) read once or two ways ('Lv:1O', 'Lv.10')
- 0317: units slot 1: the level (1) read once or two ways ('Lv.1', 'LV.10')
- 0336: units slot 1: the level (10) read once or two ways ('LV.0', 'LV:10')
- 0001: 161 screens neither a fleet, ship nor report screen, left out (0001, 0002, 0003, 0005, 0010, 0011, 0012, 0015 ...)
- 0257: matches none of the report's fleets: left out
- 0264: matches none of the report's fleets: left out
- 0270: matches none of the report's fleets: left out
- 0278: matches none of the report's fleets: left out
- 0286: matches none of the report's fleets: left out
- 0006: Athena: no row (not in the report's fleet 13)
- 0017: Athena: no row (not in the report's fleet 13)
- 0027: Yz: no row (not in the report's fleet 13)
- 0037: Argo: no row (not in the report's fleet 13)
- 0049: Mechanical: no row (not in the report's fleet 13)
- 0006: fleet 13: the report lists Shadow Nox, Musca Borealis, no screen for them
- 0077: Max: not in the report's fleet 1 list (cut off at its end?): row Rear, guessed (where its hull or class is most in the loadouts)
- 0083: Hunter: not in the report's fleet 1 list (cut off at its end?): row Rear, guessed (where its hull or class is most in the loadouts)
- 0230: Dygra: not in the report's fleet 7 list (cut off at its end?): row Rear, guessed (where its hull or class is most in the loadouts)
- 0239: Tigris: not in the report's fleet 7 list (cut off at its end?): row Rear, guessed (where its hull or class is most in the loadouts)
- 0248: Ophion: not in the report's fleet 7 list (cut off at its end?): row Rear, guessed (where its hull or class is most in the loadouts)
- 0317: Dygra: not in the report's fleet 8 list (cut off at its end?): row Main, guessed (where its hull or class is most in the loadouts)
- 0336: Kaunuzoth: not in the report's fleet 8 list (cut off at its end?): row Main, guessed (where its hull or class is most in the loadouts)
- 0345: Krang: not in the report's fleet 8 list (cut off at its end?): row Main, guessed (where its hull or class is most in the loadouts)
- fleet 2 of the report: no ship screens
- fleet 3 of the report: no ship screens
- fleet 4 of the report: no ship screens
- fleet 5 of the report: no ship screens
- fleet 6 of the report: no ship screens
- fleet 9 of the report: no ship screens
- fleet 10 of the report: no ship screens
- fleet 11 of the report: no ship screens
- fleet 12 of the report: no ship screens
- fleet 14 of the report: no ship screens

