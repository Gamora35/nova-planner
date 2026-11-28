# Ship items: what the game has

Made 2026-11-20 17:22 from data/item_catalog.json, data/item_wiki.json (the wiki tables of allItems.md) and data/items.json: run `python items_overview.py` again after either changes.

Each table is one slot type, best rate first, every item from rate 80 up with its stats at its top level (level 30). **Rate** is the item score; promotions go up the ladder 100 → 125 → 156 → 195 → 244. **You** is how many you hold and their levels. ~ marks an item the wiki gave one value per stat for, without saying the level (guessed). * marks an item skill the planner doesn't model. Rate 65 (blue, levels to 20) and manufactured items (rate 23 and below) are in data/item_wiki.json only, as are the X-size items and weapon arrays.

## Promotion ladder

Molten Alloy per promotion (costs.json `conversion`); the Fluid and Hyperfluid in the item come back, the alloy doesn't.

| From → to | Engine S / M / L | Weapons S / M / L | Armor S / M / L | Units S / M / L |
|---|---|---|---|---|
| 100 → 125 | 60 / 180 / 300 | 30 / 90 / 150 | 30 / 90 / 150 | 30 / 90 / 150 |
| 125 → 156 (closed) | 100 / 300 / 500 | 50 / 150 / 250 | 50 / 150 / 250 | 50 / 150 / 250 |
| 156 → 195 (closed) | – / 360 / 600 | – / 180 / 300 | – / 180 / 300 | – / 180 / 300 |
| 195 → 244 (closed) | – / 480 / 800 | – / 240 / 400 | – / 240 / 400 | – / 240 / 400 |

Your server opens promotions up to 125 now (costs.json `open_to`); the closed steps are listed for when they open.

Promoting the 164 items fitted in Fleets 1-3 that can still go up, as far as 125 (open now), takes about **16,530 alloy**: Engine 4,380, Weapons 6,150, Armor 3,150, Units 2,850.

Promoting the 230 items fitted in Fleets 1-3 that can still go up, to the top of the ladder, takes about **143,920 alloy**: Engine 36,880, Weapons 51,680, Armor 31,880, Units 23,480.

## Engine

### Engines, large

| Rate | Item | At top level | Energy | Where from | You |
|---|---|---|---|---|---|
| 488 | Annihilation Drive AE~* | HP 154,340, evasion 3,900 | 1,500 | Navigator Race (468 tokens); Power Consolidation: increases ship Attack by 85% |  |
| 488 | Dyson Propulsion AE~* | HP 154,340, evasion 3,900 | 1,500 | Navigator Race (468 tokens); Supreme Structure: increases ship HP by 50% |  |
| 390 | Crimson Thruster AE~* | HP 129,958, evasion 3,600 | 1,400 | Navigator Race (? tokens); Supreme Structure: increases ship HP by 45% |  |
| 390 | Kernel II AE~* | HP 129,958, evasion 3,600 | 1,400 | Navigator Race (375 tokens); Power Consolidation: increases ship Attack by 70% |  |
| 312 | Heavy Propeller II AE* | HP 108,467, evasion 3,300 | 1,290 | Navigator Race (300 tokens); Power Consolidation: increases ship Attack by 50% |  |
| 312 | Honeysuckle AE* | HP 108,467, evasion 3,400 | 1,290 | Navigator Race (? tokens); Supreme Structure: increases ship HP by 40% |  |
| 250 | Micro Impetus AE | HP 90,810, evasion 3,300 | 880 |  |  |
| 250 | Vertex Propeller QE* | HP 90,810, evasion 3,300 | 660 | Navigator Race (? tokens); Supreme Structure: increases ship HP by 35% |  |
| 244 | Kavris AE~ | HP 128,616, evasion 3,700 | 1,400 | component production (singularity season pass 3+) |  |
| 200 | Baseline Thurster AE~* | HP 75,675, evasion 3,200 | 640 | Navigator Race Exchange (200 tokens); Power Consolidation: increases ship Attack by 30% |  |
| 200 | Snow Finch AE~* | HP 75,675, evasion 3,200 | 640 | Navigator Race reward (Exchange ?); Supreme Structure: increases ship HP by 30% |  |
| 195 | Jackdaw AE | HP 108,107, evasion 3,400 | 1,290 | Component Production |  |
| 156 | Ovata AE | HP 90,810, evasion 3,200 | 880 | Component Production |  |
| 125 | Kassák PE | HP 75,675, evasion 3,100 | 640 | Component production & BM search | 1 (Lv 12) |
| 100 | Caelum AE | HP 50,464, evasion 3,000 | 430 | Component production & BM search | 7 (Lv 10–14) |
| 80 | Janus PE | HP 41,163, evasion 2,950 | 340 | Component production & BM search | 13 (Lv 1–10) |

### Engines, medium

| Rate | Item | At top level | Energy | Where from | You |
|---|---|---|---|---|---|
| 488 | Recursive Drive AE~* | HP 92,619, evasion 3,900 | 1,080 | Navigator Race shop exchange (325 tokens); Supreme Structure: increases ship HP by 50% |  |
| 488 | Resonant Propulsion AE~* | HP 92,619, evasion 3,900 | 1,080 | Navigator Race shop exchange (325 tokens); Power Consolidation: increases ship Attack by 85% |  |
| 390 | Fushion Propelling AE~* | HP 77,821, evasion 3,600 | 960 | Navigator Race (365 tokens); Supreme Structure: increases ship HP by 45% |  |
| 390 | Kernel I AE~* | HP 77,821, evasion 3,600 | 960 | Navigator Race (260 tokens); Power Consolidation: increases ship Attack by 70% |  |
| 312 | Calamus AE* | HP 65,079, evasion 3,400 | 800 | Navigator Race (295 tokens); Supreme Structure: increases ship HP by 40% |  |
| 312 | Heavy Propeller I AE* | HP 65,079, evasion 3,300 | 920 | Navigator Race (210 tokens); Power Consolidation: increases ship Attack by 50% |  |
| 250 | Array Thruster AE | HP 54,482, evasion 3,300 | 620 |  |  |
| 250 | Rhodiola Rosea AE* | HP 54,482, evasion 3,300 | 620 | Navigator Race (? tokens); Supreme Structure: increases ship HP by 35% |  |
| 244 | Vexar AE~ | HP 77,170, evasion 3,700 | 1,000 | component production (singularity season pass 3+) |  |
| 200 | Impulse Propelling AE~* | HP 45,405, evasion 3,200 | 400 | Navigator Race (140 tokens); Power Consolidation: increases ship Attack by 30% |  |
| 200 | Orion AE~* | HP 45,405, evasion 3,200 | 400 | Navigator Race (195 tokens); Supreme Structure: increases ship HP by 30% |  |
| 195 | Sturnus AE | HP 65,079, evasion 3,400 | 920 | Component Production |  |
| 156 | Stachytarpheta AE | HP 54,482, evasion 3,200 | 620 | Component production & BM search |  |
| 125 | Feininger PE | HP 45,408, evasion 3,100 | 450 | Component production & BM search | 3 (Lv 11–17) |
| 110 | Triangulum Australe AE | HP 37,846, evasion 2,980 | 360 |  | 1 (Lv 10) |
| 100 | Coma AE | HP 30,277, evasion 2,880 | 300 | Component production & BM search | 18 (Lv 4–20) |
| 80 | Aries PE | HP 24,690, evasion 2,830 | 250 | BM search | 14 (Lv 1–10) |

