# Screenshots imported

By `python nsa.py import-fight photos/capture-2026-12-10-2242 --replace`. Each problem names the screenshot to look at; fix the loadout file by hand, then `python nsa.py import-fight <the same screenshots> --learn` keeps its item icons for next time.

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
- the opponent: the result screen's lists have 44 ships of the 45 it counts (a list not opened, or cut at the bottom)

## [USSX]DKING (0001-0473)

45 ships: fleet 1 9, fleet 2 9, fleet 3 9, fleet 4 9, fleet 5 9. Written to data/fights/loadouts/2026-12-10_DKING.json.

Legendary icons without a name: L138, L139, on icon_sheets/new_2026-12-10_DKING.png. Name them in icon_sheets/LegendaryItems ("L123 = Russolo GC"), then `python3 nsa.py name-icons` writes the names into the loadouts and data/icons.json.

To check on the images:

- 0059: weapons slot 3: the type (mis) by the icons it looks like and the accuracy (an icon not known yet, or like known ones of two types)
- 0066: units slot 3: the level (3) read once or two ways ('LV.3Ô', 'Lv:30')
- 0116: weapons slot 1: the type (mis) by the icons it looks like and the accuracy (an icon not known yet, or like known ones of two types)
- 0149: weapons slot 3: the type (mis) by the icons it looks like and the accuracy (an icon not known yet, or like known ones of two types)
- 0230: units slot 3: the level (1) read once or two ways ('Lv:1O', 'Lv.10')
- 0317: units slot 1: the level (1) read once or two ways ('Lv.1', 'LV.10')
- 0336: units slot 1: the level (10) read once or two ways ('LV.0', 'LV:10')
- 0001: 161 screens neither a fleet, ship nor report screen, left out (0001, 0002, 0003, 0005, 0010, 0011, 0012, 0015 ...)
- 0317: Dygra: not in the report's fleet 5 list (cut off at its end?): row Main, the list's last, guessed

