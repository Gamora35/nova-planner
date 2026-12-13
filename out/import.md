# Screenshots imported

By `python nsa.py import-fight photos/capture-2026-12-12-1054/{0001..0518}.png` (our attack on BudvaD31: its loadout and report). Each problem names the screenshot to look at; fix the loadout file by hand, then `python nsa.py import-fight <the same screenshots> --learn` keeps its item icons for next time.

## The fight report against (USSx)BudvaD31

Written to data/fights/2026-12-12_BudvaD31.json.

To check:

- Fleet 2, Troy (Rear): no life read from Smart Analysis (Time of Survival)
- Fleet 2, Trav (Rear): no damage read from Smart Analysis (Damage Dealt)
- Fleet 4, Nebula (Front): no life read from Smart Analysis (Time of Survival)
- Fleet 4, Gloon (Front): no damage read from Smart Analysis (Damage Dealt)
- our side: the result screen's lists have 44 ships of the 45 it counts (a list not opened, or cut at the bottom)
- the opponent: the result screen's lists have 44 ships of the 45 it counts (a list not opened, or cut at the bottom)

## [USSx]BudvaD31 (0001-0518)

45 ships: fleet 1 9, fleet 2 9, fleet 3 9, fleet 4 9, fleet 5 9. Written to data/fights/loadouts/2026-12-12_BudvaD31.json.

Legendary icons without a name: L141, on icon_sheets/new_2026-12-12_BudvaD31.png. Name them in icon_sheets/LegendaryItems ("L123 = Russolo GC"), then `python3 nsa.py name-icons` writes the names into the loadouts and data/icons.json.

To check on the images:

- 0027: units slot 2: the level (9) read once or two ways ('LV.', 'Lv.9')
- 0054: units slot 2: the level (10) read once or two ways ('1 LV', 'Lv.10')
- 0105: the class: 'DD DestroyerR'
- 0105: weapons slot 1: legendary L141, not named yet (name it in icon_sheets/LegendaryItems)
- 0105: weapons slot 1: the type (kin) by the icons it looks like and the accuracy (an icon not known yet, or like known ones of two types)
- 0156: units slot 1: the level (10) read once or two ways ('Lv.1', 'LV.10')
- 0001: 166 screens neither a fleet, ship nor report screen, left out (0001, 0002, 0003, 0005, 0006, 0009, 0010, 0013 ...)
- 0342: Tigris: not in the report's fleet 5 list (cut off at its end?): row Main, the list's last, guessed

## The fight report of BudvaD31's attack on us (frames 0519-0920: its report and replay from the event's report list)

Written to out/import/, then filed as data/fights/2026-12-12_BudvaD31-defence.json (its rounds and a copy of the loadout beside it).

To check:

- Fleet 4, Athena (Rear): no life read from Smart Analysis (Time of Survival)
- our side: the result screen's lists have 44 ships of the 45 it counts (a list not opened, or cut at the bottom)
- the opponent: the result screen's lists have 38 ships of the 45 it counts (a list not opened, or cut at the bottom)
- the round log spans 261 s, the longest survival is 276 s: the log may be cut short
- the opponent's fleet 4 (hilT): its ships not read from the result screen (open it there)

Checked by hand (Dec 12): Tigris is their Fleet 5's fourth Main ship (the fleet screen shows four in Main); the unit levels of 0027, 0054 and 0156 are as read; the defence report's opponent fleets 3-5 set from the attack's lists ("hilT" was their Fleet 4 read twice).