### Engines, small

| Rate | Item | At top level | Energy | Where from | You |
|---|---|---|---|---|---|
| 156 | Humpback AE | HP 27,241, evasion 3,200 | 415 | Component Production |  |
| 125 | Redbud AE | HP 24,189, evasion 3,100 | 280 | Component production & BM search |  |
| 100 | Grus AE | HP 10,094, evasion 2,760 | 220 | component production & BM search | 12 (Lv 1–12) |
| 80 | Mimas PE | HP 8,233, evasion 2,710 | 155 | BM search | 8 (Lv 1) |

## Weapons

### Kinetic weapons, large

| Rate | Item | At top level | Energy | Where from | You |
|---|---|---|---|---|---|
| 488 | Vector Projection GC~* | 17,722/s (17,722 every 1 s), acc 4,200, pen 40% | 88 | Navigator Race (188 tokens); Battle Rending: 25% chance to deal 200% damage |  |
| 390 | Nightingale SC~* | 11,884/s (35,652 every 3 s), acc 4,000, pen 35% | 88 | Navigator Race (150 tokens); Battle Rending: 25% chance to deal 200% damage |  |
| 366 | Corrosion Projection GC~ | 14,954/s (14,954 every 1 s), acc 4,200, pen 40% | 88 | Navigator Race (131 tokens) |  |
| 312 | Smasher SC~* | 8,798/s (26,394 every 3 s), acc 3,700, pen 40% | 75 | Navigator Race (120 token); Battle Rending: 25% chance to deal 200% damage |  |
| 290 | Projector AIC~ | 10,031/s (30,093 every 3 s), acc 4,000, pen 35% | 88 | Navigator Race (105 tokens) |  |
| 250 | Basic Obliteration NRG~ | 10,678/s (21,356 every 2 s), acc 2,000, pen 40% | 75 | Navigator Race (? tokens) |  |
| 244 | Black Pomfret GC | 9,678/s (19,355 every 2 s), acc 3,800, pen 35% | 89 | Industrial research Reaper (190 fragments) |  |
| 244 | Vares II GC~ | 9,369/s (9,369 every 1 s), acc 4,200, pen 40% | 88 |  |  |
| 235 | Egret GC~ | 7,424/s (22,273 every 3 s), acc 3,500, pen 35% | 75 | Navigator Race (84 tokens) |  |
| 200 | Ophiuchus GC~* | 6,325/s (18,976 every 3 s), acc 2,500, pen 30% | 50 | Navigator Race (80 tokens); Battle Rending: 25% chance to deal 200% damage |  |
| 195 | Steppe Eagle GC | 6,823/s (6,823 every 1 s), acc 4,100, pen 35% | 84 | Component Production |  |
| 190 | Exact Rupture NRG~ | 9,010/s (18,021 every 2 s), acc 2,000, pen 40% | 75 |  |  |
| 160 | Bettencourt GC | 7,054/s (14,107 every 2 s), acc 2,000, pen 35% | 65 | Poseidon Industrial Research |  |
| 156 | Phlogopite SC | 5,296/s (10,592 every 2 s), acc 3,400, pen 35% | 75 | Star Genesis exchange |  |
| 156 | Sphene GC | 5,788/s (5,788 every 1 s), acc 2,800, pen 35% | 75 | Star Genesis exchange |  |
| 150 | Serpens GC~ | 5,337/s (16,012 every 3 s), acc 2,500, pen 30% | 50 | Navigator Race (56 tokens) |  |
| 125 | Gabo GC | 4,730/s (4,730 every 1 s), acc 2,500, pen 35% | 65 | Matrix Black Market search |  |
| 110 | Calamity Bringer GC | 3,677/s (11,031 every 3 s), acc 2,500, pen 30% | 56 |  |  |
| 100 | Corvus GC | 3,063/s (6,126 every 2 s), acc 3,000, pen 30% | 50 | Black Market search | 3 (Lv 10) |
| 100 | Tethys GC | 3,678/s (3,678 every 1 s), acc 2,000, pen 30% | 50 | Black Market search | 5 (Lv 10–11) |
| 80 | Chernebog CG | 2,497/s (4,994 every 2 s), acc 2,940, pen 30% | 45 | Black Market search | 4 (Lv 1–3) |
| 80 | Morskoy Tsar CG | 3,003/s (3,003 every 1 s), acc 1,950, pen 30% | 45 | Black Market search | 13 (Lv 1–10) |

### Kinetic weapons, medium

| Rate | Item | At top level | Energy | Where from | You |
|---|---|---|---|---|---|
| 290 | Golden Bough GC~ | 6,555/s (6,555 every 1 s), acc 4,100, pen 40% | 53 | Christmas Weapon Selection Crate |  |
| 244 | Vares I GC | 5,597/s (5,597 every 1 s), acc 4,200, pen 40% | 53 | Component Production |  |
| 235 | Mistletoe GC~ | 4,791/s (4,791 every 1 s), acc 3,700, pen 40% | 45 | Christmas Weapon Selection Crate |  |
| 195 | Kestrel GC | 4,101/s (4,101 every 1 s), acc 4,100, pen 35% | 50 | Component Production |  |
| 190 | Holly GC~ | 3,664/s (3,664 every 1 s), acc 3,400, pen 40% | 39 | Christmas Weapon Selection Crate |  |
| 156 | Olivine GC | 3,473/s (3,473 every 1 s), acc 2,800, pen 35% | 45 | Star Genesis exchange |  |
| 125 | Hofmann GC | 3,374/s (6,747 every 2 s), acc 2,000, pen 35% | 39 | Matrix Black Market search |  |
| 125 | Kowal GC | 2,831/s (2,831 every 1 s), acc 2,500, pen 35% | 39 | Matrix Black Market search |  |
| 110 | Pale Ripper GC* | 2,006/s (6,018 every 3 s), acc 2,500, pen 35% | 34 | Limited Black Market search: Fury Zelos; Penetrating Strike: 15% Resistance penetration for this weapon in combat |  |
| 100 | Cancer GC | 2,206/s (2,206 every 1 s), acc 1,850, pen 30% | 30 | Black Market search | 19 (Lv 1–13) |
| 100 | Leo GC | 1,844/s (3,688 every 2 s), acc 2,820, pen 30% | 30 | Black Market search | 6 (Lv 1–12) |
| 80 | Augsburg CG | 1,801/s (1,801 every 1 s), acc 1,800, pen 30% | 27 | Black Market search | 8 (Lv 1–10) |
| 80 | Ingolstadt CG | 1,502/s (3,003 every 2 s), acc 2,760, pen 30% | 27 | Black Market search | 3 (Lv 1–8) |

