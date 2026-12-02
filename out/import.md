# Screenshots imported

By `python nsa.py import-fight photos/capture-2026-12-02-2306`. Each problem names the screenshot to look at; fix the loadout file by hand, then `python nsa.py import-fight <the same screenshots> --learn` keeps its item icons for next time.

## The fight report against (FLLB)Kisl

Written to data/fights/2026-12-02_Kisl.json.

To check:

- Fleet 1: its life not read from Smart Analysis
- our side: the result screen's lists have 44 ships of the 45 it counts (a list not opened, or cut at the bottom)
- the opponent: the result screen's lists have 44 ships of the 45 it counts (a list not opened, or cut at the bottom)
- the round log spans 301 s, the longest survival is 114 s: the log may be cut short

## Kisl (0001-0423)

45 ships: fleet 1 9, fleet 2 9, fleet 3 9, fleet 4 9, fleet 5 9. Written to data/fights/loadouts/2026-12-02_Kisl.json.

Legendary icons without a name: L2, L44, L49, L123, L124, L125, L126, L127, L128, L130, L131, L132, L134, L135, on icon_sheets/new_2026-12-02_Kisl.png. Name them in icon_sheets/LegendaryItems ("L123 = Russolo GC"), then `python3 nsa.py name-icons` writes the names into the loadouts and data/icons.json.

To check on the images:

- 0042: weapons slot 3: legendary L134, not named yet (name it in icon_sheets/LegendaryItems)
- 0042: weapons slot 3: the type (mis) by the icons it looks like and the accuracy (an icon not known yet, or like known ones of two types)
- 0048: units slot 2: the level (10) read once or two ways ('LVTO', 'LV.10')
- 0080: units slot 2: the level (15) read once or two ways ('LV.I5', 'Lv.15')
- 0085: weapons slot 5: the level (10) read once or two ways ('[v.io', 'Lv.10')
- 0099: units slot 3: the level (10) read once or two ways ('LV.IO', 'LV.10')
- 0099: weapons slot 3: the type (mis) by the icons it looks like and the accuracy (an icon not known yet, or like known ones of two types)
- 0127: weapons slot 4: legendary L135, not named yet (name it in icon_sheets/LegendaryItems)
- 0127: weapons slot 4: the type (beam) by the icons it looks like and the accuracy (an icon not known yet, or like known ones of two types)
- 0150: the class: '•Cruiser'
- 0213: weapons slot 3: looks like legendary L124 or Miranda AM
- 0213: weapons slot 3: the type (mis) by the icons it looks like and the accuracy (an icon not known yet, or like known ones of two types)
- 0224: weapons slot 1: the type (mis) by the icons it looks like and the accuracy (an icon not known yet, or like known ones of two types)
- 0260: weapons slot 4: legendary L135, not named yet (name it in icon_sheets/LegendaryItems)
- 0260: weapons slot 4: the type (beam) by the icons it looks like and the accuracy (an icon not known yet, or like known ones of two types)
- 0266: weapons slot 2: the type (mis) by the icons it looks like and the accuracy (an icon not known yet, or like known ones of two types)
- 0001: 28 screens neither a fleet, ship nor report screen, left out (0001, 0287, 0288, 0289, 0290, 0291, 0292, 0293 ...)
- 0122: Caelum: not in the report's fleet 5 list (cut off at its end?): row Rear, the list's last, guessed

