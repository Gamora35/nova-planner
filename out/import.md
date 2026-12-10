# Screenshots imported

By `python nsa.py import-fight photos/capture-2026-12-10-1439`. Each problem names the screenshot to look at; fix the loadout file by hand, then `python nsa.py import-fight <the same screenshots> --learn` keeps its item icons for next time.

## The fight report against (USSx)Finan

Written to data/fights/2026-12-10_Finan.json.

To check:

- Fleet 1, Pyxis (Main): no life read from Smart Analysis (Time of Survival)
- our side: the result screen's lists have 44 ships of the 45 it counts (a list not opened, or cut at the bottom)
- the opponent: the result screen's lists have 36 ships of the 45 it counts (a list not opened, or cut at the bottom)

## [USSx]Finan (0001-0552)

44 ships: fleet 1 10, fleet 2 12, fleet 3 9, fleet 4 4, fleet 5 9. Written to data/fights/loadouts/2026-12-10_Finan.json.

Legendary icons without a name: L137, on icon_sheets/new_2026-12-10_Finan.png. Name them in icon_sheets/LegendaryItems ("L123 = Russolo GC"), then `python3 nsa.py name-icons` writes the names into the loadouts and data/icons.json.

To check on the images:

- 0024: weapons slot 2: legendary L137, not named yet (name it in icon_sheets/LegendaryItems)
- 0024: weapons slot 2: the type (beam) by the icons it looks like and the accuracy (an icon not known yet, or like known ones of two types)
- 0081: units slot 2: the level (10) read once or two ways ('LV.', 'LV.10')
- 0081: weapons slot 3: the type (beam) by the icons it looks like and the accuracy (an icon not known yet, or like known ones of two types)
- 0130: weapons slot 3: the type (kin) by the icons it looks like and the accuracy (an icon not known yet, or like known ones of two types)
- 0140: weapons slot 4: the type (kin) by the icons it looks like and the accuracy (an icon not known yet, or like known ones of two types)
- 0156: weapons slot 5: the type (mis) by the icons it looks like and the accuracy (an icon not known yet, or like known ones of two types)
- 0215: weapons slot 1, 2: the type (kin) by the icons it looks like and the accuracy (an icon not known yet, or like known ones of two types)
- 0215: weapons slot 3, 4: the type (mis) by the icons it looks like and the accuracy (an icon not known yet, or like known ones of two types)
- 0242: weapons slot 1: the type (kin) by the icons it looks like and the accuracy (an icon not known yet, or like known ones of two types)
- 0253: armor slot 4: the level (10) read once or two ways ('OTAT', 'Lv.10')
- 0253: weapons slot 3: the type (mis) by the icons it looks like and the accuracy (an icon not known yet, or like known ones of two types)
- 0253: weapons slot 4: the type (mis) by the icons it looks like and the accuracy (an icon not known yet, or like known ones of two types)
- 0265: units slot 3: the level (1) read once or two ways ('LV', 'LV.1')
- 0303: weapons slot 1: the type (kin) by the icons it looks like and the accuracy (an icon not known yet, or like known ones of two types)
- 0320: weapons slot 3, 4: the type (mis) by the icons it looks like and the accuracy (an icon not known yet, or like known ones of two types)
- 0327: weapons slot 1, 2: the type (mis) by the icons it looks like and the accuracy (an icon not known yet, or like known ones of two types)
- 0327: weapons slot 4: the type (kin) by the icons it looks like and the accuracy (an icon not known yet, or like known ones of two types)
- 0360: weapons slot 3: the type (mis) by the icons it looks like and the accuracy (an icon not known yet, or like known ones of two types)
- 0372: weapons slot 3: the type (mis) by the icons it looks like and the accuracy (an icon not known yet, or like known ones of two types)
- 0388: weapons slot 3: the type (kin) by the icons it looks like and the accuracy (an icon not known yet, or like known ones of two types)
- 0403: weapons slot 5: the type (kin) by the icons it looks like and the accuracy (an icon not known yet, or like known ones of two types)
- 0414: weapons slot 3: the type (mis) by the icons it looks like and the accuracy (an icon not known yet, or like known ones of two types)
- 0001: 174 screens neither a fleet, ship nor report screen, left out (0001, 0002, 0003, 0010, 0011, 0019, 0020, 0022 ...)
- 0140: matches none of the report's fleets: left out
- 0091: Demeter: not in the report's fleet 1 list (cut off at its end?): row Rear, the list's last, guessed
- 0112: Ophion: no row (not in the report's fleet 4)
- 0120: Puck: no row (not in the report's fleet 4)
- 0130: Gloon: no row (not in the report's fleet 4)
- 0149: Hunter: no row (not in the report's fleet 2)
- 0156: Honor: no row (not in the report's fleet 2)
- 0165: Posvist: no row (not in the report's fleet 2)
- 0350: Dygra: not in the report's fleet 5 list (cut off at its end?): row Rear, the list's last, guessed