### Kinetic weapons, small

| Rate | Item | At top level | Energy | Where from | You |
|---|---|---|---|---|---|
| 156 | Zirconite GC | 1,157/s (1,157 every 1 s), acc 2,800, pen 35% | 15 | Star Genesis exchange |  |
| 125 | Russolo GC | 1,128/s (2,257 every 2 s), acc 2,000, pen 35% | 13 | Matrix Black Market search | 1 (Lv 10) |
| 100 | Lyra GC | 613/s (1,226 every 2 s), acc 2,640, pen 30% | 10 | Black Market search | 3 (Lv 10–11) |
| 100 | Rhea GC | 735/s (735 every 1 s), acc 1,700, pen 30% | 10 | Black Market search | 7 (Lv 10–14) |
| 80 | Dione CG | 500/s (1,000 every 2 s), acc 2,580, pen 30% | 9 | Black Market search | 7 (Lv 8–10) |
| 80 | Enceladus CG | 600/s (600 every 1 s), acc 1,650, pen 30% | 9 | Black Market search | 15 (Lv 2–10) |

### Laser weapons, large

| Rate | Item | At top level | Energy | Where from | You |
|---|---|---|---|---|---|
| 488 | Helium Flash Pulse GRG~* | 13,905/s (41,714 every 3 s), acc 7,000, pen 25% | 88 | Navigator Race (188 tokens); Battle Rending: 25% chance to deal 200% damage |  |
| 390 | Bee-eater SL~* | 9,047/s (18,094 every 2 s), acc 7,200, pen 20% | 88 | Navigator Race (150 tokens); Battle Rending: 25% chance for 200% damage |  |
| 366 | Dissolution Pulse GRG~ | 11,734/s (35,202 every 3 s), acc 7,000, pen 25% | 88 | Navigator Race (131 tokens) |  |
| 312 | Rectifier SL~* | 4,926/s (19,704 every 4 s), acc 7,200, pen 25% | 75 | Navigator Race (120 tokens); Battle Rending: 25% chance for 200% damage |  |
| 290 | Decomposer AIL~ | 7,628/s (15,257 every 2 s), acc 7,200, pen 20% | 88 | Navigator Race (105 tokens) |  |
| 250 | Hornbill GRG* | 4,102/s (16,407 every 4 s), acc 7,000, pen 25% | 75 | Navigator Race (? tokens); Battle Rending: 25% chance for 200% damage |  |
| 244 | Kordak II GRG | 7,771/s (31,083 every 4 s), acc 6,300, pen 25% | 88 |  |  |
| 235 | Melting Strike TA~ | 4,158/s (16,630 every 4 s), acc 7,200, pen 25% | 75 | Navigator Race (84 tokens) |  |
| 200 | Pollux GRG~* | 2,733/s (8,200 every 3 s), acc 7,000, pen 20% | 50 | Navigator Race (80 tokens); Battle Rending: 25% chance for 200% damage |  |
| 195 | Rooivalk GRG | 4,920/s (14,759 every 3 s), acc 6,900, pen 20% | 84 | Component Production |  |
| 190 | Hobby GRG~ | 3,068/s (12,271 every 4 s), acc 7,000, pen 25% | 75 |  |  |
| 190 | Ion Recursion TA | 3,973/s (19,866 every 5 s), acc 7,200, pen 20% | 80 | Hestia Industrial Research |  |
| 156 | Biotite SB | 3,552/s (14,207 every 4 s), acc 6,200, pen 20% | 75 | Star Genesis exchange |  |
| 156 | Moonstone GRG | 2,755/s (8,265 every 3 s), acc 6,700, pen 20% | 75 | Star Genesis exchange |  |
| 150 | Castor GRG~ | 2,306/s (6,919 every 3 s), acc 7,000, pen 20% | 50 | Navigator Race (56 tokens) |  |
| 125 | Rothko GRG | 2,166/s (8,663 every 4 s), acc 7,000, pen 20% | 65 | Matrix Black Market search | 2 (Lv 20–21) |
| 125 | Tatlin GRG | 2,304/s (6,911 every 3 s), acc 6,500, pen 20% | 65 | Matrix Black Market search | 1 (Lv 11) |
| 110 | Clotho GRG | 1,854/s (3,708 every 2 s), acc 6,000, pen 15% | 56 | Limited Black Market search | 1 (Lv 12) |
| 110 | Dying Breath PL | 1,699/s (5,098 every 3 s), acc 7,500, pen 15% | 45 | Limited Black Market search: Agony Hecate |  |
| 110 | Lethal Fusion GRG | 1,710/s (8,548 every 5 s), acc 6,500, pen 15% | 56 | Limited Black Market search: Zeus |  |
| 100 | Canes Venatici GRG | 1,349/s (5,397 every 4 s), acc 7,500, pen 15% | 50 | Black Market search | 4 (Lv 12) |
| 100 | Iapetus GRG | 1,554/s (4,663 every 3 s), acc 6,500, pen 15% | 50 | Black Market search | 2 (Lv 10–12) |
| 80 | Ognebog PL | 1,102/s (4,409 every 4 s), acc 7,420, pen 15% | 45 | Black Market search | 9 (Lv 10–12) |
| 80 | Perun PL | 1,270/s (3,809 every 3 s), acc 6,430, pen 15% | 45 | Black Market search | 8 (Lv 1–12) |

### Laser weapons, medium

