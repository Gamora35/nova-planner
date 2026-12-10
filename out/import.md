# Screenshots imported

By `python nsa.py import-fight photos/capture-2026-12-10-2314`. Each problem names the screenshot to look at; fix the loadout file by hand, then `python nsa.py import-fight <the same screenshots> --learn` keeps its item icons for next time.

## The fight report against (USSx)Backstabber

Written to data/fights/2026-12-10_Backstabber.json.

To check:

- our side: the result screen's lists have 36 ships of the 45 it counts (a list not opened, or cut at the bottom)
- the opponent: the result screen's lists have 31 ships of the 45 it counts (a list not opened, or cut at the bottom)
- the round log spans 18134 s, the longest survival is 141 s: the log may be cut short

## [USSx]Backstabber (0001-0499)

45 ships: fleet 1 9, fleet 2 9, fleet 3 9, fleet 4 9, fleet 5 9. Written to data/fights/loadouts/2026-12-10_Backstabber.json.

Legendary icons without a name: L140, on icon_sheets/new_2026-12-10_Backstabber.png. Name them in icon_sheets/LegendaryItems ("L123 = Russolo GC"), then `python3 nsa.py name-icons` writes the names into the loadouts and data/icons.json.

To check on the images:

- 0064: weapons slot 3: legendary L140, not named yet (name it in icon_sheets/LegendaryItems)
- 0064: weapons slot 3: the type (mis) by the icons it looks like and the accuracy (an icon not known yet, or like known ones of two types)
- 0082: armor slot 1: the level (1) read once or two ways ('OTiAT', 'LV1O')
- 0082: units slot 1: the level (1) read once or two ways ('LV.1O', 'LV.10')
- 0115: armor slot 2: the level (1) read once or two ways ('LV.1O', 'LV.10')
- 0115: armor slot 3: the level (10) read once or two ways ('OTiAT', 'LV.10')
- 0139: units slot 1: the level (14) read once or two ways ('LV.14', 'LV:11')
- 0146: armor slot 3: the level (10) read once or two ways ('OȚAT', 'LV.10')
- 0155: armor slot 2: the level (1) read once or two ways ('LV.1O', 'LV.10')
- 0160: armor slot 2: the level (1) read once or two ways ('LV.1O', 'LV.10')
- 0177: armor slot 1: the level (10) read once or two ways ('LV10', 'LV1O')
- 0195: units slot 2: the level (10) read once or two ways ('LV', 'Lv.10')
- 0219: armor slot 2: the level (1) read once or two ways ('LV.1O', 'LV.10')
- 0334: units slot 1: the level (10) read once or two ways ('LV.O', 'LV10')
- 0001: 167 screens neither a fleet, ship nor report screen, left out (0001, 0002, 0003, 0005, 0010, 0011, 0014, 0019 ...)
- 0082: Argo: not in the report's fleet 2 list (cut off at its end?): row Rear, guessed (where its hull or class is most in the loadouts)
- 0090: Apollo-Indus: not in the report's fleet 2 list (cut off at its end?): row Main, guessed (where its hull or class is most in the loadouts)
- 0106: Sceptrum: not in the report's fleet 2 list (cut off at its end?): row Main, guessed (where its hull or class is most in the loadouts)
- 0115: Sceptrum: not in the report's fleet 2 list (cut off at its end?): row Main, guessed (where its hull or class is most in the loadouts)
- 0131: Mechanical: not in the report's fleet 2 list (cut off at its end?): row Front, guessed (where its hull or class is most in the loadouts)
- 0231: Lam: not in the report's fleet 5 list (cut off at its end?): row Rear, the list's last, guessed
- 0310: Vida: not in the report's fleet 4 list (cut off at its end?): row Front, guessed (where its hull or class is most in the loadouts)
- 0319: Vida: not in the report's fleet 4 list (cut off at its end?): row Front, guessed (where its hull or class is most in the loadouts)
- 0326: Vida: not in the report's fleet 4 list (cut off at its end?): row Front, guessed (where its hull or class is most in the loadouts)
- 0341: Gloon: not in the report's fleet 4 list (cut off at its end?): row Main, guessed (where its hull or class is most in the loadouts)
- 0350: Kthaw'keth: not in the report's fleet 4 list (cut off at its end?): row Front, guessed (where its hull or class is most in the loadouts)
- 0356: Dygra: not in the report's fleet 4 list (cut off at its end?): row Front, guessed (where its hull or class is most in the loadouts)
- 0365: Kthaw'keth: not in the report's fleet 4 list (cut off at its end?): row Front, guessed (where its hull or class is most in the loadouts)
- 0373: Lam: not in the report's fleet 4 list (cut off at its end?): row Front, guessed (where its hull or class is most in the loadouts)

