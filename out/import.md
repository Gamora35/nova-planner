# Screenshots imported

By `python nsa.py import-fight photos/capture-2026-11-30-0000 --replace`. Each problem names the screenshot to look at; fix the loadout file by hand, then `python nsa.py import-fight <the same screenshots> --learn` keeps its item icons for next time.

## The fight report against (ASS1)Crownstec

Written to data/fights/2026-11-30_Crownstec.json.

To check:

- our side: the result screen's lists have 44 ships of the 45 it counts (a list not opened, or cut at the bottom)
- the opponent: the result screen's lists have 44 ships of the 45 it counts (a list not opened, or cut at the bottom)

## Crownstec (0001-0404)

45 ships: fleet 1 9, fleet 2 9, fleet 3 9, fleet 4 9, fleet 5 9. Written to data/fights/loadouts/2026-11-30_Crownstec.json.

Legendary icons without a name: L2, L123, L124, L125, L126, L127, L128, L129, L130, on icon_sheets/new_2026-11-30_Crownstec.png. Name them in icon_sheets/LegendaryItems ("L123 = Russolo GC"), then `python3 nsa.py name-icons` writes the names into the loadouts and data/icons.json.

To check on the images:

- 0013: units slot 2: legendary L123, not named yet (name it in icon_sheets/LegendaryItems)
- 0025: weapons slot 3: legendary L124, not named yet (name it in icon_sheets/LegendaryItems)
- 0025: weapons slot 3: the type (mis) by the icons it looks like and the accuracy (an icon not known yet, or like known ones of two types)
- 0030: weapons slot 3: legendary L124, not named yet (name it in icon_sheets/LegendaryItems)
- 0030: weapons slot 3: the type (mis) by the icons it looks like and the accuracy (an icon not known yet, or like known ones of two types)
- 0043: units slot 3: the level (17) read once or two ways ('Lv.17', 'Lv.11')
- 0043: units slot 3: legendary L125, not named yet (name it in icon_sheets/LegendaryItems)
- 0047: units slot 1: legendary L126, not named yet (name it in icon_sheets/LegendaryItems)
- 0078: units slot 2: legendary L126, not named yet (name it in icon_sheets/LegendaryItems)
- 0084: units slot 1: the level (10) read once or two ways ('LV.0', 'LV:10')
- 0090: units slot 1: legendary L123, not named yet (name it in icon_sheets/LegendaryItems)
- 0097: units slot 4: legendary L127, not named yet (name it in icon_sheets/LegendaryItems)
- 0107: units slot 1: legendary L128, not named yet (name it in icon_sheets/LegendaryItems)
- 0114: units slot 1: the level (10) read once or two ways ('LV.IO', 'Lv.10R')
- 0146: units slot 2: legendary L129, not named yet (name it in icon_sheets/LegendaryItems)
- 0150: units slot 3: legendary L123, not named yet (name it in icon_sheets/LegendaryItems)
- 0154: units slot 1: legendary L130, not named yet (name it in icon_sheets/LegendaryItems)
- 0161: units slot 2: legendary L130, not named yet (name it in icon_sheets/LegendaryItems)
- 0161: units slot 4: legendary L129, not named yet (name it in icon_sheets/LegendaryItems)
- 0194: units slot 1: legendary L126, not named yet (name it in icon_sheets/LegendaryItems)
- 0198: units slot 1: legendary L126, not named yet (name it in icon_sheets/LegendaryItems)
- 0261: units slot 2: legendary L127, not named yet (name it in icon_sheets/LegendaryItems)
- 0266: units slot 2: legendary L126, not named yet (name it in icon_sheets/LegendaryItems)
- 0266: units slot 3: the level (11) read once or two ways ('LV.T1', 'Lv.11')
- 0273: units slot 3: legendary L127, not named yet (name it in icon_sheets/LegendaryItems)
- 0001: 21 screens neither a fleet, ship nor report screen, left out (0001, 0277, 0278, 0279, 0280, 0281, 0282, 0321 ...)
- 0233: Dzta'madr: not in the report's fleet 5 list (cut off at its end?): row Rear, the list's last, guessed