| Rate | Item | At top level | Energy | Where from | You |
|---|---|---|---|---|---|
| 290 | Rainbow GRG~ | 4,715/s (14,145 every 3 s), acc 6,900, pen 25% | 53 | Christmas Weapon Selection Crate |  |
| 244 | Kordak I GRG | 4,658/s (18,631 every 4 s), acc 6,300, pen 25% | 53 | Component production |  |
| 235 | Reindeer GRG~ | 3,207/s (9,622 every 3 s), acc 6,700, pen 25% | 45 | Christmas Weapon Selection Crate |  |
| 195 | Spilornis GRG | 2,952/s (8,855 every 3 s), acc 6,900, pen 20% | 50 | Component Production |  |
| 190 | Fir GRG~ | 2,198/s (6,593 every 3 s), acc 6,500, pen 25% | 39 | Christmas Weapon Selection Crate |  |
| 160 | Holzer GRG | 1,626/s (6,505 every 4 s), acc 7,000, pen 20% | 39 | Apollo Industrial Research |  |
| 156 | Onyx GRG | 2,013/s (6,038 every 3 s), acc 6,700, pen 20% | 45 | Star Genesis exchange |  |
| 125 | Pollock GRG | 1,382/s (4,146 every 3 s), acc 6,500, pen 20% | 39 | Matrix Black Market search | 8 (Lv 12–30) |
| 110 | Starburst GRG | 1,112/s (2,225 every 2 s), acc 5,850, pen 15% | 33 | Limited Black Market search: Argo | 2 (Lv 30) |
| 100 | Capricornus GRG | 810/s (3,238 every 4 s), acc 7,270, pen 15% | 30 | Black Market search | 4 (Lv 10–14) |
| 100 | Gemini GRG | 935/s (2,805 every 3 s), acc 6,300, pen 15% | 30 | Black Market search | 7 (Lv 1–12) |
| 80 | Svarozhich PL | 658/s (2,632 every 4 s), acc 7,200, pen 15% | 27 | Black Market search | 6 (Lv 1–10) |
| 80 | Svetovid PL | 761/s (2,282 every 3 s), acc 6,240, pen 15% | 27 | Black Market search | 15 (Lv 1–11) |

### Laser weapons, small

| Rate | Item | At top level | Energy | Where from | You |
|---|---|---|---|---|---|
| 156 | Celestite GRG | 671/s (2,012 every 3 s), acc 6,700, pen 20% | 15 | Star Genesis exchange |  |
| 125 | Rouault GRG | 433/s (1,731 every 4 s), acc 7,000, pen 20% | 13 | Matrix Black Market search | 11 (Lv 10–30) |
| 100 | Monoceros GRG | 270/s (1,078 every 4 s), acc 7,040, pen 15% | 10 | Black Market search | 1 (Lv 13) |
| 100 | Phoebe GRG | 311/s (934 every 3 s), acc 6,100, pen 15% | 10 | Black Market search | 1 (Lv 30) |
| 80 | Hyperion PL | 254/s (762 every 3 s), acc 6,050, pen 15% | 9 | Black Market search | 8 (Lv 10–19) |
| 80 | Konstanz PL | 220/s (879 every 4 s), acc 6,980, pen 15% | 9 | Black Market search | 5 (Lv 10–12) |

### Missile weapons, large

| Rate | Item | At top level | Energy | Where from | You |
|---|---|---|---|---|---|
| 488 | Overlimit Guidance AM~* | 9,130/s (82,166 every 9 s), acc 5,500, pen 60% | 88 | Navigator Race (188 tokens); Battle Rending: 25% chance to deal 200% damage |  |
| 390 | Jaeger SM~* | 11,654/s (58,270 every 5 s), acc 4,900, pen 55% | 88 | Navigator Race (150 tokens); Battle Rending: 25% chance for 200% damage |  |
| 366 | Hive Guidance AM~ | 7,704/s (69,338 every 9 s), acc 5,500, pen 60% | 88 | Navigator Race (131 tokens) |  |
| 312 | Verifier SM~* | 7,845/s (39,225 every 5 s), acc 4,400, pen 60% | 75 | Navigator Race (120 tokens); Battle Rending: 25% chance for 200% damage |  |
| 290 | Extremity AIM~ | 9,814/s (49,069 every 5 s), acc 4,900, pen 55% | 88 | Navigator Race (105 tokens) |  |
| 250 | Zenith Force QM~* | 4,820/s (33,743 every 7 s), acc 4,800, pen 50% | 65 | Navigator Race (? tokens); Battle Rending: 25% chance for 200% damage |  |
| 244 | Oshanta II AM | 7,963/s (55,740 every 7 s), acc 6,000, pen 60% | 88 | component production (singularity season pass 3+) |  |
| 244 | Redfin AM | 8,114/s (48,686 every 6 s), acc 5,300, pen 55% | 89 | Blood Raven Industrial Research (Singularity) needs 180 fragments |  |
| 235 | Swiftlet AM~ | 6,620/s (33,099 every 5 s), acc 4,200, pen 60% | 75 | Navigator Race (84 tokens) |  |
| 200 | Chachalaca AM~* | 4,349/s (21,744 every 5 s), acc 4,000, pen 30% | 50 | Navigator Race (80 tokens); Battle Rending: 25% chance for 200% damage |  |
| 195 | Fregatidae AM~ | 5,942/s (35,652 every 6 s), acc 5,200, pen 55% | 84 | Component Production |  |
| 190 | Explosive Swarm QM | 5,634/s (28,169 every 5 s), acc 4,400, pen 55% | 80 | Hermes Industrial Research |  |
| 190 | Frame Leap QM~ | 4,068/s (28,475 every 7 s), acc 4,800, pen 50% | 65 | Arms race reward |  |
| 156 | Lazurite AM | 4,135/s (33,083 every 8 s), acc 5,000, pen 55% | 75 | Star Genesis exchange |  |
| 150 | Golden Eagle AM~ | 3,670/s (18,351 every 5 s), acc 4,000, pen 30% | 50 | Navigator Race exchange (56 tokens) |  |
| 125 | Pevsner AM | 3,102/s (18,614 every 6 s), acc 4,500, pen 55% | 65 | Matrix Black Market search | 1 (Lv 1) |
| 125 | Schmidt AM | 3,389/s (16,944 every 5 s), acc 4,000, pen 55% | 65 | Matrix Black Market search |  |
| 110 | Anaconda AM | 2,108/s (14,755 every 7 s), acc 4,800, pen 65% | 56 | Limited Black Market search: Labarum |  |
| 110 | Typhoon AM | 2,528/s (12,642 every 5 s), acc 4,000, pen 50% | 56 | Limited Black Market search: Troy |  |
| 100 | Antaeus AM | 2,248/s (20,233 every 9 s), acc 4,500, pen 65% | 50 | Limited Black Market search: Antu'valu | 2 (Lv 11) |
| 100 | Miranda AM | 2,298/s (13,791 every 6 s), acc 4,000, pen 50% | 50 | Black Market search | 3 (Lv 10) |
| 100 | Umbriel AM | 1,835/s (14,682 every 8 s), acc 5,000, pen 50% | 50 | Black Market search | 1 (Lv 1) |
| 80 | Ariel PM | 1,502/s (12,019 every 8 s), acc 4,950, pen 50% | 45 | Black Market search | 4 (Lv 1–10) |
| 80 | Svarog PM | 1,874/s (11,243 every 6 s), acc 3,960, pen 50% | 45 | Black Market search | 4 (Lv 1–10) |

