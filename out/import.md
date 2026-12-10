# Screenshots imported

By `python nsa.py import-fight photos/capture-2026-12-10-1203`. Each problem names the screenshot to look at; fix the loadout file by hand, then `python nsa.py import-fight <the same screenshots> --learn` keeps its item icons for next time.

## [USSX]llicariusil (0001-0439)

43 ships: fleet 1 8, fleet 2 9, fleet 3 8, fleet 4 9, fleet 5 9. Written to data/fights/loadouts/2026-12-10_llicariusil.json.

Legendary icons without a name: L136, on icon_sheets/new_2026-12-10_llicariusil.png. Name them in icon_sheets/LegendaryItems ("L123 = Russolo GC"), then `python3 nsa.py name-icons` writes the names into the loadouts and data/icons.json.

To check on the images:

- 0054: hull 'Fury Zelos' is not a known hull
- 0079: weapons slot 3: legendary L136, not named yet (name it in icon_sheets/LegendaryItems)
- 0079: units slot 2: the level (20) read once or two ways ('', 'LV:20')
- 0079: units slot 5: the level (20) read once or two ways ('620', 'LV:20')
- 0079: weapons slot 3: the type (mis) by the icons it looks like and the accuracy (an icon not known yet, or like known ones of two types)
- 0170: units slot 2: the level (1) read once or two ways ('LV.', 'Lv.1')
- 0182: units slot 1: the level (1) read once or two ways ('1', 'LV. 1')
- 0201: units slot 1: the level (1) read once or two ways ('LV.', 'Lv.1')
- 0218: units slot 1: the level (1) read once or two ways ('1', 'LV 1')
- 0218: units slot 3: the level (1) read once or two ways ('LV.', 'Lv.1')
- 0299: armor slot 3: the level (1) read once or two ways ('LVA1', 'LV.11')
- 0353: armor slot 3: the level (11) read once or two ways ('TLiAT', 'LV.11')
- 0362: weapons slot 4: the type (mis) by the icons it looks like and the accuracy (an icon not known yet, or like known ones of two types)
- 0002: 154 screens neither a fleet, ship nor report screen, left out (0002, 0007, 0008, 0009, 0011, 0012, 0017, 0018 ...)
- 0135: Posvist: not in the report's fleet 5 list (cut off at its end?): row Rear, the list's last, guessed