### Missile weapons, medium

| Rate | Item | At top level | Energy | Where from | You |
|---|---|---|---|---|---|
| 290 | Asterism AM | 5,896/s (29,480 every 5 s), acc 4,900, pen 60% | 53 | Christmas Weapon Selection Crate |  |
| 244 | Oshanta I AM | 4,775/s (33,428 every 7 s), acc 6,000, pen 60% | 53 | component production (singularity season pass 3+) |  |
| 235 | Defroster AM~ | 4,309/s (21,544 every 5 s), acc 4,400, pen 60% | 45 | Christmas Weapon Selection Crate |  |
| 195 | Gyrfalcon AM | 3,565/s (21,391 every 6 s), acc 5,200, pen 55% | 50 | Component Production |  |
| 190 | Sleet AM~ | 3,251/s (16,254 every 5 s), acc 4,000, pen 60% | 39 | Christmas Weapon Selection Crate |  |
| 156 | Garnet AM~ | 2,477/s (19,819 every 8 s), acc 5,000, pen 55% | 45 | Star Genesis exchange |  |
| 125 | Hicks AM | 2,037/s (10,187 every 5 s), acc 4,000, pen 55% | 39 | Matrix Black Market search | 2 (Lv 10) |
| 125 | Severini AM | 1,861/s (11,165 every 6 s), acc 4,500, pen 55% | 39 | Matrix Black Market search |  |
| 120 | Storm of Dread AM | 1,472/s (13,245 every 9 s), acc 4,500, pen 60% | 30 | Limited Black Market search: Nox |  |
| 100 | Columba AM | 1,379/s (8,273 every 6 s), acc 3,880, pen 50% | 30 | Black Market search | 8 (Lv 5–12) |
| 100 | Eridanus AM | 1,105/s (8,843 every 8 s), acc 4,850, pen 50% | 30 | Black Market search | 5 (Lv 5–12) |
| 80 | Devana PM | 1,127/s (6,762 every 6 s), acc 3,840, pen 50% | 27 | Black Market search | 5 (Lv 1–12) |
| 80 | Dodola PM | 898/s (7,184 every 8 s), acc 4,800, pen 50% | 27 | Black Market search | 8 (Lv 1) |

### Missile weapons, small

| Rate | Item | At top level | Energy | Where from | You |
|---|---|---|---|---|---|
| 156 | Fluorite AM | 824/s (6,593 every 8 s), acc 5,000, pen 55% | 15 | Star Genesis exchange |  |
| 125 | Delvaux AM | 620/s (3,717 every 6 s), acc 4,500, pen 55% | 13 | Matrix Black Market search |  |
| 100 | Apus PM | 252/s (2,018 every 8 s), acc 4,650, pen 50% | 10 | Black Market search | 4 (Lv 1–10) |
| 100 | Camelopardalis AM | 460/s (2,758 every 6 s), acc 3,760, pen 50% | 10 | Black Market search | 3 (Lv 10) |
| 100 | Fornax AM | 368/s (2,942 every 8 s), acc 4,700, pen 50% | 10 | Black Market search | 5 (Lv 5–12) |
| 80 | Perperuna PM | 374/s (2,242 every 6 s), acc 3,720, pen 50% | 9 | Black Market search | 6 (Lv 1–10) |

## Armor

### Armor plates, large

| Rate | Item | At top level | Energy | Where from | You |
|---|---|---|---|---|---|
| 390 | Density QA~ | HP 281,385, armor 1,008 | 70 | Nova Cooperation Agreement event |  |
| 312 | BedRock II QA~ | HP 223,666, armor 889 | 60 | +HP -Armor Nova Cooperation Agreement event |  |
| 250 | Crimson Plate II QA~ | HP 179,726, armor 697 | 52 | +HP -Armor Nova Cooperation Agreement event |  |
| 244 | Fecalo QA | HP 173,086, armor 663 | 78 | component production (singularity season pass 3+) +HP version |  |
| 244 | Kruvis II QA | HP 84,082, armor 1,249 | 78 | component production (singularity season pass 3+) |  |
| 195 | Ghost Shark QA | HP 73,604, armor 1,092 | 70 | Balanced Component Production |  |
| 195 | Snow Goose QA | HP 155,643, armor 594 | 70 | +HP variant Component Production |  |
| 156 | Boxwood QA | HP 65,585, armor 973 | 60 | Balanced Star Genesis exchange |  |
| 156 | Self-organized Defense QA | HP 117,714, armor 467 | 60 | +HP -Armor Star Genesis exchange |  |
| 125 | Huelsenbeck QA | HP 52,555, armor 782 | 52 | Balanced | 3 (Lv 17–20) |
| 100 | Nix QA | HP 31,637, armor 671 | 40 | -HP +Armor | 1 (Lv 23) |
| 100 | Proteus QA | HP 42,048, armor 564 | 40 | Balanced | 5 (Lv 10–13) |
| 100 | Volans QA | HP 57,675, armor 402 | 40 | +HP -Armor |  |
| 80 | Ognyena NA | HP 47,049, armor 328 | 35 | +HP -Armor | 6 (Lv 1–10) |
| 80 | Zizilia NA | HP 34,299, armor 459 | 35 | Balanced | 8 (Lv 1–10) |

### Armor plates, medium

| Rate | Item | At top level | Energy | Where from | You |
|---|---|---|---|---|---|
| 312 | BedRock I QA~ | HP 134,194, armor 532 | 36 | +HP -Armor Nova Cooperation Agreement event |  |
| 250 | Crimson Plate I QA~ | HP 107,835, armor 417 | 31 | +HP -Armor Nova Cooperation Agreement event |  |
| 244 | Kruvis I QA~ | HP 50,450, armor 747 | 47 | component production (singularity season pass 3+) |  |
| 244 | Malvis II QA | HP 103,851, armor 394 | 47 | component production (singularity season pass 3+) +HP variant |  |
| 195 | Grayling QA | HP 93,539, armor 356 | 42 | HP variant Component Production |  |
| 195 | Sea Horse QA | HP 44,086, armor 655 | 42 | Component Production |  |
| 156 | Club Moss QA | HP 39,347, armor 582 | 36 | Star Genesis exchange Component production |  |
| 156 | Node Safety QA | HP 70,626, armor 279 | 36 | +HP -Armor Star Genesis exchange Component production |  |
| 125 | Chirico QA | HP 31,525, armor 469 | 31 | Balanced | 8 (Lv 15–21) |
| 100 | Auriga QA | HP 24,218, armor 324 | 24 | Balanced | 5 (Lv 10–17) |
| 100 | Centaurus QA | HP 33,218, armor 232 | 24 | +HP -Armor | 4 (Lv 10–18) |
| 100 | Hydra QA | HP 18,223, armor 386 | 24 | -HP +Armor | 3 (Lv 10–25) |
| 80 | Ciza NA | HP 27,116, armor 188 | 21 | +HP -Armor | 16 (Lv 1–11) |
| 80 | Oberon NA | HP 19,755, armor 265 | 21 | Balanced | 7 (Lv 1–10) |
| 80 | Zhiva NA | HP 14,866, armor 315 | 21 | -HP +Armor | 6 (Lv 1–10) |

### Armor plates, small

| Rate | Item | At top level | Energy | Where from | You |
|---|---|---|---|---|---|
| 156 | Hammerhead QA | HP 13,110, armor 191 | 12 | Component Production |  |
| 125 | White Elm QA | HP 10,508, armor 155 | 10 | Star Genesis exchange | 3 (Lv 17–25) |
| 100 | Carina QA | HP 7,737, armor 103 | 8 | Balanced | 2 (Lv 6–10) |
| 100 | Perseus QA | HP 5,823, armor 123 | 8 | -HP +Armor | 2 (Lv 10–11) |
| 80 | Kupala NA | HP 6,315, armor 84 | 7 | Balanced | 5 (Lv 6–11) |
| 80 | Matergabia NA | HP 8,649, armor 60 | 7 | +HP -Armor | 16 (Lv 1–10) |

### Resistance plates, large

| Rate | Item | At top level | Energy | Where from | You |
|---|---|---|---|---|---|
| 488 | Absorbing Plate QA~ | HP 313,050, res 471 | 78 | Nova Cooperation Agreement event |  |
| 390 | Reflection QA~ | HP 281,500, res 425 | 70 | Nova Cooperation Agreement event |  |
| 312 | Hypersolid Matrix QA~ | HP 223,498, res 356 | 60 | +HP -Resist Nova Cooperation Agreement event |  |
| 244 | Kresav QA~ | HP 173,086, res 276 | 78 | component production (singularity season pass 3+) |  |
| 244 | Zephren II QA | HP 84,082, res 590 | 78 | component production (singularity season pass 3+) |  |
| 195 | Hummingbird QA | HP 155,643, res 249 | 70 | +HP version Component Production |  |
| 195 | Pufferfish QA | HP 73,604, res 513 | 70 | Balanced Component Production |  |
| 156 | Flexible Protection QA | HP 117,714, res 187 | 60 | Star Genesis exchange +HP -Resist |  |
| 156 | Granite QA | HP 65,585, res 417 | 60 | Star Genesis exchange |  |
| 125 | Schlemmer QA | HP 52,555, res 335 | 52 | Balanced |  |
| 100 | Horrgus QA | HP 53,259, res 201 | 40 | +HP -Resist Legacy item | 1 (Lv 17) |
| 100 | Nereid QA | HP 42,046, res 268 | 40 | Balanced | 1 (Lv 10) |
| 100 | Sculptor QA | HP 30,841, res 335 | 40 | -HP +Resist | 1 (Lv 13) |
| 80 | Lelia NA | HP 25,163, res 274 | 35 | -HP +Resist | 9 (Lv 1–10) |
| 80 | Triton NA | HP 34,288, res 219 | 35 | Balanced | 6 (Lv 1–10) |

### Resistance plates, medium

| Rate | Item | At top level | Energy | Where from | You |
|---|---|---|---|---|---|
| 390 | All-domain Resistance II QA~ | HP 168,907, res 253 | 42 | Nova Cooperation Agreement |  |
| 312 | Annihilation Conversion QA~ | HP 134,194, res 210 | 36 | Nova Cooperation Agreement event, +HP -Resist |  |
| 244 | Malvis I QA~ | HP 103,851, res 164 | 47 | component production (singularity season pass 3+) +HP variant |  |
| 244 | Zephren I QA | HP 50,450, res 352 | 47 | component production (singularity season pass 3+) |  |
| 195 | Sea Scorpion QA | HP 44,086, res 306 | 42 | Component Production |  |
| 195 | Swift QA | HP 93,539, res 149 | 42 | +HP -Resist Component Production |  |
| 156 | Basalt QA | HP 39,347, res 249 | 36 | Balanced Star Genesis exchange |  |
| 156 | EM Protection QA | HP 70,626, res 111 | 36 | +HP -Resist Star Genesis exchange |  |
| 125 | Ginzburg QA | HP 31,525, res 201 | 31 | Balanced | 4 (Lv 12–21) |
| 100 | Cetus QA | HP 17,763, res 193 | 24 | -HP +Resist | 2 (Lv 10–11) |
| 100 | Horologium QA | HP 24,222, res 154 | 24 | Balanced | 4 (Lv 10–14) |
| 80 | Atlas NA | HP 14,484, res 157 | 21 | -HP +Resist | 12 (Lv 1–15) |
| 80 | Bevo NA | HP 19,757, res 125 | 21 | Balanced | 24 (Lv 1–10) |

### Resistance plates, small

| Rate | Item | At top level | Energy | Where from | You |
|---|---|---|---|---|---|
| 156 | Chalk QA | HP 13,110, res 80 | 12 | Star Genesis exchange Component Production |  |
| 125 | Elderberry QA | HP 10,508, res 67 | 10 | Balanced | 4 (Lv 12–17) |
| 100 | Coma QA | HP 5,673, res 61 | 8 |  |  |
| 100 | Grus QA | HP 5,675, res 62 | 8 | -HP +Resist | 4 (Lv 6–21) |
| 100 | Lepus QA | HP 7,736, res 49 | 8 | Balanced | 5 (Lv 8–14) |
| 80 | Aquarius NA | HP 6,315, res 39 | 7 | Balanced | 18 (Lv 1–12) |
| 80 | Dythala NA | HP 4,634, res 51 | 7 | -HP +Resist Only in: Excellent Supply Crate (Random Crate) | 1 (Lv 10) |
| 80 | Hnarqu NA~ | HP 4,607, res 50 | 7 | -HP +Resist Only in: Excellent Supply Crate (Random Crate) |  |

## Units

### Anti-kinetic, large

| Rate | Item | At top level | Energy | Where from | You |
|---|---|---|---|---|---|
| 244 | Zekan II AKS~ | HP 62,027, res 2,004/0/0 | 78 |  |  |
| 195 | Black Kite AKS | HP 33,275, res 1,889/0/0 | 70 |  |  |
| 156 | Wavellite AKS | res 1,889/0/0 | 53 |  |  |
| 125 | Bondar AKS | res 1,575/0/0 | 46 |  |  |
| 110 | Helmand AKS | res 1,383/0/0 | 39 |  |  |
| 100 | Aquila AKS | res 1,261/0/0 | 35 |  | 1 (Lv 11) |
| 80 | Ganymede AKS | res 1,029/0/0 | 30 |  | 3 (Lv 1–10) |

### Anti-kinetic, medium

| Rate | Item | At top level | Energy | Where from | You |
|---|---|---|---|---|---|
| 244 | Zekan I AKS~ | HP 37,224, res 1,199/0/0 | 47 |  |  |
| 195 | Sparrowhawk AKS | HP 19,973, res 1,134/0/0 | 37 |  |  |
| 156 | Astrophyllite AKS | res 1,134/0/0 | 32 |  |  |
| 125 | Cycad AKS | res 946/0/0 | 27 |  | 1 (Lv 15) |
| 100 | Styx AKS | res 757/0/0 | 21 |  | 2 (Lv 10–15) |
| 80 | Pisces AKS | res 616/0/0 | 18 |  | 7 (Lv 10–12) |

### Anti-kinetic, small

| Rate | Item | At top level | Energy | Where from | You |
|---|---|---|---|---|---|
| 156 | Aragonite AKS | res 375/0/0 | 11 |  |  |
| 125 | Beech AKS | res 315/0/0 | 9 |  | 2 (Lv 21–29) |
| 100 | Tucana AKS | res 252/0/0 | 7 |  | 2 (Lv 10–30) |
| 80 | Octans AKS | res 205/0/0 | 6 |  |  |

### Anti-laser, large

| Rate | Item | At top level | Energy | Where from | You |
|---|---|---|---|---|---|
| 244 | Ozark II ALS~ | HP 62,027, res 0/2,004/0 | 78 |  |  |
| 195 | Barn Owl ALS | HP 33,275, res 0/1,889/0 | 70 |  |  |
| 156 | Nepheline ALS | res 0/1,889/0 | 53 |  |  |
| 125 | Spruce ALS | res 0/1,576/0 | 46 |  |  |
| 100 | Vulpecula ALS | res 0/1,261/0 | 35 |  | 1 (Lv 10) |
| 80 | Thebe ALS | res 0/1,028/0 | 30 |  | 6 (Lv 1–18) |

### Anti-laser, medium

| Rate | Item | At top level | Energy | Where from | You |
|---|---|---|---|---|---|
| 244 | Ozark I ALS~ | HP 37,224, res 0/1,199/0 | 47 |  |  |
| 195 | Cuckoo ALS | HP 19,973, res 0/1,134/0 | 37 |  |  |
| 156 | Diamond ALS | res 0/1,134/0 | 32 |  |  |
| 125 | White Birch ALS | res 0/946/0 | 27 |  | 3 (Lv 15–20) |
| 100 | Cassiopeia ALS | res 0/756/0 | 21 |  |  |
| 80 | Mensa ALS | res 0/616/0 | 18 |  | 4 (Lv 1–14) |

### Anti-laser, small

| Rate | Item | At top level | Energy | Where from | You |
|---|---|---|---|---|---|
| 156 | Malachite ALS | res 0/375/0 | 11 |  |  |
| 125 | Ficus ALS | res 0/315/0 | 9 |  | 1 (Lv 15) |
| 100 | Triangulum ALS | res 0/252/0 | 7 |  |  |
| 80 | Kerberos ALS | res 0/205/0 | 6 |  |  |

### Anti-missile, large

| Rate | Item | At top level | Energy | Where from | You |
|---|---|---|---|---|---|
| 244 | Kaldoran II AMS~ | HP 62,027, res 0/0/2,004 | 78 |  |  |
| 195 | Hoopoe AMS | HP 33,275, res 0/0/1,889 | 70 |  |  |
| 156 | Dolomite AMS | res 0/0/1,889 | 53 |  |  |
| 125 | Teak AMS | res 0/0/1,576 | 46 |  |  |
| 100 | Crux AMS | res 0/0/1,262 | 35 |  | 2 (Lv 13–14) |
| 80 | Callisto AMS | res 0/0/1,028 | 30 |  | 13 (Lv 1–14) |

### Anti-missile, medium

| Rate | Item | At top level | Energy | Where from | You |
|---|---|---|---|---|---|
| 244 | Kaldoran I AMS~ | HP 37,224, res 0/0/1,199 | 47 |  |  |
| 195 | Peacock AMS | HP 19,973, res 0/0/1,134 | 37 |  |  |
| 156 | Cordierite AMS | res 0/0/1,134 | 32 |  |  |
| 125 | Fargesia AMS | res 0/0/946 | 27 |  | 1 (Lv 1) |
| 100 | Vela AMS | res 0/0/756 | 21 |  | 2 (Lv 12) |
| 80 | Pan AMS | res 0/0/617 | 18 |  | 6 (Lv 10–21) |

### Anti-missile, small

| Rate | Item | At top level | Energy | Where from | You |
|---|---|---|---|---|---|
| 156 | Pyroxene AMS | res 0/0/375 | 11 |  |  |
| 125 | Redwood AMS | res 0/0/315 | 9 |  | 1 (Lv 25) |
| 100 | Reticulum AMS | res 0/0/252 | 7 |  |  |
| 80 | Norma AMS | res 0/0/205 | 6 |  | 2 (Lv 16–18) |

### Evasion (general defense), large

| Rate | Item | At top level | Energy | Where from | You |
|---|---|---|---|---|---|
| 488 | Phase Deflection II GDS~ | HP 114,279, evasion 3,339 | 78 | Nova Cooperation Agreement event |  |
| 390 | Radical GDS~ | HP 74,371, evasion 3,193 | 70 | Nova Cooperation Agreement event |  |
| 312 | Engagement Feedback GDS~ | HP 56,533, evasion 3,193 | 53 | Nova Cooperation Agreement event |  |
| 250 | Crimson Evasion Unit GDS~ | HP 41,874, evasion 2,614 | 46 | Nova Cooperation Agreement event |  |
| 244 | Barto II GDS | HP 57,151, evasion 2,725 | 78 | component production (singularity season pass 3+) |  |
| 195 | Barnacle GDS | HP 37,185, evasion 2,606 | 61 |  |  |
| 156 | Caltrop GDS | evasion 2,415 | 53 |  |  |
| 125 | Aspen GDS | evasion 2,013 | 46 |  |  |
| 110 | Fuentes GDS | evasion 1,809 | 39 |  |  |
| 100 | Hydrus GDS | evasion 1,610 | 35 |  |  |
| 80 | Lada GDS | evasion 1,313 | 30 |  | 4 (Lv 1–14) |

### Evasion (general defense), medium

| Rate | Item | At top level | Energy | Where from | You |
|---|---|---|---|---|---|
| 312 | Margin Maneuver Unit GDS~ | HP 33,919, evasion 1,912 | 32 | Nova Cooperation Agreement event |  |
| 250 | Chaos Transducer GDS~ | HP 25,125, evasion 1,567 | 27 | Nova Cooperation Agreement event |  |
| 244 | Barto I GDS | HP 34,291, evasion 1,633 | 47 | component production (singularity season pass 3+) |  |
| 195 | Megalodon GDS | HP 22,311, evasion 1,564 | 37 |  |  |
| 156 | Aetius GDS | evasion 1,449 | 32 |  |  |
| 125 | Ceiba GDS | evasion 1,207 | 27 |  |  |
| 100 | Sagitta GDS | evasion 965 | 21 |  | 1 (Lv 18) |
| 80 | Karna GDS | evasion 787 | 18 |  | 10 (Lv 1–10) |

### Evasion (general defense), small

| Rate | Item | At top level | Energy | Where from | You |
|---|---|---|---|---|---|
| 156 | Flatfish GDS | evasion 479 | 11 |  |  |
| 125 | Jambul GDS | evasion 402 | 9 |  |  |
| 100 | Pegasus GDS | evasion 322 | 7 |  |  |
| 80 | Chislobog GDS | evasion 262 | 6 |  | 3 (Lv 10) |

### Fire control (accuracy), large

| Rate | Item | At top level | Energy | Where from | You |
|---|---|---|---|---|---|
| 488 | Situational Awareness II FC~ | HP 114,279, acc 3,339 | 78 | Nova Cooperation Agreement event |  |
| 390 | Omniscience FC~ | HP 74,371, acc 3,193 | 70 | Nova Cooperation Agreement event |  |
| 312 | Scarlet Grip FC~ | HP 56,533, acc 3,193 | 53 | Nova Cooperation Agreement event |  |
| 244 | Lutos II FC | HP 57,151, acc 2,725 | 78 | component production (singularity season pass 3+) |  |
| 195 | Heron FC | HP 37,185, acc 2,606 | 61 |  |  |
| 156 | Black Birch FC | acc 2,415 | 53 |  |  |
| 125 | Cedar FC | acc 2,013 | 46 |  |  |
| 100 | Dorado FC | acc 1,610 | 35 |  | 2 (Lv 10) |
| 80 | Amalthea FC | acc 1,314 | 30 |  | 2 (Lv 10) |

### Fire control (accuracy), medium

| Rate | Item | At top level | Energy | Where from | You |
|---|---|---|---|---|---|
| 390 | Fragment Protection FC~ | HP 44,622, acc 1,916 | 42 | Nova Cooperation Agreement event |  |
| 312 | Crimson Smart Link FC~ | HP 33,919, acc 1,912 | 32 | Nova Cooperation Agreement event |  |
| 244 | Lutos I FC | HP 34,291, acc 1,633 | 47 | component production (singularity season pass 3+) |  |
| 195 | Pteropodidae FC | HP 22,311, acc 1,564 | 37 |  |  |
| 156 | Diokles FC | acc 1,449 | 32 |  |  |
| 125 | Delonix FC | acc 1,207 | 27 |  | 2 (Lv 25) |
| 100 | Lupus FC | acc 966 | 21 |  | 7 (Lv 10–11) |
| 80 | Libra FC | acc 787 | 18 |  | 11 (Lv 1–10) |

### Fire control (accuracy), small

| Rate | Item | At top level | Energy | Where from | You |
|---|---|---|---|---|---|
| 156 | Krill FC | acc 479 | 11 |  |  |
| 125 | Red Maple FC | acc 402 | 9 |  |  |
| 100 | Pictor FC | acc 322 | 7 |  |  |
| 80 | Lynx FC | acc 262 | 6 |  | 1 (Lv 15) |

### Shield generators, large

| Rate | Item | At top level | Energy | Where from | You |
|---|---|---|---|---|---|
| 390 | Neutrality SG~ | shield 517,534, res 187 | 70 | Navigator Race (150 tokens) |  |
| 244 | Ixion II SG | shield 347,338, res 111 | 78 |  |  |
| 195 | Parrot SG | shield 258,242, res 92 | 61 |  |  |
| 156 | Turquoise SG | shield 194,554, res 76 | 53 |  |  |
| 125 | Dvorak SG | shield 132,297, res 65 | 46 |  |  |
| 100 | Cetus SG | shield 77,835 | 35 |  | 4 (Lv 8–12) |
| 80 | Kostroma SG | shield 63,496 | 30 |  | 7 (Lv 1–10) |

### Shield generators, medium

| Rate | Item | At top level | Energy | Where from | You |
|---|---|---|---|---|---|
| 244 | Ixion I SG~ | shield 208,393, res 65 | 47 |  |  |
| 195 | Nipponia SG | shield 154,877, res 53 | 37 |  |  |
| 156 | Amethyst SG | shield 116,728, res 46 | 32 |  |  |
| 125 | Naum SG | shield 79,355, res 38 | 27 |  | 2 (Lv 10–11) |
| 100 | Virgo SG | shield 46,701 | 21 |  | 5 (Lv 10–12) |
| 80 | Uroda SG | shield 38,102 | 18 |  | 23 (Lv 1–10) |

### Shield generators, small

| Rate | Item | At top level | Energy | Where from | You |
|---|---|---|---|---|---|
| 156 | Sapphire SG | shield 38,910, res 15 | 11 |  |  |
| 125 | Blue Oak SG | shield 26,451, res 11 | 9 |  | 4 (Lv 11–13) |
| 100 | Pavo SG | shield 15,564 | 7 |  | 17 (Lv 9–12) |
| 80 | Mokosh SG | shield 12,707 | 6 |  | 13 (Lv 10) |
