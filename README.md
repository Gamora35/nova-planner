# Nova Space Armada fleet planner

A fight simulation of your five fleets, a search that keeps looking for better line-ups and fittings, and an upgrade
planner for Fluid, Hyperfluid, Cube Fiber and Hypercube. Python 3.10 or newer, standard library only: nothing to
install.

## Quick start

```
python3 nsa.py status                     # what is waiting: lists not applied, a plan not applied, new fight reports, git
python3 nsa.py check                      # reads data/, lists anything inconsistent (and stamps new readouts)
python3 nsa.py bonuses                    # research, talents, manuals and admiral leadership with levels and totals
python3 nsa.py admirals-upgrade Jane=500 Elena=200   # best skill/formation levels per admiral for its memory packs
python3 nsa.py apply-admirals all                    # write the admiral lines you've done into data/admirals.json
python3 nsa.py apply-computers all                   # write the computer_plan.md steps you've done into data/ships.json and computers.json
python3 nsa.py research-order            # which research level to do next, in order (out/research_order.md)
python3 nsa.py simulate                   # how each fleet's fight goes now
python3 nsa.py predict                    # new fight reports, as the calibration expects them (out/predictions.md)
python3 nsa.py replay                     # the reports with an opponent loadout fought again ship against ship (out/replays.md; --fit, --mc 100)
python3 nsa.py capture                    # records the game window as you go through a fight, then takes its screens from the video (photos/capture-<date>/)
python3 nsa.py capture-spares             # the same as you go through your spare items (photos/spares-<date>/)
python3 nsa.py import-spares photos/spares-<date>/   # the spare items read into data/items.json; new items and wafers into data/item_catalog.json
python3 nsa.py frames photos/capture-<date>/video.mov   # takes the screens from a recording again
python3 nsa.py import-fight photos/capture-<date>/   # a fight's screens read: its report, round log and the opponent's loadout (data/fights/, out/import.md)
python3 nsa.py name-icons                 # the legendary icons named in icon_sheets/LegendaryItems written into the loadouts and data/icons.json
python3 nsa.py calibrate                  # fits the opponent model to data/fights/*.json (about 6 minutes)
python3 nsa.py calibrate --holdout 2 --model fleets   # a test: fit without the 2 newest reports, predict them
python3 nsa.py undo                       # takes back the last command that wrote into data/ (its git commit)
python3 nsa.py optimize --minutes 30      # searches; the best plan so far is always in out/plan.md
python3 nsa.py upgrades --fluid 20000 --hyperfluid 1200 --cube 9000 --hypercube 3000
python3 nsa.py upgrades --alloy-weapons 929 --alloy-engine 659 --alloy-units 947 --alloy-armor 1050 --alloy-common 572
python3 nsa.py upgrades --fluid 42390 --hyperfluid 1150 --cube 42620 --hypercube 954 --alloy-weapons 252 --alloy-engine 39 --alloy-units 20 --alloy-armor 122 --alloy-common 46   # everything at once
python3 nsa.py upgrades --optimize --fleets 2-5 --fluid 290000 --cube 676000 --hyperfluid 0 --hypercube 0 --full-every 25   # optimize and upgrades in one: item moves with their levels (hours)
python3 rank_ships.py                     # ranks the configuration-reference ships as tanks and damage dealers
python3 items_overview.py                 # every item the game has per slot type, against what you hold (out/items_overview.md)
python3 wafer_report.py                   # where each spare wafer does most, which overload to Reconstruct first (out/wafer_report.md)
python3 enhancement_pick.py DD            # which enhancement a destroyer computer should unlock (--rarity legendary, --from-plan; out/enhancement_pick.md)
python3 computer_plan.py                  # hull computers and chips of data/computers.json: what to unlock, which spare hulls to destroy, what to convert to universal (out/computer_plan.md)
python3 scrap_report.py                   # spare items no fit needs and what scrapping them gives back; spare hulls and what destroying them gives (--from-plan, --reserve-hulls N, --places; out/scrap_report.md)
                                          # the bench reserve keeps the least-levelled copies, so the levelled ones are scrapped and their Fluid comes back (--keep-levelled for the old way);
                                          # --epic-reserve: spare legendaries don't count toward it; with --from-plan the list is split into spare today or off hulls the plan benches (benching empties them) and off ships that stay in the fleets; --no-legendaries, --out DIR
```

## Step by step: from the game into the data and back

Every plan is made on data/, so whatever you change in the game has to reach data/ too. Each step: what you do in the
game, then the command that writes it into data/. `python3 nsa.py status` shows what is still waiting (lists not
applied, a plan not applied, new fight reports). Every command that writes into data/ asks first (`-y` skips the
question) and keeps its step as a git commit (`--no-commit` doesn't); `python3 nsa.py undo` takes the last one back.

1. **New fleets and fittings.** `python3 nsa.py optimize` (Ctrl+C stops it; out/plan.md always holds the best so far).
   In the game make plan.md's moves: the hull moves first, then each ship's items, taking the "out" items off before
   putting the "in" items on. Then `python3 nsa.py apply-plan`. If you skipped the item moves of some ships:
   `python3 nsa.py apply-plan --keep-items "Troy" "Puck Lv60"`.
2. **Level-ups.** `python3 nsa.py upgrades --fluid 190000 --hyperfluid 7400 --cube 169000 --hypercube 5010` with
   what you have (alloy only with `--alloy-weapons ...`, when you mean to spend it). Run it after apply-plan, so it
   plans on the fleets you have; before apply-plan, add `--from-plan`. Work down out/upgrades.md in its order. Then
   `python3 nsa.py apply-upgrades 1-200` with the numbers of the lines you did, leaving out any you couldn't do
   (`apply-upgrades 2-13,15-200`; `all` for every line). Without numbers it lists the lines and which are applied;
   running it again for lines already applied changes nothing. A line you did differently (another item, fewer
   levels): `python3 nsa.py set-level Pyxis "Capricornus GRG 14" 15`, or `set-level Crescent 70` for a hull. If a line
   can't be done at all and the rest of the list depends on it, `python3 nsa.py upgrades --redo-from 14` (same
   budget) plans lines 14 onwards again.
3. **Research.** When you level research (or alliance research, a buff, a manual, a talent), change its entry in
   data/research.json: the new `level` and the value the game now shows (`"HP %": 41`). Fight reports keep the
   research they were fought with, so old fights stay as they were. `python3 nsa.py research-order` says which level
   to do next.
4. **Spare items.** When your spares changed (an event shop, scrapping, items you made):
   `python3 nsa.py capture-spares`, scrolling the item list with Not Installed ticked, then
   `python3 nsa.py import-spares photos/spares-<date>/`.
5. **Admirals and computers.** `python3 nsa.py admirals-upgrade ...`, then `apply-admirals 1-3`;
   `python3 computer_plan.py`, then `apply-computers 1-2`.
6. **Fights.** `python3 nsa.py capture` while you go through a fight report and the opponent's ships, then
   `python3 nsa.py import-fight photos/capture-<date>/` (out/import.md says what to check). Every fight with a
   loadout makes `replay --fit` and `calibrate` surer.
7. **Ship screens.** `check` lists ships whose readouts were taken with other items or without a date; a new readout
   of a ship screen (data/readouts.json) shows whether the model's stats still match the game.

A ship you bench holds nothing in the game: you take everything off it, so its items are spares. The data keeps it
that way: plans send items to the spares, never to a benched ship, and apply-plan, apply-upgrades and set-level move
anything still on a benched ship to the spares (import-spares drops it, as the recording has it already).

data/computers.json holds the hull computers (legendary) and battle chips (epic) you have, the universal ones in stock,
the Production options that turn them into a universal one of a class (7 of the common hulls' or 3 of the rarer ones'
computers; chips 7). The spare hulls are the ships of ships.json without a fleet: an unassembled hull goes there
too, with `"fleet": null`, so there is one list to keep. Update the counts when they change: an enhancement screen's
Requires line shows them as needed/held ("Musca Borealis Battle Computer 1/3": 3 held). One of each ship stays
(`keep_one_of_each`, on unless false): computer_plan.py never destroys the last copy of a hull (with none in a fleet,
the best spare copy stays), and `nsa.py destroy` asks again before it does (Dec 20: Grim Eclipse, Honor, Fury
Zelos and Krang came in as single Lv1 hulls). A hull's own computers go to its copies in the fleets first
(`own_first`, on unless false): they are converted into universal ones only once those copies have every
enhancement (Dec 20: by fleet order alone it had made 7 Nebula computers into one universal for Fleet 3 while
Nebula Lv30 stayed at 2 of 6). `python computer_plan.py --data <folder> --out <folder>` plans for another data
folder, a what-if copy.

Before it searches, `optimize` runs the pool fill on fleets it hasn't filled yet: all items count as one pool, Fleet 1
picks first, then Fleet 2 from what is left, and so on. For each slot of a fleet's ships it judges, in the fight, the
best level of every item kind free to take (on the spares and benched hulls, in a lower fleet, or on another ship of
the same fleet), then keeps each slot's best in turn, the biggest gain first, under the same rules as any move
(energy, rares last, Fleet 1 first). The item a slot gives up goes to the ship it came from and is free for the fleets
below, so an item Fleet 1 lets go ends up in the highest fleet that gains from it. No role rule: the fight decides
what a tank or a damage dealer gets. About 2,000 moves a pass for Fleet 1, 0.25 s each, spread over the workers;
passes until one keeps next to nothing (at most 10). Ctrl+C keeps what it has (the next run fills again from there); `--no-fill` skips it,
`--verbose` shows each move it keeps. The hulls stay where they are; the search moves them after.

`optimize` without `--minutes` runs until you press Ctrl+C; each worker then hands over the fleets after the last
move it kept, so a stop loses nothing found. Those go into out/plan.json at once (within 30 s); then plan.md is
written once, which takes a few minutes (trimming the moves that gain little is one fight per changed item). A second
Ctrl+C skips that: plan.json keeps the newest plan and plan.md the one before, and the next run writes plan.md at its
first find or its stop. The next `optimize` goes on from out/plan.json instead of starting again, as long as the plan was made from the fleets and items data/ has now (after apply-plan or an edit of items,
levels or fleets it starts from the current fleets and says why; `--fresh` always does). It goes by the simulated damage alone: the ship ranking
(out/ship_ranks.json) only steers which hulls `upgrades` levels, not what they carry or where they sit. `upgrades`
only levels hulls that are in a fleet, so a new hull you want levelled must be put in one by hand. `--workers N` sets
how many processes search in parallel (default: all cores but one). Each worker first climbs from your current fleets,
judging every move in turn (about 16,000 on Nov 29, each swap once; about 5 ms each in one process, a few minutes a
pass), until a whole pass keeps nothing; the workers split the first pass between them, each trying its share, and
meanwhile each sends what it has every 5 minutes, so plan.md shows the best so far from the start. (Until Nov 29 a
move took ten times as long and a hull brought in from the bench fifty fights: some hours a pass.) Fighting the
replays (settings.json `planner_opponent` "replays", since Nov 29) an item move takes about 0.2 s, a fight against each
of the four opponents in both scenarios with most of it remembered from the fights before, so a first pass takes
some 6 minutes on 9 processes, and `upgrades` about 4 minutes for a list of 15 lines. `--watch`
restarts the search whenever you save a data file, so it can run in the background while you update levels.

Once you've made a plan's moves in the game, `python nsa.py apply-plan` makes the same moves on the data:
optimize writes them to out/plan_moves.json (the moves plan.md lists), and apply-plan takes each hull to its planned
position and each item from its ship to the next, on data/items.json and data/ships.json as they are by then. So a
level-up or a new item since optimize ran stays: an item levelled since moves at its new level ("Pollock GRG 28:
Undead Zeus → Hunter (now level 28)"). A move it can't make (the item isn't on that ship any more) is named and left
out. It shows what it will do, checks the result as `check` does (slots, energy, positions, leadership) and asks
before it writes; with problems it writes nothing unless you add `--force`. If you skipped the item moves of some
ships, name them: `python nsa.py apply-plan --keep-items "Troy" "Puck Lv60"` leaves out every item move to or from
them. It lists the ships whose readouts were taken with other items. A plan is applied once (`--again` to apply it
once more); plans made before Nov 28 2026 don't list their moves: run optimize again.

Hulls the plan takes out of a fleet count as dismantled, as in the game: apply-plan moves the items they still hold to
spare and the hull stays in ships.json as a spare hull (`fleet: null`) that a later plan can place again. Any other
benched hull that still holds items in the data is emptied into the spares too: a benched ship holds nothing in the
game, and plans never send items to one. To dismantle
a ship outside a plan: `python nsa.py dismantle "Nebula Lv30"`. A hull you destroyed in the game (it gives
resources and is gone): `python nsa.py destroy "Nebula Lv30"` marks it `"destroyed": true`; it stays in ships.json
so old fight reports can still be simulated, but the planner never places it again.

`upgrades` without budgets: `--only items` ranks item levels per Hyperfluid, `--only hulls` hull levels per
Hypercube. `--from-plan` plans upgrades for the fleets of out/plan.json instead of the current ones. With
`fleet_first` (settings.json, on unless false) the fleets go in order: Fleet 1's ships get every resource they can use
with a gain for Fleet 1, the best gain per price first, and a lower fleet's ships only what is left (what Fleet 1 can't
use or afford), by their own fleet's gain and where no higher fleet loses 0.01% or more, counted from that fleet's
value at its own last line (so small losses add up); free fits from the spares come first. Without it every candidate
competes by the fleet-weighted gain per price, which put about a third of the Nov 27 Hyperfluid into Fleet 3. A
candidate is valued once per line-up of its own fleet; the one about to be listed is valued again if another fleet has
changed since, so the gains listed are those of the fleets as they are by then. With Molten Alloy
(`--alloy-weapons`, `--alloy-engine`, `--alloy-units`, `--alloy-armor`, and `--alloy-common` for the gold alloy that
stands in for any of them) it also suggests promoting fitted items one step up the ladder 100 → 125 → 156 → 195 → 244
as far as your server has opened it (costs.json `conversion`, `open_to`: 125 now; a promoted item can be promoted again
in a later line): the line costs the alloy,
the refund of the old item's levels buys the new one up as far as it goes, and what is left over comes back ("117 Fluid
back") for the levels after it. Give the alloy alone to spend only refunds, or with Fluid and Hyperfluid. When
out/ship_ranks.json exists (`python rank_ships.py` writes it), hull level-ups lean towards the hulls that rank high as
tank, damage dealer or flagship: a hull level-up's gain counts × (1 + 2 × rank_favor × (standing − 0.5)), rank_favor 1
in settings.json (`upgrades`), so the best hulls count double and weak ones a fifth; the gains shown stay the real ones.
Item level-ups, conversions, fits and packages with items go by the fleet gain alone. `--no-ranks` leaves the ranking
out.

Spare items are used too. A spare item that is at least as good as a fitted one of its kind in every stat once both are maxed, and better maxed or better now, is suggested in its place ("fit"): free when it is better already (Uroda SG 10 for a Uroda SG 3), or with the levels it needs to catch up (a legendary Lv1 for an epic Lv10: legendary and epic levels cost the same and the legendary gains more per level). Each spare copy is kept for the fitted item it beats on the ship that counts most (by its fleet), and that item gets no more levels while it waits, so no Fluid goes into an item that will be replaced. A fitted rare (a rare, blueprint item or reactor: no levels to compare) can be replaced by any spare epic or legendary of its section and size, also another gun type the ship takes, when the fleet gains and the ship's energy allows it (Morskoy Tsar CG for a Sturgeon CG). `fit_spares: false` in settings.json (`upgrades`) turns this off. apply-upgrades moves the items: the new one onto the ship, the old one to spare.

A spare that trades with a fitted item of its kind is a candidate too: better in one stat and worse in another, so neither beats the other. A legendary grows slower per level than an epic (9.8% of its level-1 value per level against 12.3%), so Proteus QA 10 has more armor and less HP than Ognyena NA 10, and Hydra QA 10 than Ciza NA 10. Such a spare is offered for every fitted item it trades with (once per ship, item and level), levelled to the fitted one's level, and the fight gain decides like for any candidate. It must be of the fitted one's kind (armor plate for armor plate, shield unit for shield unit, the same gun type), so a tank keeps its defence. Nothing is held back for it: the fitted item can still be levelled meanwhile. A trade that loses for its own fleet is left out for the rest of the run, since there are hundreds and most lose. On Dec 6 the list had missed two you made yourself, Proteus QA for Ognyena NA on Nebula Lv30 (Fleet 5 +0.43%) and Hydra QA for Ciza NA on Sceptrum Lv33 (Fleet 3 +0.36%). `trade_fits: false` in settings.json (`upgrades`) turns this off.

Since Dec 13 each spare is offered as it is, levelled to where it first matches the fitted item, 3 levels past that, and to the top (a trade of a higher score, a legendary for an epic, also to the top), so a legendary whose lead only shows further up is seen too. A fit that only moves items about needs the same `min_gain` as a move between ships in optimize (0.05% for Fleet 1 up to 2% for Fleet 5): one that buys no levels, between items of the same score, that is a trade or uses an item another fit took off a ship earlier in the run. Fits that buy levels, bring a higher score or put in a strictly better spare need no minimum: they pay off through the levels after them. Levels bought back don't count (since Dec 24): a fit, or a move from the spares, that levels an item of the same score as the one it sends to the spares, starting below that one's level, needs the `min_gain` too. The Dec 22 list spent 115k of its 239k Fluid on 41 such lines for +0.001-0.56% each (Morskoy Tsar CG 1 → 10 for Chernebog CG 10 six times, Triton NA for Lelia NA four times, where the Dec 13 list had done the reverse). A higher score (a legendary for an epic) still needs no minimum. On Dec 13 the morning's list had 33 such moves among its 59 fits, 30 of them below the minimum (lines 8-12 handed Dione CG and Enceladus CG back and forth between Puck and Athena for +0.02-0.03% each, after optimize had placed them); all 24 fits that bought levels pass as before. With `fleet1_keeps_defence` a fit on a Fleet 1 ship must leave it at least as tough against the opponents' fire as at the start, as in optimize.

**Optimize and upgrades in one (`--optimize`, Dec 22).** Besides the level-ups, packages and fits, every slot of every fielded ship is offered every item free to take, as optimize's pool fill does: the spares' highest copy of each item, and above it the highest copy on a ship of a lower fleet or on another ship of the same fleet (from a ship it is a swap: the item it replaces goes onto that ship). Each is offered as it is, levelled as far as Fluid alone takes it (Lv10 with costs.json now), to the level of the item it replaces, and to the top; the budget decides which are affordable, so Hyperfluid and alloys count as soon as you give them. A spare of the fitted item's own kind stays with the fits above (which also keep the fitted item's levels back meanwhile). Moves are judged with everything else by gain per price, free ones first, Fleet 1 first, and keep optimize's rules: energy and gun types on both ships, tanks keep their defence, rares last (a ship that held a rare against the rule may keep it), Fleet 1 keeps its defence and its better copies, and a move between ships that buys nothing needs its fleet's `min_gain`. upgrades.md lists them as "Nebula Lv75 Coma AE 11 from Caelum Lv45, for Coma AE 10, which goes to Caelum Lv45 (move)", and apply-upgrades records them. Hull moves come with them (since Dec 22; `--no-hull-moves` leaves them out): optimize's hull moves, judged with everything else. Two fielded hulls trade places (rows in a fleet, or across fleets), a hull goes to an empty position, or a benched hull comes into a position, and the hull there goes to the bench with its items to the spares. A hull from the bench takes the spares' best items for its slots by their stats, as optimize fills it; its wafer slot is left to the moves after, since a wafer is chosen by fights. It also comes levelled as far as Cube Fiber alone takes it (Lv30 with costs.json now) and to the level of the hull it replaces, as the budget allows. A hull move that buys no levels needs its fleet's `min_gain_hull_move`, and a swap across fleets counts for the higher fleet (the lower one's change is shown beside it). upgrades.md lists them as "Fury Zelos 1 → 30 from the bench to Fleet 5 Main 1, for Ophion Lv30, which goes to the bench (its items to the spares); it takes ... from the spares (hull move)", and apply-upgrades records them: places, level and items. For Fleets 2-5 they add about 1,000 candidates to the 14,500. `--fleets 2-5`: only those fleets get candidates and give items (the others stay as they are). The candidates are many (about 14,500 for Fleets 2-5 on Dec 22), so they are valued on all cores but one (`--workers`), lazily with `--optimize` (`--lazy 18`: after a pick only the 18 best out-of-date candidates and the new ones are valued again, plan() values a winner again if it was out of date, and every `--full-every` picks all are; `--lazy 0` gives the exact list). The first run (Fleets 2-5, 290k Fluid, `--full-every 25`) took 4 h 45 min on 9 processes: 436 lines, 239k Fluid, Fleet 4 +32%, Fleet 5 +78%. Workers also speed up plain upgrades (exact unless you give `--lazy`).

With a budget the list goes on until nothing affordable helps any more (`--steps N` stops it after N level-ups). At the end, upgrades.md sums up per ship what the whole list changes against data/ now ("Lelia NA 3 → 10: 3,493 Fluid (lines 15, 66, ...)"), with the steps between left out. A component that comes in says where it is now, not where an earlier line puts it on the way, what it replaces and where that one ends up: "Republic Resonance Wafer Shield I [shield -25%] (from Musca Borealis Lv30, for Republic Reserve Wafer Shield I [resistances -17%], which goes to Tigris Lv44): free (lines 28, 48)", though line 48 itself takes it from Tigris Lv44, where line 28 puts it (Dec 22). Lines deleted from upgrades.md count as done.

If a rule changes while you're working through the list, `python nsa.py upgrades --redo-from 39` keeps lines 1-38 of
out/upgrades.json, counts them done with their costs paid, and plans the rest again with the same budget. The new lines
start at 39. In upgrades.md it keeps the earlier lines you haven't deleted yet, under their upgrades.json numbers:
apply-upgrades goes by those numbers, even if your editor renumbered the list.

Once you've done some of out/upgrades.md's numbered lines in the game, `python nsa.py apply-upgrades 1-12` (or
`1-5,8`, or `all`) writes them into data/items.json and data/ships.json and marks them applied in out/upgrades.json, so
running it again for the same numbers changes nothing. Without numbers it lists the lines and which are applied. A
line it can't match (the item isn't at that level on that ship) is left out and named. For anything off the list, or a
line you did only part of: `python nsa.py set-level Pyxis "Capricornus GRG 14" 16` (`"... ×2"` for two copies,
`spare` as the ship for a spare item) or `python nsa.py set-level Argo 80` for a hull. The same budget on the same
data gives the same list, so an upgrades run you didn't keep can be made again. A plan made before level changes
still applies: apply-plan moves the levelled items at their new levels.
A hull level-up can rename the ship: copies of one hull are named by their level (`Ophion Lv42`, `Lam Lv30 #1` and
`Lam Lv30 #2` when two share a level; a hull you hold one of keeps its plain name). `set-level`, `apply-upgrades` and
`apply-plan` rename the ships whose level moved on, in data/ (ships, items, readouts, fight reports, calibration.json's
ship factors) and in out/'s plan, plan moves, upgrades and computer plan files (so apply-plan and apply-computers still
find them), and print what they renamed; `python nsa.py rename-hulls` does the same on its own.

`admirals-upgrade` (or `admirals_upgrade`) takes each admiral's Memory Expansion Packs (`Jane=500`; without any it uses
`memory` in admirals.json) and lists, per admiral, which skill or formation row to level next: each pick is the best gain
of that admiral's own fleet in the fight simulation per memory pack, until the packs run out. Costs are in admirals.json
`upgrade_costs`: a skill by its level (memory, the same number of Nerve Implant Slots, coins), a formation row per slot
it holds (memory 5 × level − 15, Commanding Configurations 5 × level + 10, RC); a skill's level n needs the admiral at
level 5 × (n − 1). Skills stop at level 10 and formation rows at 20, as in the game (`skill_max`, `formation_max`). Nerve Implant Slots, Commanding Configurations, RC and coins are shared and taken as enough unless
you give them (`--nerve 1177 --config 1430 --rc 377000 --coins 377245`). The list goes to out/admiral_upgrades.md (and
.json), numbered across the admirals. Once you've done some lines in the game, `python nsa.py apply-admirals 1-3` (or
`all`) writes those levels into data/admirals.json, and sets the admiral's `memory` to the packs the list says are
left; without numbers it shows the list and what is applied, and writes nothing. A new `admirals-upgrade` run keeps a
list that still has lines not applied as out/admiral_upgrades.prev.md (and .json) and says so; `apply-admirals 1-3
--prev` applies its lines. `--from-plan` plans for out/plan.json's fleets.

`research-order` lists the research levels in the order that adds most to the fleets: every entry of research.json's
`Research` part with a `"step"` is tried one level up, the fight simulation values it (Fleet 1 first with `fleet_first`
in settings.json, else fleet_weights), the best is taken and the rest are valued again, until every research is at its max level (about a
minute and a half for all of them). out/research_order.md starts with what one more level of each research gives now,
best first, then the order, with levels of one research in a row on one line. Research costs, times, the research lab's
limits and unlock rules are not in the data, so the order is by gain per level, not per cost: when the next line can't
be done yet, take the one after it (they hardly depend on each other), or pick from the first table. A research your lab
caps for now: `"lab_limit": 30` in its entry stops it there; one that needs another first: `"requires": {"Nano Plate":
20}`. Commanding Link (leadership) is left out: it changes which ships fit, not a fight. The fleets stay as they are
now; `--from-plan` takes out/plan.json's, `--steps 20` stops after 20 levels.

## The folder

| Where                                    | What it is                                                                                                   |
| ---------------------------------------- | ------------------------------------------------------------------------------------------------------------ |
| nsa.py, nsalib/                          | The planner: every `python3 nsa.py ...` command                                                              |
| computer_plan.py, enhancement_pick.py, items_overview.py, rank_ships.py, scrap_report.py, wafer_report.py | The other reports of the quick start                        |
| data/                                    | What you have in the game (below), the fight reports in data/fights/, their round logs in data/fights/rounds/ and the opponents' fleets in data/fights/loadouts/ |
| out/                                     | What the commands write; the apply commands read their lists from here                                       |
| tools/ocr.swift                          | Reads the text off screenshots (macOS): `swiftc -O tools/ocr.swift -o tools/ocr`, then `tools/ocr IMG_1392.PNG ...` |
| tools/shot.swift                         | Reads ship and fleet screenshots for `import-fight` (built on first use): the text, the star badges, each item slot's icon, level and size |
| tools/sheet.swift                        | Draws the numbered sheet of legendary icons (and admiral portraits) without a name for `import-fight` (built on first use) |
| tools/sig.swift                          | Takes the opponent's admiral portraits off the battle screen as small signatures, for `import-fight` (built on first use) |
| tools/capture.swift                      | Records the game window on the Mac and takes the screens from the video, for `capture` and `frames` (built on first use); it only looks, never clicks |
| archive/                                 | One-time scripts that have already run on data/, and the notes the data was first built from                |

The folder is a git repository (git leaves out photos/: the fight reports hold what the screenshots show).

**Every command that writes into data/ asks first and keeps its step as a git commit.** apply-plan, apply-upgrades,
apply-admirals, apply-computers, set-level, dismantle, destroy, fit-readouts and rename-hulls show what they will
write and ask `Write ...? [y/N]`; `--yes` (or `-y`) writes without asking, and where there's no terminal to ask in
they write nothing. Once written, the step is a commit named by its command line ("nsa apply-upgrades 1-5"); what
data/ and out/ held before it that wasn't committed yet (your hand edits, a new optimize run) goes into a commit of
its own first ("Before nsa apply-upgrades 1-5"), so each step's commit holds only that step. calibrate and predict
commit too, without asking, and so does check when it stamps new readouts (below, readouts.json). apply-admirals,
apply-computers, dismantle and destroy first write the current line-up into fight reports that have none yet, and
stamp new readouts, as apply-plan, apply-upgrades and set-level do. `git log --oneline` lists the steps, `git show HEAD` shows the last one,
`python nsa.py undo` takes back the last step (a new commit that reverses it, so nothing is lost; it shows the step and
asks), and `--no-commit` leaves git out of one command. Nothing is pushed: `git push` sends the commits to GitHub.

`python nsa.py status` shows what is waiting: lines of out/upgrades.md, admiral_upgrades.md (and .prev.md) and
computer_plan.md you haven't applied, a plan whose moves aren't applied, fight reports the calibration hasn't seen yet,
readouts to retake (without a date), problems in the data, and what git doesn't have yet (changes in data/, commits not
pushed).

## What you get

| File                                     | What it is                                                                                                                                                                                                                                      |
| ---------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| out/plan.md                              | The moves to make (hull moves, then item moves per ship), the gain per fleet, rares still fitted and why, open slots, and every fleet as the plan leaves it                                                                                     |
| out/plan_items.json, out/plan_ships.json | items.json and ships.json as they'll be once you've made the moves: `python nsa.py apply-plan` makes them the data (below)                                                                                                                      |
| out/upgrades.md, out/upgrades.json       | What to level, in buying order, numbered, with each step's gain and cost and running totals; the json is what apply-upgrades reads                                                                                                              |
| out/research_order.md                    | `python nsa.py research-order`: what the next level of each research gives, and the order to do them in                                                                                                                                         |
| out/calibration.md                       | The fitted opponent and, per report, report against model: result, opponent destroyed, each fleet's and ship's life and share of damage, the round logs per 30 s                                                                                 |
| out/predictions.md, data/predictions.json | The prediction check: each new fight report as the calibration before it expected it, and the score so far                                                                                                                                     |
| out/holdout_pool.md, out/holdout_fleets.md | `calibrate --holdout`: a test fit without the newest reports, and how well it predicts them                                                                                                                                                  |
| out/plan_moves.json                      | The moves of plan.md, for apply-plan                                                                                                                                                                                                            |
| out/ship_tables.md                       | `python rank_ships.py`: the reference ships ranked as tanks (front row), damage dealers and flagships                                                                                                                                           |
| out/items_overview.md                    | `python items_overview.py`: every item from rate 80 up per slot type (stats at level 30, where it comes from, how many you hold), the promotion ladder (closed steps marked) and the alloy Fleets 1-3 would need, as far as open and to the top |

## How it works

**Ship stats.** Each ship's screen is worked out the way the game does it, with the rules in settings.json (`stats`):

- Hull primaries (HP, shield, armor, resistance) grow in a straight line from level 1: legendary hulls have 35% of their
  level-60 value at level 1, epic 30%, and the same step per level continues past 60.
- Items count at the whole number the game shows (the level-1 value x (1 + growth x (level - 1)), cut down; growth
  0.09771 per level for legendary items, 0.14/1.14 for epic).
- Every account-wide bonus is in research.json by its game name (research, alliance research and territory buffs,
  base buildings, faction, the Gaia Manual, talents, titles) and adds into the multiplier of its stat:
- HP = (hull + items) x (1 + research.json HP (Complex Hull, territory, Ship Center by class, Gaia) + enhancements +
  breakthrough); breakthroughs (totals, they stack): legendary +15% at 60 and +33% at 70, epic +8% at 60 and +26% at 70.
- Shield = (hull + chips + items) x (1 + research.json shield + enhancements). Armor = (hull + items) x (0.998 +
  research.json armor + enhancements).
- Resistance = research.json resistance (the hull improvement of the class: FF 70, DD 78, CL 35, BB 40) + (hull +
  items) x (0.99 + research.json resistance % and that type's resistance % + enhancements).
- DPS = sum over guns of ATK/CD x (1 + 0.059 + research.json attack (research, Radar Station, faction, Gaia, masteries
  by class, talents, titles) + enhancements such as Efficient Firepower + 1% per level above 30 (epic 0.7%) +
  breakthrough (legendary +15% at 65, +35% at 75; epic +8% at 65) + the gun type's research.json attack + directionality).
- The 0.998, 0.99 and 0.059 (settings.json stats.base) are what research.json doesn't explain, fitted to your readouts.
- Evasion and accuracy are sums: the hull's own (ships.json base) + research.json + enhancements + items; the screen's
  accuracy adds the guns' average accuracy.
- In a fleet the screen also includes the admiral's fleet bonus (Jane armor +14%, Elena shield +24%, Morpheus attack
  +8%, Mary evasion +500, Sergeyev resistance +12%) and the row bonus. Admiral and ship skills don't show there.

Only base evasion and accuracy, and the hull resistance where the Hulls tab doesn't show it, are fitted to your
readouts; everything else follows from the rules. When they were taken, 38 of the 43 Plan readouts matched exactly or
within one display step; they don't keep the research, enhancements and admiral rows they were read with, which have
changed since, so check leaves them out until they are retaken with a date (readouts.json, below).

**In a fleet.** Admiral fleet bonuses and skills and Formation Perks row bonuses come from admirals.json, ship skills
and flagship skills from ships.json, combat bonuses of research.json (the unique talent, an equipped title) and
effects.json. Bonuses of one kind add up (attack with attack, damage with damage,
final damage with final damage) and the kinds multiply; damage reductions multiply each other, (1 - r1) x (1 - r2) ...
(the game's System Detail, Nov 29: Protection Force's -50% and Musca's -23% leave 38.5%, not 27%). The same skill from two different hulls stacks
(Hunter's and Mechanical's Forced Invasion both count); two copies of one hull (Nebula enhanced and basic, both Lams)
give a buff for others only once, the better copy's. So a beam gun on Argo gets
Beam Directionality, Jane's rear-row beam attack, the beam research, Zeus's flagship laser damage and the talent, and
the search sees that a beam is worth more there than a kinetic gun without being told.

**The fight.** With settings.json `planner_opponent` "replays" (since Nov 29) the planner's fight is the replays of
the fight reports with a loadout, ship against ship ("Replays, ship against ship" below): a fleet's value is its damage
against each of those opponents, each fight measured against itself as data/ has it now, so every opponent counts
the same: in a fight we win, sooner is better, in one we lose, more damage (a fleet's damage there, in a win times
max(1, 2 x the fight's length now / its length), as a share of the same now; averaged, then times the fleet's mean
damage now, so the values read as damage). A win as soon as the fight ends now counts as two losses with the same
damage (settings.json `replay_win`), and never less than one, however late. Until Dec 13 a win was measured against a
fixed 240 s, left over from a 4-minute limit the game doesn't have: a win after 240 s counted less than a loss (a
level-up that turned a late loss into a late win scored as a loss), and the quick wins counted up to 3 times as much
as the fights we lose, so a 1% gain against the weakest opponents was worth up to 3 times one where we lose; Heaven's Veil our Fleets 1-3 against each one's three strongest fleets (a what-if: every report so far is from a 5-fleet PvP event, none from Heaven's Veil). Against them Fleet 1 is what decides a
fight: in the replays a fifth more damage or toughness for Fleet 2 or 3 changed nothing in the three lost fights, the
same for Fleet 1 took 3-5 points more of the opponents, and Fleet 1's damage and toughness together a lot more than
either alone (they multiply: its damage per second times how long it lives). `replay_screen` (0 now) fights a move
against a median opponent first and leaves out of the four the ones clearly worse there: with the replays' caches it
cost more than it saved. Everything below is the "pool" opponent, calibrate's.

All five fleets fight one shared opponent at once, as in the game. Its strength is 1.1 times yours
(settings.json `enemy.strength_ratio`; your strength is the latest fight report's, or `our_strength`), fixed while the
planner works, so an upgrade makes you stronger against the same opponent. Its fire spreads over your living fleets by
`fleet_pressure` (calibrate fits it; `"fit_fleet_pressure": false` in settings.json `enemy` keeps the settings' values instead: on Nov 17 an even split, as the game's fleets taking turns would give, matched the reports worse, with 4 of 8 results wrong against 1). In calibrate the opponent's fire drops as (what is left of it)^`fire_shape`; `"fit_fire_shape": true` (settings.json `enemy`) fits that power: your fire spread over its fleets kills few ships early and the last ones fast, so it keeps nearly all its fire until late (Nov 17: 0.17, 89% of its fire at half strength; with it the fitted shares came out near even, 1.0-1.4): when a fleet falls, the others take its share, so a sturdier Fleet 2 also shields Fleet 1. In
`calibrate` the opponent also wears down with the damage it takes, its fire with it, as in your reports (you won half of
them). The planner's opponent doesn't: in a fight you win, the damage dealt is exactly what it takes to destroy the
opponent, so a weaker Fleet 2 would only leave more of it to Fleet 1. A fleet's score is the damage it deals before it
falls, against fire that only grows as the other fleets fall. Within a fleet
the fire is split by row as `calibrate` fits it from when your ships died (out/calibration.md, "Fire by row"): one split
for Fleet 1 and one for Fleets 2-5, shared by the living ships of a row. The admiral screens state front 71%, main 15%,
rear 11%, flagship 3% for most formations; settings.json's `row_share` is only where the fit starts (and what counts
without a calibration). An empty row's share (its ships dead, or none placed) goes by settings.json
`enemy.empty_row_fire`: "spread" over the other rows in proportion, "flagship" to the flagship, or "next" to the next
row behind it (Front, Main, Flagship, Rear). The PvE tests of Dec 2 (only Front and Flagship filled) had the flagship
taking about 26% of the fire, near 3 + 15 + 11 = 29%; "spread" gives it 4%. Hit chance, shield penetration, armor and resistance work as on the Game mechanics tab, and as the
game's System Detail states it (Weapon Accuracy Formula): final accuracy = 30% + (accuracy - evasion) / 10,000 at or
above the target's evasion, 30% - 30% x gap / (5,000 + gap) below it; above 100% every attack hits and deals that much
more damage (130%: x1.3, a separate multiplier), so it has no cap (until Nov 29 the model stopped at 100%). +1,000
accuracy adds 10 points: +12% damage at 85%, +20% at 50%. The
fight runs from event to event (a shield breaking, a ship dying, and at least every 3 s as the opponent wears down).
Skills are passives for the whole fight (Dec 2): a ship's buffs for other ships stay on after it dies (PvE tests that
day: Argo alone hits 1.44K, with Mechanical's Forced Invasion 1.83K, and still 1.83K once Mechanical has died; Dec 12:
Tripled Firepower stayed after Kthaw'keth died). A condition is re-checked at each event: Safety Sanctuary needs a
standing shield, Protection Force the first 12 s, and a class count is of the living ships (`live_class_counts`, on
unless false; PvE test of Dec 12: the hit numbers fell x0.748 = 1/1.34 when the third destroyer died, so Tripled
Firepower stops once fewer than three destroyers live, whoever gave it). `ships>=9` (the admirals' x1.5) and `has:CL`
stay the fleet's make-up at the start until a test shows otherwise. `live_class_counts` false counts classes at the
start (the rule of Dec 2-12); `passives_whole_fight` false brings back the old rule (buffs stop at their ship's death,
class counts of living ships). A fleet's score is the damage it deals in that fight,
averaged over the scenarios in settings.json. There are two, at half weight each: "standard", all five fleets, and
"Heaven's Veil", the event where only three fleets fight (its `fleets`: [1, 2, 3]). There Fleets 1-3 alone share the
opponent's fire, so a strong tank in Fleet 4 no longer draws fire off Fleet 1, and Fleets 4-5 score nothing (they
count only in the standard half). Its opponent is 1.0 x your whole strength (`strength_ratio`), since an opponent's
top three fleets carry most of its fire. Raise its weight to favour Fleets 1-3 more. A scenario can also set its own
`row_share` or `strength_ratio`, say for an Ann opponent or a 30% stronger one. Because the fleets share the fight, a move in one fleet changes the others'
values a little too: the search weighs every fleet for every move, and `upgrades` counts a level's gain across all
fleets.

**Calibration.** `calibrate` fights each report marked `use_for_calibration` again, as one battle against an opponent
of that report's strength (`opponent_strength`), and fits: the opponent's fire and the damage it takes per million
strength, how its fire spreads over your fleets, how its fire splits over the rows (Fleet 1's own split, and one for
Fleets 2-5), how often your shots meet unshielded targets, and one fire level per report around the common one (the
reports are close fights: GT9904 at 11.86M beat you and Player5507131 at 11.89M lost, with the same line-up, so the
opponent's make-up matters as much as its strength; the planner uses the common level). It matches how much of the
opponent was destroyed (`opponent_lost`), each fleet's survival time and share of the damage, each ship's share of its
fleet's damage, when each ship died and, where a report has one, its round log: the fire your fleets took and dealt
per 30 s, as shares of the fight. Each report's fire level is found by a scan; then the simplex moves the opponent's
parameters with those levels held and the scan sets the levels again, twice. The reports are fought in parallel
(`--workers N`, default all cores but one): about 2 minutes with the "pool" opponent and 4 with "fleets" on Nov 29
(6 and 18 until then). The Oct 31 reports are left out (`use_for_calibration: false`): their setups keep the research
of Dec 3 (research.json wasn't kept per report before Dec 4), stronger than what you had on Oct 31. With
`"use_ship_factors": true` each ship also gets two factors for what the reports show and the model misses: damage and
focus (how much more fire it draws), shrunk towards 1 and capped (4x for damage, 2.5x for focus), each fleet's damage
factors with a geometric mean of 1, fitted in turns with the opponent (seven rounds); they're off now.

Two opponent models (settings.json `enemy.opponent_model`, or `calibrate --model`). **"pool"**: one shared opponent
whose fire drops smoothly as it wears down. **"fleets"**: the opponent as its fleets, as the Smart Analysis screens
show it: one strong fleet and weak ones. With loadouts (data/fights/loadouts/, below) each of its fleets fires, takes
damage and meets your guns with what its ships show; without, with the loadouts' average opponent (with no loadouts
at all, a fitted split). Each wears down on its own; your fire spreads over its living fleets (fitted: evenly or by
size), so its weak fleets fall in the first minute and the rest is against its strong fleet. Its fleets' kills
(opponent_detail) and the round logs show how much of the killing its strong fleet did and when its weak fleets fell.
In the planner, where the opponent doesn't wear down, your guns meet its strong fleet for the share of your damage
that went there in the reports. On Nov 28, fitted without momoyu and GuardianSix and then predicting them, both models
got both results right and the opponent destroyed within 5 points, but "pool" missed each fleet's damage less (outcome
loss 10.95 against 13.57; "fleets" put Fleets 2-4's damage 2-3x too high), so "pool" is the default. Those predictions
still fought each report with its own loadout and its fleets' kills, which the prediction check no longer does (below).

The common fire level is the reports' average: each report's own level is fitted, then their weighted mean goes into
the opponent's fire, so a report's level ("Its fire vs the average" in out/calibration.md) says how far that opponent
was from the average one. (Before Nov 28 the planner used the level 0 of the fit, while the reports' levels averaged
about +25%: it planned against an opponent about a quarter weaker than your fights.)

**The prediction check.** A fit always looks better than the model is: each report gets its own fire level. So before
`calibrate` fits reports the last calibration hasn't seen, it predicts them with that calibration at the common fire
level and against its average opponent (its fire mix, and for "fleets" its fleets), not the report's own loadout or
the kills of its fleets, which are known only after the fight: what the planner knows before a fight. It keeps the
score: data/predictions.json, out/predictions.md (the
result right or wrong, how much of the opponent was destroyed, each fleet's damage and life, and the outcome loss, the
fit's measure without the fire level). `python nsa.py predict` does the same without fitting, say right after you
add a report. To compare models, `python nsa.py calibrate --holdout 2 --model fleets` fits without the 2 newest
reports (or `--holdout momoyu,GuardianSix`), predicts them and writes out/holdout_fleets.md; data/calibration.json
stays as it is.

**The search.** Moves: swap two items of the same section and size between ships or with the spares (items on benched
hulls count as spares); fill an empty slot; swap two hulls' positions (flagship included, across fleets too); move a hull
to an empty position; bring a benched hull in, shifting a ship into an empty position of its fleet to make room if that
helps (a hull that comes in without items gets the spares that score best by their stats, as refits rank them, and
the fight judges the move). Of the empty benched copies of one hull only the best is tried (a lower level, or fewer
enhancements, never does better: Dec 20 brought 52 spare Lv1 copies, Nebula x7 among them). Every move keeps slot sizes, energy, leadership caps and the classes each admiral slot
takes. With `fleet_first` (settings.json, on unless false) each fleet is valued by its own strength
(`fleet_strength` "own", the default): its damage with the other fleets as data/ has them, so a move in Fleet 2 counts
for Fleet 2 alone. In the shared fight a stronger Fleet 2 lowers Fleet 1's damage (it destroys ships Fleet 1 would have
shot at), so with "shared" values the search kept Fleets 2-5 weak for Fleet 1's sake: on Nov 30 it gave Yz (Fleet 2,
laser damage +40%) kinetic guns and sent its lasers to the spares, Fleet 1 +0.31% for Fleet 2 −3.9%, and of the plan's
Fleet 1 +23.2% only +8.1% was Fleet 1's own strength. The fleets count in order: a move is kept if the
highest-ranked fleet it changes by 0.01% or more gains, and that fleet or one whose line-up it changes gains at least
its `min_gain` (`min_gain_hull_move` for hulls), whatever the fleets below lose. The 0.01% counts from each fleet's
value when a change of it last counted, not from the move before, so changes too small to count add up: Fleet 1 can't
lose 0.009% a move, move after move, while lower fleets gain. So Fleet 1 takes from Fleets 2-5 the items and hulls that
make it stronger, and a lower fleet gets only what can't help the fleets above it; `protect_own_strength` still holds.
Without it, a move is kept if it gains by the fleet weights, the fleet it helps most (of those whose line-up it
changes: the shared fight also shifts the other fleets' scores a little, and Fleet 1's weight would make that count
most) gains at least its `min_gain` (`min_gain_hull_move` for hulls), and no higher-ranked fleet loses
(`protect_higher_fleets`). With `protect_own_strength` (on unless set to false; it needs `protect_higher_fleets`, on
too) a move, and a kicked plan (below), is also turned down when a fleet's own strength drops while a lower-ranked fleet's rises, unless the lower fleets gain at
least the damage it loses (Fleet 1 at 10x Fleet 2: Fleet 1 −1% needs Fleet 2 +10%); own strength is the fleet's damage
with the other fleets as they were at the start. The planner's opponent never wears down, so Fleet 1 always falls just
after the others and its score counts mostly how long Fleets 2-5 last. Without the rule, the Nov 19 plan took armor from
Fleet 1's tanks for Fleets 2-3: Fleet 1 +1.39%, made of its own ships −1.62% and Fleets 2-5 soaking fire +2.97%. A spare going in (into an empty slot or for a fitted item)
needs no `min_gain`: it is one action and no other ship gives anything up. Rares last: a rare stays fitted only if no spare epic or
legendary of that section and size exists, or energy is short even with a spare reactor in place of a unit. Tanks keep
their defence (`tanks_keep_defence`, on unless false; Dec 6): a ship in the front row holds at least as many defensive
items of each section and size as it has now, so a tank trades defence only for other defence (a better plate, another
resistance unit), never for fire control or a damage wafer. Defensive: armor, engines, units without accuracy
(resistance, shield, HP, evasion, reactors) and wafers that raise armor, shield or resistance or lower damage taken.
The replays end too soon for a tank to die (Fleet 1 lost no ship in them, while Crescent died in 5 of the 8 reports and
Hunter in 6), so the fight alone sold tank defence for a little damage: the Dec 6 plan put Lupus FC 10 on Crescent for
Styx AKS 10, worth +0.16% to Fleet 1. optimize doesn't go on from an out/plan.json that breaks the rule.

Fleet 1 keeps its defence (`fleet1_keeps_defence`, on unless false; needs the replays; Dec 9): a Fleet 1 ship one of
whose items (as data/ has them) ends up outside Fleet 1, on a lower fleet's ship, in the spares or on the bench, must be
at least as tough against the opponents' fire (below) as it is now. Once any item of Fleet 1 is outside it (not
counting one still on its own hull gone to another fleet), every Fleet 1 ship must be, so no other Fleet 1 ship can make
up for one that gave something away: the 23:14 plan of Dec 9 sent Hunter's Cycad AKS 22 to Mycenae for a 15 and gave
Hunter Kthaw'keth's White Elm QA 24, so Hunter came out tougher and Kthaw'keth 5% less tough; the 01:40 one sent
Crescent's Damage Boost wafer to Mycenae for a Guided Shield Break, whose overload cuts Crescent's shield by 25%, and
made that up with Kthaw'keth's Mensa ALS 15. It goes by the item's first ship, so an item can't leave through another
Fleet 1 ship (Hunter to Pyxis to Mycenae). With nothing gone, moves within Fleet 1 are free (the flagship's armor to a tank), and a plan that leaves every Fleet 1 ship at least as
tough always passes (Crescent's Beech AKS 21 for a Pisces AKS 12, which resists more kinetic). Without it the Dec 9 plan gave Fleet 1's better armor and shield units to Fleet 2 for weaker ones:
Horologium QA 13 off Undead Zeus for a QA 10, Hydra QA 25 off Argo Lv80 #1 for a Centaurus QA 18, White Elm QA 24 off
Kthaw'keth Lv70 for a Lepus QA 14, Cycad AKS 22 off Hunter for a Beech AKS 13, Sculptor QA 13 off Mechanical for a
Centaurus QA 10. Each was worth 0 to 0.025% to Fleet 1 in the replays, where every Fleet 1 ship lives to the end, and
together about 8.5% to Fleet 2. In the 9 fights since Nov 28 Kthaw'keth died in 8, Mechanical in 7, the Argos in 11 of
18, Hunter in 6, Crescent and Pyxis in 5 (Zeus in none). optimize doesn't go on from an out/plan.json that breaks it.

With the same setting, while an item of Fleet 1 sits outside it, no Fleet 1 ship may hold a lower level of the same item
(Dec 14). The better copy in the weaker one's place costs Fleet 1 nothing (same item, same slot), so the toughness check
alone missed it: the 16:51 plan of Dec 14 gave Crescent's Chirico QA 15 to Agony Hecate (Fleet 2) for its QA 10, Fleet 1
-0.010% (below the 0.01% that counts) and Crescent 3.7% less tough, but still tougher than at the start through a Ficus
ALS 20 from Pyxis; Fleet 2 got +0.41%. An out/plan.json made before the rule gets its better copies back into Fleet 1
when optimize goes on from it. And whenever a plan is written (after the trim), a fleet ship holding a lower level of an
item the spares or the bench hold higher takes the higher copy, Fleet 1 first: the search's late finds and the trim
left a Svetovid PL 11 and a Callisto AMS 11 in the spares while Fleet 4-5 ships took or kept a 10. Placing spares of
other kinds still needs the fights (the scan after a run).

Tanks' toughness (`tank_toughness`, on unless false; needs the replays): how much of the opponents' fire it takes to
destroy a ship, through its shield, armor, resistance of each type, evasion and HP, by the fight's own rules
(duel.toughness). The fire is what the opponents of the reports with a loadout really dealt, each report weighing the
same: each of their fleets by the Strength Destroyed of ours the report credits it with (a weak fleet full of missiles
that falls in 10 s hardly counts; the replay's damage where a report lacks it), each ship of a fleet by its damage in
the replay, each gun by its damage per second with its attack bonuses (Planner.threat; worked out again at every run,
so each new report counts). Dec 6, 8 reports: laser 58%, kinetic 21%, missile 21% (their main fleets carry GRG lasers;
KOCMOHAXT alone is 89% missile); by guns alone, without what each fleet really did, it looked like kinetic 43%. A move
the fight turns down is still kept if no fleet loses 0.01% or more, it makes a tank it touches at least 0.2% tougher
and no tank it touches less tough: the replays end before tanks die, so the fight alone can't tell a resistance unit of
the type they shoot from a second one of a type the tank has plenty of. It never pays a tank's toughness with damage.
plan.md gives the mix and each ship's toughness, with its change against now. Blueprint
items (`"blueprint": true` in item_catalog.json, the rares you can make any number of) are in the spares in as many
copies as you hold rares of that slot type plus `blueprint_copies` (settings.json, 6): the search fits one wherever it
is the best rare, and plan.md lists the copies to make under "Blueprint items to make" (and says when it used them all,
so you can raise `blueprint_copies`). After the
first climb it keeps kicking the best plan with a few random moves and climbing again; each worker does this with its
own random order. A kicked plan is kept if it is better: with `fleet_first`, if the highest-ranked fleet it changes by
0.01% or more gains (counted as above); otherwise by the weighted score and, with `protect_higher_fleets`, if no fleet
loses while a lower-ranked one gains; with `protect_own_strength`, either way, if no fleet's own strength went to a
lower one (the kicks themselves are random moves nothing judged). Before writing, changes worth little are undone, so
the move list stays short: each goes back to how it was at the start as long as all the undos together leave no fleet
its `min_gain` (`min_gain_hull_move` for a hull) or more below the plan.

Refits: where no single move helps, every fielded ship is offered the best items for a whole section at once (armor,
units, weapons, armor+units+engine, everything) from the spares and lower-ranked fleets, judged as one move, and then
the two best refits of different ships in one fleet together. A tank gains little from one better plate and much from
a full set, and a tank that lives longer lets its fleet's damage dealers fire longer, so single swaps can miss both.
"Best" goes by the items' stats (each as a share of the best item of that slot size); the simulation decides.
`"refits": false` in settings.json turns them off.

**Upgrades.** Every item level (+1) and every hull level up to the next level or breakthrough within 10 levels is a
candidate, valued by the simulation and priced from costs.json. With budgets, each pick is the best gain per share of
the budgets it uses; later picks see earlier ones. With alloy, so is promoting each fitted item on the ladder into each
family of the next score and the same kind (costs.json `conversion`) that the ship's energy allows, at the level its
refund buys; apply-upgrades writes such a line as the old item replaced by the new one at that level.

Packages: one ship's level-ups bought together, valued and priced as a whole: its items +5 levels or to the top, the
defence items (armor, units, engine) or the weapons to the top, the hull to the top level, the hull +10 with the items
+5, and the hull and every item to the top. A tank's worth grows faster than its levels (each level adds a few seconds
of life; together they keep it alive to the end, and its fleet's damage dealers fire as long), so single steps
undervalue it: Mycenae's hull 37 → 80 alone is Fleet 1 +1.1% and its items to the top +3.4%, both together +7.1%. A
picked package is listed part by part, each with what it adds after the ones before and `[package Mycenae: ...]`, so
apply-upgrades takes its lines like any other. `"packages": false` in settings.json (`upgrades`) leaves them out.

**Ship ranking.** `python rank_ships.py` puts each ship of data/reference_ships.json (the configuration-reference
screens, all at Lv80 with Lv20 items) into a standard fleet of your hulls at the same level and fights the calibrated
opponent the same way (its fire split by row as calibrated, each scenario with its own row shares and strength ratio;
the fight is rank_ships.py's own, as the reference ships are screens, not hulls with items). A ship's tank value is the fleet's extra damage with it in the front row (it holds while the
others keep firing), its damage value the same in the main or rear row; soak is the opponent's raw damage it takes
before it dies. Conditional skills count as met, with the value without them alongside. Your hulls are compared with Lv20
score-125 items like the newer ships' references: their `items125` entries were computed with the planner from ships.json
(all enhancements on, the kinds of items you fit), and rank_ships.py uses them instead of the reference screen. Heimdall is a mothership: its
`carries` entry says which two of your ships it is assumed to carry; change them there.

## The data files (data/)

JSON files: open them in any text editor (VS Code shows mistakes as you type). Each starts with a `_note` saying what
it holds. Keep the commas and quotes; `check` names the file and entry if something doesn't read.

**ships.json**, one entry per hull you own. What you change: `level`, `fleet` (1-5, `null` for the bench) and
`position` (`Front 1`, `Main 2`, `Rear 1`, `Flagship`; numbered left to right as on the formation screen). The rest:

| Field                                    | What it is                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| ---------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `hull`                                   | the hull type (research.json's `ships` lists go by it). `name` tells copies of one hull apart by their level (`Nebula Lv31`; `Lam Lv30 #1` and `Lam Lv30 #2` when two share a level); a hull you hold one of keeps the hull's name. The commands that change levels rename them to match, and `python nsa.py rename-hulls` does it on its own                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                              |
| `class`, `rarity`, `leadership`, `slots` | as in the game; `industrial: true` keeps a hull out of the hull-level list                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| `weapon_types`                           | optional, for hulls whose weapon slots show a gun icon: `["mis"]`, `["beam"]` or `["kin"]` (a gun icon that only recommends a type is not a limit); the planner then fits only those guns. `leadership: null` keeps a hull out until you know it                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               |
| `hull_lv1`                               | hull HP, shield, armor and resistance at level 1 (from the Hulls tab)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          |
| `hull_wr_shown`                          | the hull resistance the Hulls tab shows at a level; fit-readouts keeps the hull value within it                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| `chips`                                  | what its chips give: `shd`, shield added to the hull's; a fight stat such as `dmg_taken` (Argo: 5 chips, 25k shield and -0.2, 20% less damage taken; a damage reduction multiplies with the others, the game's "Chip Update")                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    |
| `enhancements`                           | all of the hull's enhancements, each with `"enabled": true` or `false` and what it adds on the ship screen: `"Airtight Structure": {"enabled": true, "hp_pct": 1.0}` = +100% HP, `"Radar Precision": {"enabled": false, "acu": 2000}`. Set `enabled` to true when you activate one in the game; every command uses it from then on. `"promotes": "Appendant Armor"` replaces that enhancement's value (+70% → +140%); `"skill": "Speeding Strike"` replaces that skill's values while enabled. Both replace, they don't add: write the new total, the number after the game's → (Efficient Firepower +45% → +90% is `"attack": 0.9`, Advanced Ship Hull −19% → −38% is `-0.38`); a stat the enhancement doesn't name keeps the skill's own value. An entry with only a `_note` isn't modelled. Older files without the flags: run `python3 archive/migrate_enhancements.py` once. After enabling one that shows on the ship screen, a new readout and `fit-readouts` keep `check` matching. `"since": "2026-11-04"` (optional): fight reports from before that day count it as off when `calibrate` writes their setup |
| `skills`                                 | what the ship does in a fight, without enhancements (an enabled `Enhance ... skill` entry sets its enhanced value); its buffs for other ships stay on after it dies: `"Advanced Ship Hull": {"dmg_taken_hp": -0.23}`; `target` (default the ship itself: `fleet`, `fleet:DD`, `self+fleet:FF`) and `condition` (`count:DD==3`, `has:CL`, `shield_up`, `ships>=9`) where needed; several stats in one skill are fine. A subweapon strike of fixed damage after every N attacks of one weapon type: `"Missile Subcannon": {"strike.mis": 70000, "strike_per_level.mis": 5090, "strike_every.mis": 20}` (Troy, and Argo's Laser Subcannon with `.beam`; all the ship's slots of that weapon type count together, it never misses, damage bonuses count, attack bonuses and final damage don't). The per-level part counts (your PvE video shows Argo's strikes as jumps of 150k and more); `"strike_per_level_counts": false` in settings.json drops it. `extra_hits` (a strike that is a share of a shot) never misses either; `evd_pct_per_level` adds evasion % per ship level (Troy's Interference Overdrive); `no_attack` (1) stops the ship firing while its condition holds (Dzta'madr's Protection Force: `"target": "fleet", "condition": "time<12", "dmg_taken": -0.5`, and its own part `no_attack` for those 12 s)                             |
| `flagship_skill`                         | the same, active only while the ship is the flagship                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |
| `base`                                   | evasion and accuracy of the hull itself, without items or enhancements, fitted to the readouts                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| `adjust`                                 | a correction to a multiplier where the readout and the rules disagree (Undead Zeus resistance)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| `check`                                  | what I couldn't verify                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |

A ship without `base` isn't used. A spare hull (not assembled in the game) is a ship with `fleet: null`, no items in
items.json and its enhancements as you have them: Gloon Lv30, Demeter Lv30, Lam Lv1 and Vida Lv1 copy their hull
values, skills and base from the hull of the same type, and so do Caelum Lv30, Vida Lv30 #2, Tigris Lv30 and Ophion
Lv43 in the fleets (Nov 29), and the 52 Lv1 copies of Dec 20 (Nebula Lv1 #1-#7 ...). A hull the data has no ship of
takes its values from its own screens: the Lv1 hull entry and level-up screen give HP, shield, armor, resistance and
accuracy (Grim Eclipse, Honor, Fury Zelos and Krang, Dec 20); slots and leadership show on neither, so they came from
the reference configurations (reference_ships.json) and Krang's leadership is null until seen. The search can bring
any spare hull into a fleet with spare items.

**items.json**: `ships` lists each ship's items as `"Phoebe GRG 15"`, with `" ×2"` for two; `spare` lists the rest.
Moving an item: move its line. Levelling: change the number. Reactors and rares have no level (`"rare medium beam ×3"`).
`spare_hulls` lists every hull in no fleet and not destroyed, one line each (`"Caelum Lv1 #1: legendary DD, Lv1, 0/6
enhancements, leadership 54"`), legendaries first, to have them in view. It is made from ships.json: every nsa.py
command that writes data/ writes it again when it ends (`--no-commit` too), and plan_items.json lists the plan's.
Nothing reads it, so editing it changes nothing: change ships.json instead.

**item_catalog.json**, one entry per item family: `section`, `size`, `rarity` (`blue` for rate 65, levels to 20, `epic`,
`legendary`, `rare`, `reactor`), `score` (how good the item is, as the Item list's Score column and the wiki's rate: epic
80, legendary 100, Starburst GRG and Clotho GRG 110, Hicks AM and the other 125 families from the Nov 8 screens, the
families above them from the wiki tables in allItems.md; it picks the cost table and breaks ties
when two spares do equally well), `energy`,
`gun` (beam, kin, mis), and the stats: `per_level` holds the level-1 values of the stats that grow
(atk, hp, shd, armor, wr, acu, evd), `fixed` the ones that don't (cd, sp, acu of guns), `shown` levels where the game
shows another number than the rule. `wr` is one number for all three resistances or `[kinetic, laser, missile]`. A new
item: copy a family of its kind and put in its level-1 values (or a level-L value divided by 1 + growth x (L - 1)).
`growth` on an entry replaces its rarity's (settings.json stats.item_growth_per_level) where the wiki's level-1 and
level-30 values need another (Onyx GRG, Holzer GRG and a few research items). `source` (where it comes from) and `skill`
(an item skill such as Battle Rending, not modelled) are for you; `_note` on an entry says its level was guessed (the
wiki gave one value per stat). **item_wiki.json**: every item on the wiki as the wiki gives it, X-size items, legacy
weapon arrays and incomplete rows too, with `in_catalog` naming the entry the planner uses.
Rare stats are my estimates from your readouts, except the 17 with `"blueprint": true`, from their item screens (their
energy isn't shown there: it is that of the other rares of the same slot type). A blueprint item you have made goes in
items.json like any rare (`"Unicorn PL ×2"`); apply-plan adds the ones a plan made.

**Wafers** (since Nov 20): every legendary hull has one wafer slot in its engine section (section `Wafer`, size `W`; the
planner adds it, ships.json needs nothing). A wafer has no level and gives EVD 350 on the screen (`fixed`), an activation
effect in a fight (`effects`, in the skills' terms: `damage`, `damage_vs.BB`, `armor_pct`, `shd_pct`, `dmg_taken_shd`,
and `damage_vs.shielded.beam` / `.mis` for damage to ships with a shield) and a System Overload Impact (`overload`),
which the planner counts as always on (`wafer_overload` in settings.json). The overload is rolled per wafer (your two
Dreadnought Special Attack I have different ones) and Reconstruct rerolls it, so each wafer has its own catalog entry
named with its overload in brackets: `"Republic Damage Boost Wafer I [missile -18%]"`. Effects outside a fight (FTL,
repair and Maintenance Robot costs, subships of a mothership) are only in the entry's `_note`. After a Reconstruct, add
an entry for the new roll and rename the wafer in items.json. The search moves wafers like any item (only into wafer
slots); upgrades leave them alone. Any wafer fits any legendary hull; Republic and Scavenger wafers differ only in the
effects they can roll. `python wafer_report.py` (`--from-plan` for out/plan.json) writes out/wafer_report.md: the best
spots for each spare wafer, and the fitted overloads by what the fleets gain without them, the one to Reconstruct
first at the top.

Wafers come in tiers I, II and III with EVD 350, 600 and 1,000 (a tier II or III wafer: `"fixed": {"evd": 600}`).
Reconstruct (reforging) takes Standard Wafer Calibrators for tiers I and II, Rare Wafer Calibrators for tier III. The
effects a wafer can roll, and the stat to write under `effects` (in a fight, a share: 0.15 = 15%):

| Effect | Republic | Scavenger | Stat |
| --- | --- | --- | --- |
| Damage in combat | I | I | `damage` |
| Damage to enemy FFs / DDs / CLs / BBs / DNs | I | | `damage_vs.FF` ... `damage_vs.DN` |
| Laser / kinetic / missile damage to ships with a shield | I | | `damage_vs.shielded.beam` / `.kin` / `.mis` |
| Damage to ships without a shield | | I | `damage_vs.unshielded` |
| Shield / armor / resistances in combat | I | I | `shd_pct` / `armor_pct` / `res_pct` |
| Shield damage taken | I | I | `dmg_taken_shd` (negative) |
| HP damage taken from FFs ... DNs | | I | `dmg_taken_from.FF` ... (negative; the model has no HP-only version, so it cuts shield damage too) |
| Shield and HP damage taken | | III | `dmg_taken` (negative) |
| L / M size weapon damage | III | | `damage.L` / `damage.M` |
| Repair and robot costs, subships, FTL | I | I | not in a fight: `_note` only |

The rest (Republic III: crit chance, an attack every 10 s by kinetic resistance, true damage of subweapons, missile
cooldown, damage while shields are on, subship accuracy; Scavenger: resistances or armor when HP is low, damage the lower
the HP, damage while shields are on, damage for the strongest ship, armor for one resistance type) need a condition or a
mechanic the wafer entries can't express yet: tell me when you roll one.

**research.json** holds every bonus your account gives, by its game name, in the parts the game has: `Research`,
`Alliance research`, `Alliance buffs` (territory), `Base buildings`, `Faction`, `Manuals` (the Gaia Manual and its
sub-manuals), `Talents` (with the unique talent) and `Titles`. A part may hold groups (a manual). An entry lists what it
gives now, as the game shows it: `"Hyper Energy Theory": {"level": 5, "max_level": 50, "laser attack %": 7.5}`; when you
level it, change the number and the level (`"step"` says by how much a level adds; research-order uses it, with
`"level"` and `"max_level"`; elsewhere `"_per level"` is only a note). The stat
names an entry can use are in the table below; a name it doesn't know is an error that lists them. `"ships"`: the hull types an entry is for (the
Gaia sub-manuals); `"applies_to"`: `class:DD`, `rarity:legendary` or a list; default every ship. `"enabled": false`
switches one off (a territory buff you lost). A title's stats are its unlocked bonus; `"equipped bonus"` counts while
`"equipped": true`. Ship-screen stats work on the ship screen as the game shows them; damage, damage taken … in combat
only (`"target"` and `"condition"` as in effects.json). What the file doesn't explain stays in settings.json
`stats.base` (armor 0.998, resistance 0.99, attack 0.059: fitted to your readouts), each ship's base evasion and
accuracy in ships.json (its hull's own) and admirals.json `leadership.other` (100). `python nsa.py bonuses` lists it all
with the totals for every ship. Older files (lower-case research/talents/manuals, `"value"`) still read.

Stat names for research.json. Those ending in `%` take percent (7.5 = +7.5%); the others are plain numbers. `beam`
works the same as `laser` (`beam attack %`).

| Stat                     | Where it works | What it is                                                             |
| ------------------------ | -------------- | ---------------------------------------------------------------------- |
| `HP %`                   | ship screen    | HP                                                                     |
| `shield %`               | ship screen    | Shield                                                                 |
| `armor %`                | ship screen    | Armor                                                                  |
| `resistance %`           | ship screen    | All three resistances                                                  |
| `laser resistance %`     | ship screen    | Laser resistance (kinetic resistance %, missile resistance % the same) |
| `resistance`             | ship screen    | Resistance added as a number to all three (the hull improvements)      |
| `attack %`               | ship screen    | Attack of every weapon                                                 |
| `laser attack %`         | ship screen    | Attack of laser weapons (kinetic attack %, missile attack % the same)  |
| `accuracy`               | ship screen    | Accuracy, a number                                                     |
| `evasion`                | ship screen    | Evasion, a number                                                      |
| `damage %`               | fight          | Damage dealt                                                           |
| `laser damage %`         | fight          | Laser damage dealt (kinetic damage %, missile damage % the same)       |
| `final damage %`         | fight          | Final damage, multiplies after damage %                                |
| `damage vs CL %`         | fight          | Damage dealt to cruisers (FF, DD, CL, BB, DN)                          |
| `damage taken %`         | fight          | Damage taken, -5 is 5% less                                            |
| `HP damage taken %`      | fight          | Damage taken on HP only (shield damage taken % on shield only)         |
| `damage taken from BB %` | fight          | Damage taken from battleships (FF, DD, CL, BB, DN)                     |
| `evasion %`              | fight          | Evasion in percent                                                     |
| `armor penetration %`    | fight          | Armor penetration (resistance penetration % the same)                  |
| `real damage %`          | fight          | True damage: this share of each hit ignores all reduction (0.5)        |
| `leadership`             | admirals       | Added to every admiral's leadership cap                                |

**effects.json**, the bonuses in a fight that are neither a ship's, an admiral's, nor research, talents or manuals. Ship skills are in ships.json and admiral skills in admirals.json; the stat, target and condition names below
are the same there.

| owner | `all` (research, talents); `fleet:N` and `ship:NAME` still work for an admiral or ship skill kept here (not for a fleet whose skills are in admirals.json) |
| kind | free text: skill, flagship, admiral, research, talent |
| condition | empty, or comma-separated: `flagship` (only while the owner is the flagship), `count:DD==3`, `count:FF>=2` (living ships of a class; at the start with `live_class_counts` false), `has:CL` (the fleet starts with a cruiser), `ships>=9` (the fleet starts with 9 ships), `shield_up` (while the receiving ship's shield holds), `time<12` (the fight's first 12 s; `time>=12` after them) |
| target | `self`, `fleet`, `fleet:DD` (or `fleet:DD/CL`), `self+fleet:FF`, `all` |
| stat | `attack`, `attack.beam/kin/mis`, `damage`, `damage.beam/kin/mis`, `damage.L/M/S` (weapon size), `damage_vs.FF/DD/CL/BB/DN`, `damage_vs.unshielded`, `damage_to_shield`, `damage_hp_shielded.mis`, `final_damage`, `acu`, `evd`, `evd_pct`, `hp_pct`, `shd_pct`, `armor_pct`, `res_pct`, `armor_pen` (or `.beam` …), `res_pen.beam` …, `shield_pen.mis` … (added to the gun's own shield penetration: 0.35 = +35 points, at most 100%), `dmg_taken`, `dmg_taken_hp`, `dmg_taken_shd`, `dmg_taken_from.CL` …, `volley` (extra strikes: share of each gun's attack per second), `extra_hits.beam` … (extra strikes as a share of the gun's hits), `mega_cannon` (damage per second per kinetic resistance), `armor_per_res.beam` (.kin, .mis: armor in combat per point of the ship's own resistance of that type in combat; Pacificator's Reflective Armor, 0.2, enhanced 0.5), `no_attack` (the ship doesn't fire), `true_dmg` (true damage: the share of its hits that ignores all reduction, 0.005 = 0.5%) |
| value | fractions for percentages (0.28 for +28%), negative for less damage taken |
| screen | `true` if the in-fleet ship screen includes it (as an admiral's `fleet_bonus` is) |

Damage against a ship class counts by the opponent's class mix in settings.json (`targets_class_mix`), damage taken
from a class by `fire_from_class`.

**admirals.json**: per fleet the admiral, its `level` (the leadership cap is `leadership.base` 100 + `per_level` 15 ×
level + the leadership in research.json + an optional `leadership_bonus`; `bonuses` shows the sum, what each fleet
uses and the total), `fleet_bonus`, `skills`, the classes each formation slot takes, the row bonus per Formation Perks level
and the current row levels. When you level a row, change its number in `row_levels`.

- `fleet_bonus`: what the in-fleet ship screen includes, `{"armor_pct": 0.14}` (Jane).
- `skills`: what the admiral's skills do in a fight, by name, written like a ship's skills in ships.json plus a
  `level`. When you level a skill, change its `level`; 0 means not learned (it does nothing). The value at a level:
  - `"per_level": {"armor_pct": 0.015}`: that much per level (level 4 gives +6%);
  - `"by_level": {"acu": [40, 85, 120, 160]}`: the game's value at each level, for a skill that doesn't grow in equal
    steps (level 3 gives +120); the list needs a value up to the current level, more are fine;
  - a plain stat, `"damage": 0.085`: the same at any level (for a skill whose level isn't written in).
    The target is the whole fleet unless `target` says otherwise (`fleet:DD`); `condition` as for ship skills (`has:CL`:
    the fleet starts with a cruiser); `"times_with": {"ships>=9": 1.5}` multiplies the effect by 1.5 while that holds
    (the Volley skills, Power Augmentation, Guerrilla Master), `{"ships>=9": {"damage": 2}}` only the stats named
    (Shield Destruction's damage part); `max_level` is optional and only checked against `level`. A `by_level` list
    may hold `null` for levels you haven't seen.
  ```
  "Safeguard: Cruiser": {"level": 4, "condition": "has:CL", "per_level": {"armor_pct": 0.015}}
  ```
  `python nsa.py check` lists each fleet's admiral bonuses as the model uses them. An older data folder with the
  admiral rows in effects.json (owner `fleet:N`): run `python3 archive/migrate_admirals.py` once; it moves them here with the
  same values. The skills in admirals.json now are
  from your skill screens of Nov 7 (each admiral: Steady Output, a class skill and a third skill), with the value at
  the current and the next level; all of them grow in equal steps from level 1. Defense: Battleship shows 3.1% at 2
  and 4.7% at 3: 1.55% per level fits both.

**costs.json**: item level costs `[Fluid, Hyperfluid]`. `item` holds them by size for scores 80 to 110 (Clotho GRG at
110 costs exactly that table; epics are assumed to as well). `item_by_score` gives a score its own table where it costs
something else: score 125, Medium from your Hicks AM totals, Large and Small scaled from it like the item table (estimates
until you see a 125 L or S level-up cost); 156, 195 and 244: the 125 table times the ratio of your Hyperfluid totals to
level 30 (Nov 15), Fluid scaled the same (an estimate). `item_score_factor` multiplies `item` for a score without
its own table (1 for 80 and 110 now). Hull level costs `[Cube Fiber, Hypercube]` by rarity and class. Exact where you
gave them, interpolated elsewhere. `conversion`: promoting an item to the next score of `ladder` ([100, 125, 156, 195,
244]) up to `open_to` (the highest score promotions reach on your server: 125 now, raise it when the next step opens,
null for all): `alloy` per score promoted from, section and size (engines double, small items stop at 156), `not_targets` (items of a
ladder score that come from industrial research, not promotion),
and `same_kind` (true: a gun stays its gun type, a unit its kind, an armor plate armor or resistance; set false if the
game takes any item of the section and size), `closest_cd` (true: a weapon converts into the one with the
closest cooldown, so Iapetus GRG 3 s goes to Tatlin GRG, Canes Venatici GRG 4 s to Rothko GRG, Cancer GC 1 s to Kowal GC
and Phoebe GRG 3 s to Rouault GRG 4 s, the only small one), and `only_from`: a new item that only the items listed
convert into, where the other rules would allow more.

**settings.json**: `fleet_first` (on), fleet weights (only used with `fleet_first` false: Fleet 1 = 8x Fleet 2, 10x
Fleet 3, 70x Fleet 4, Fleet 5 near zero; Fleet 3 is kept high enough that its best ships stay in Fleets 1-3, the
Heaven's Veil fleets), minimum
gains, the rules switches, scenarios, the opponent defaults, `stats` (the ship-screen rules above, with the hull
research per hull type), level limits and the resource exchange rates used for rankings without budgets.

**fights/\*.json**: one file per battle report. `fleets` holds each fleet's life (s, the report's "Time of Survival"),
damage ("Damage Dealt", hull + shield) and strength destroyed; `ships` per fleet each ship's damage and life, under the
name the report shows (`Sceptrum (Front)` tells two Sceptrums apart by row). `"alive": true` on a ship or fleet: still
there when the fight ended (the report's 1/1), so its life is the fight's length. `opponent_strength` and
`our_strength` are the two strengths the report shows; `opponent_lost` the strength the opponent lost (all of it when
you won), `result` victory or defeat. `setup` is the line-up the fight was fought with (each fleeted ship's fleet, position and level, its
items, under `enhancements` the ones switched on, under `admirals` each fleet's row and admiral skill levels, and under
`research` research.json as it was, without its notes); `calibrate` and `replay` simulate the report with it (ours, and
the research that stands in for the opponent's), so moving ships, levelling a hull, a row, an admiral skill or a
research, or switching on an enhancement later doesn't change the fit. Leave `setup` out of a new report: the first
`calibrate` writes the current line-up into it, and `apply-plan`, `apply-upgrades` and `set-level` do the same for
every report without one before they change anything. So add a report before you make the next changes (or give the
enhancement a `since` date). Set `use_for_calibration` to
false for a report you don't want in the fit. Then run `calibrate` again. Older reports count less: half the weight per
settings.json `enemy.report_half_life_days` (14) before the newest report, because what a report can't keep of its
day drifts away (the reports before Dec 4 keep the research of Dec 3), and opponents change (out/calibration.md shows each report's weight; null counts all the same).

`opponent_detail` is the opponent's side of the Smart Analysis screens, per fleet: `kills` (its "Strength Destroyed",
the strength of ours it destroyed), its `ships` with their rows and which it `lost`. In every report so far one of its
fleets did nearly all the killing (Nov 28: 90%, 92%, 99%) and the others fell in the first minute; the "fleets"
opponent model is fitted to that. A fleet's `strength` (its power, say from the opponent's profile) can go there too:
calibrate then splits the opponent by those instead of the fitted split.

**fights/loadouts/\*.json**: the opponent's fleets as its fleet screens show them (tap its name in the report, then each
ship), named as the report. Those screens show the bare ship: its hull at its level plus its items, without research,
enhancements, breakthrough or admiral (Nov 29: rebuilt from their items and levels, the 10 ships with every item named
match HP, shield, armor and DPS exactly; the same hull of ours at the same level shows 1.5-3.7x the HP and 1.9-3.6x the
DPS). In the fight they have about 2.7x the HP + shield and 3x the DPS the screens add up to: KOCMOHAXT's 45 ships show
8.1M HP + shield, and we dealt 23.0M destroying them. `replay` rebuilds them that way (below); the two opponent models
of calibrate take only shares and averages from the screens, so for them it doesn't matter. Per ship: per fleet its ships with row, level, power, leadership, the stats of the ship screen (DPS,
accuracy, HP, shield, armor, evasion, kinetic and beam resistance), their item levels (`components`) and `items` by
section (each slot's catalog name where the user named its icon, "legendary L2" where not yet, else its rarity), their skills, and
`weapons`: each weapon's size and type ("L mis", "M kin", "S beam"), told by its icon and checked against the ship's
accuracy (kinetic about 2,000-2,600, missile 4,100-4,700, laser 6,200-7,300). `hidden_weapons`: weapons the screen
cuts off (a 7th slot), counted as copies of the last one; `stars`, where read, its enhancement stars (`replay` needs them:
without, it takes all six from Lv70 and 3 below). The "fleets" model takes each of
its fleets' fire (DPS with the ships' own "Damage +N% in combat" skills), HP + shield, evasion, armor and resistance
(with their own evasion and armor skills) from there, and fits only what the fight adds: how our fire spreads over its
fleets, an evasion bonus and an armor and resistance factor (admiral, formation). A report without one gets the
loadouts' average opponent, by rank. Both models take the opponent's fire by type from the weapons
(settings.json `enemy.fire_mix_from_loadouts`): each ship's fire split over its weapons by size (L 1.6, M 1, S 0.32,
the catalog's attack per second), each fleet weighted by its share of the kills (a report without kills per fleet: the
loadouts' kills by rank, the strongest fleet about 94%). A report with a loadout is fought with its own; the others,
and the planner, with their average (Nov 28: kinetic 44%, laser 22%, missile 34%, from GT9904's 63% kinetic to
KOCMOHAXT's 85% missile). It fits a little worse than the even split (loss 144.27 against 141.07, nearly all of it
KOCMOHAXT, a loss in the model with its missiles), a sign that `accuracy` and `shield_pen` by type rate missiles high
against kinetic; it's kept because it's what the opponents fire (`false` goes back to `fire_mix`). Nov 28: momoyu, GT9904,
KOCMOHAXT and GuardianSix, read after the fights (a player may have
changed something since). Their strong fleet holds about two thirds of their power but only half of their fire and
two fifths of their HP + shield, and is the toughest: evasion 4300-5100 against about 3400, armor 1300-1700 against
400-800.

**Importing a fight** (`python3 nsa.py import-fight photos/capture-<date>/`, nsalib/fightreport.py and
nsalib/screens.py): from the screens of a capture (below) it writes the fight report, data/fights/<date>_<opponent>.json
(the date from the capture folder's name): from the result screen the result, both sides' strength, strength lost
and ships, and per opponent fleet its kills ("Strength Destroyed"), ships, rows and losses (opponent_detail); from
Smart Analysis, View More, Fleet Data, per fleet and ship of ours its damage ("Damage Dealt") and life ("Time of
Survival"); from the Battle Report the round log, data/fights/rounds/<same>.txt, each fleet hit of a round once (its
clocks the longest run no more than 10 minutes apart, so a misread one stays out: Backstabber, Dec 10, 23:21:46 read
as 28:21:46, 18,131 s into a 141 s fight; a fight past midnight keeps its order). Each
of those screens is a list that scrolls, and a frame shows a stretch of it: the stretches are put together where they
overlap (Smart Analysis sorts its fleets by the column chosen: they go by their names there). A stretch whose fleet
line is scrolled out of view goes to the fleet whose ships, as the other column lists them, it holds (and a fleet whose
line no frame shows gets the longest life of its ships); a frame the result screen shows through, on the way back to
it, is left out (its rows are a mix of both screens); a value one frame misreads is the one the others agree on. A
sparring ("Sparring Completed": no "Victory" or "Lose") is lost by the side left with no ships. Dec 10 (llicariusil):
the reader had Fleet 1's lives, whose line stayed scrolled away, and Fleet 5's, mixed with the result screen, as
not read, and the fight 102 s long for 150; now it reads them all. A fleet line whose word the OCR can't read (Chinese
"舰队 2" came out as "AЛ.BA 2", "НЛВА 2", "ÁM BA 2" ... from frame to frame: DKING, Dec 10, and GT9904 on Dec 2, 14
fleets for 5) is the same fleet as another short word with the same number; one read with no word at all ("Strength
Destroyed: 28,5K") is the fleet of that value, so the ships below it no longer go to the fleet above. The checks go to out/import.md: a ship without its damage or life, a side whose lists have fewer ships than it counts (a list cut at
the bottom), a round log shorter than the fight. The new report gets the line-up as it is then (its setup: fought with
it). Then the opponent's loadout (below), sorted by that report. Nov 30: a capture of 404 screens became the report
(each fleet's ship damage adding up to its total, its longest life its own) and the 45 ships of the loadout in two
seconds once the screens were read; replayed with the rules fitted on Nov 28 (not on it), the model lost at 109 s
against the real 114 s, Fleet 1 dealing 15.58M against the real 16.80M.

**Importing a loadout** (the same command, or screenshots: `python3 nsa.py import-fight photos/`): after the fight, tap the
opponent's name, then for each fleet its fleet screen and each of its ships, and put the screenshots in photos/ (or
any folder; several opponents in one batch are told apart by the name on their fleet screens). It reads them with
macOS Vision (tools/shot.swift, built on first use; about 3 s a ship screen, each screenshot read once, its reading
kept in .nsa_shot/ beside it) and writes data/fights/loadouts/<report>.json for the newest report against that player
(`--report` names another). The report's Smart Analysis lists sort the ship screens into its fleets and give the rows,
so the order of the fleets and the fleet screens' own names don't matter (players name their fleets "[1]" or "**").
Where the fleet screens between the ships read a fleet number each, the ships are cut where it changes and each run
goes to the report's fleet it shares most hulls with; that cut is kept when it matches at least as many of the
report's ships as the hulls alone. A list the report cut off at its end then no longer caps its fleet (Finan, Dec 10:
the report listed its Fleet 4 as Caelum alone, and 5 of its 9 ships went to Fleets 1 and 2 or were left out). A ship
the list lacks gets the row its hull, or else its class, has most in the loadouts so far, from the list's last row
on (the list runs Flagship, Front, Main, Rear), and is listed to check. A ship seen in several frames one after the
other (a video: between two visits to the fleet screen) is one ship, its values from the frame read best and what
that one lacks from the others, and each item slot's level as most of its frames read it (a clean read counts twice;
its icon stays the best frame's, as another frame's can be still fading in). A level reads "LV.1O", "LV.LO" or
"Lv:]1" as 10, 10 and 11, and where the level band reads "Lv.1" and the line under it "LV.10", the band lost a digit
(10 on the images: DKING's Dygra, Backstabber's Honor, Dec 10); frames of one hull and power, where the report lists fewer of it, are merged even
when the level is read two ways ("Lv.1 | Koliada" read as 11, GT9904 Dec 2). A sparring event (Collaborative Simulation)
shows the opponent's fleets as a card ("[USSx]llicariusll", its strength, "Server: 311", a "Sparring" button) beside
the fleet's rows, with the fleet picked in a dropdown: that counts as its fleet screen, the player read from the tagged
name on the card. A ship screen still fading in over the fleet screen or that view (its text has "Server:", "In
Progress" or "Collaborative Simulation") is left out: read as a ship of its own, half of each and without its stats,
41 such frames made 13 phantom ships of 56 on Dec 10 (43 without them, as the report counts).
Items are told by their icons against data/icons.json, the icons of the loadouts checked by hand and the ones
numbered since; a legendary without a name gets a number as on icon_sheets/1_legendary.png (L123 on, look-alikes of one
section and size one number, the library keeping them so the next import knows them) and is drawn on
icon_sheets/new_<report>.png with where it was seen. Name them in icon_sheets/LegendaryItems ("L123 = Russolo GC"), then
`python3 nsa.py name-icons` writes the names into data/icons.json and every loadout (an imported one's weapon gets the
item's type as well); a name not in item_catalog.json, not legendary, or of another section or size than the icon is
left out and said. Only weapons' names matter to the replays (a named gun is rebuilt from the catalog); a ship's other
items come in its screen's stats anyway. Nov 30: 18 slots of Crownstec's ships, 9 icons (L2 of Nov 28, on 12 ships, and
L123-L130). A hull ships.json has
gives the slot sizes and the 7th weapon behind the skill panel. out/import.md lists what to check on the images: a
level not read, a legendary icon not known yet ("legendary ?": name it in icon_sheets/LegendaryItems), a weapon type
guessed, a ship the report doesn't list. Fix those in the loadout file, then `python3 nsa.py import-fight photos/
--learn` keeps its icons for the next opponent. A loadout data/fights/loadouts/ has already isn't written over
(the new one goes to out/import/<name>.loadout.json, beside the report's <name>.json; `--replace` writes over it). Tested on the four loadouts of Nov 28 (169 ships), each
read with only the other three's icons: hull, level, stars, class, power, leadership, every stat, the fleet, the row
and the hidden weapons all right; item levels 99.7-99.9%; items 96.5% (weapons) to 99.5% (armor), weapon types 97.8%,
nearly all the misses on the check list. With all four's icons: weapon items 99.8%, types 99.3%, the rest slots I had
typed wrong by hand (the item's own type disagreed). About 3 s a ship screen to read (9 at a time: 191 in 3-5 minutes),
then seconds.

**Capturing on the Mac** (`python3 nsa.py capture`, tools/capture.swift): with the game open on this MacBook, it
records the game window (not the rest of the screen) into photos/capture-<date and time>/video.mov, 5 frames a second
(HEVC, about 1 MB for 15 s of a still screen), until Ctrl+C or `--minutes N`; then it takes the screens worth reading
from the video into the same folder, without the window's title bar: a frame each time the screen changed and then held still: a new screen, or a scroll that stopped (while a list keeps scrolling,
also whenever half its lines are new). It compares the screens by their picture, drawn small, and by their text,
read quickly each look: parts that keep moving (the ship turning, the background) don't count, another fleet's name
or a log's next lines do, and a screen with the same picture and text as one saved already isn't saved again (the
fleet screen you come back to between ships). The video stays: if a screen is missing, `python3 nsa.py frames
<video>` takes them again (`--per-second`: how often it looks, default 4), without fighting again. Taking them is
quick: 78 s of video in 11 s (the 56 screens of a test video of Nov 29's capture, every one found again). Go through the fight
report as you'd take screenshots, stopping a moment on each screen (the round log and Smart Analysis scrolled a screen
at a time; scrolling on is fine too), then the opponent's fleet screens and ships. It only
looks: you tap and scroll (scripted clicks or scrolls would be the automation the game's terms forbid, 7(e)). macOS
asks once to let the app you run it from record the screen (System Settings > Privacy & Security > Screen & System
Audio Recording). The Mac's window is 4:3 (2134 x 1601 pixels), the iPad's screens 1.44:1: the game lays the iPad's
screen out scaled to the window's width, a ship screen's header at the top and its stats, items and skills at the
bottom, and tools/shot.swift maps its places that way (a window wider than the iPad's isn't measured: those screens
are left out). The Mac's numbers come in its locale ("4,62K", "592.588"); both ways are read. A ship screen's stats
list shows 9 of its 11 rows on the Mac: keep it scrolled to the top (DPS first; it stays where it was from ship to
ship), or scroll it once each way on a ship, and import-fight merges the two frames (Resist Missile, the 11th row,
then goes into the loadout as res_mis, which the replays use for missile fire; without it, the beam resistance).

**Reading the spare items** (`python3 nsa.py capture-spares`, then `python3 nsa.py import-spares photos/spares-<date>/`,
nsalib/spares.py and tools/boxes.swift): record the item list with Not Installed ticked and go through each tab
(Engine, Weapons, Armor, Units, Wafer), scrolling slowly. Filters are fine (Legendary, Epic, one size at a time). A
frame with All or Installed ticked instead shows the items on ships too: tools/boxes measures the three boxes'
centres, and such frames are left out and named (Dec 6: frames 4-9 had All ticked and gave eight fitted engines,
Feininger PE 17 x2 among them, as spares). An unknown name whose detail panel is a catalog item ("Janus Legendary", the
quality filter's word read into the tile's name) is a misreading, not a new item. The
list shows each kind of item once, as a tile: its size and level, how many, its name. Identical items stack into one
tile, so a tile seen in any frame is the whole count of that item at that level, and where the list was scrolled
doesn't matter. Each tile's count is read again enlarged four times and its level line twice (tools/boxes): the
reading most of them agree on wins, then the one most frames agree on. A lone digit reads badly, a 6 as a 9, so the
count is read together with the name under it; still, the enlarged readings turn a 6 into a 9 and a 9 into a 6, often
all of them, so a count of 6 or 9 is the whole-screen reading's, which has been right every time (Dec 20: Apus PM 1,
Ognebog PL 1 and Svarozhich PL 1 showed 9 and the old rule, "read both ways is a 6", took 6; Dec 9 had taken 9 for
Eridanus AM 1 and Karna GDS 10, which showed 6). A frame without one leaves it to the others; with none at all it is a
6 (so it was in every recording up to Dec 9), and import-spares says so. Each tile
is also followed from frame to frame (the same item in the same column, where the scroll puts it, the shift most of the
two frames' shared tiles agree on), and its level is the one its readings in all those frames agree on: on Dec 9 a
"Lv: 1" read as 11 in a single frame gave three ghosts (Karna GDS 11 x2, Lada GDS 11 x2, Kostroma SG 11). A tile whose
top is scrolled out of view still counts once followed: it gets its level from the frames around it (a cut "Lv: 10"
reads as 1, so its own isn't read), and its count is one more reading. The filter panel fading in over the list can
hide a name (Dec 9: "Resistance" over Lelia, read "Relia ance", so Lelia NA 1 was dropped): close it before scrolling
on, or check what import-spares says went missing. A frame's tab is the one its tiles' names belong to in
item_catalog.json, with the size letter telling families of two tabs apart (Coma AE, M, and Coma QA, S). The hull and
industrial tabs are skipped, and so are rares, which the spare list doesn't keep. Hull tiles are told by their level
line, which has no size letter ("Lv: 30", an item's "M Lv: 10"), not by the detail panel: after a switch from Hull to
Engine the panel keeps the last hull picked (Dec 20: the whole Engine tab was left out, while frames with an empty
panel read the Caelum and Posvist hulls as Caelum AE and Posvist PE 30). Hulls and battle computers aren't read: add
new spare hulls to ships.json and computers to computers.json by hand. Size-W weapon arrays (Itakka KA)
fit no slot the planner knows: skipped, and named. A wafer's tile ("Republic B...") doesn't tell it apart, so tap
each wafer and scroll its text to the end. Its name, activation effect and overload give its catalog name
("Republic Reserve Wafer Shield I [damage taken +13%]"). One the catalog doesn't have yet is added from that text, and
the count is checked against Wafer Storage. An item the catalog doesn't have is added from its detail panel (tap it): its
size, level, score (rarity), energy and stats, the levelled ones divided back to level 1 with the rarity's growth. The
panel rounds (8,04K), so they come within about 0.1% (Dec 3 test, five known items taken out of the catalog and read
back). It shows every change against data/items.json before writing. A tab, or a tab's rarity and size, the
recording didn't show keeps its spare entries. capture-spares looks 10 times a second at the video: a wafer's text
scrolled through needs it (at 4, the Projectile wafer's overload line never showed in full). Dec 3: 244 s of video,
128 screens, 165 spare items, every one as read by hand, in about 40 s (screens already read: seconds).

**Replays, ship against ship** (`python3 nsa.py replay`, nsalib/duel.py): each report with a loadout fought again
with the opponent's own ships, rebuilt from the bare screen values: times its hull's research (ours stands in for
theirs), the breakthrough of its level, its enhancements by its `stars` (all six from Lv70 where the loadout has no
stars, else 3), and the skills of ships.json's copy of its hull; our admiral of the same fleet number stands in for
its admiral. A hull ships.json doesn't have gets a stand-in from data/reference_ships.json (duel.stand_in): its skills
there (on itself, on its fleet's ships of the classes named, its subweapon strike, its flagship skill) and six
enhancements adding up to its `stand_in_enhancements` (HP, shield, armor and attack bonuses estimated from its reference
screen against an opponent's copy with its items swapped, Max and Fury Zelos since Dec 10), else to what ours of its class
get. Without them, Dec 10's Fury Zelos had 327k HP for about 626k, and Max's +32% final damage for its fleet's cruisers
(three Athenas, Yz and Dzta'madr) was missing: the model won that fight, lost in the game; with them it loses, as the
game did. Every gun meets every ship it can hit, with its own accuracy against that ship's evasion; a fleet's fire
spreads evenly over the other side's living fleets (the game picks one at random each round, the round logs show it;
`--mc 100` picks one per round as the game does, 100 times) and within a fleet by row. What no report shows is fitted
to them with `--fit` (data/duel.json; calibrate rewrites calibration.json, so they are kept apart): each side's fire
factor (their research and admirals against ours). The armor and resistance formulas (the wiki's Armor and Resistance
page: armor/(900 + armor) and resistance/(500 + resistance) of hull damage, resistance/(900 + resistance) of shield
damage) and the hit chance (30% at equal accuracy and evasion) are the game's and stay fixed. True damage is a
shooter's own stat, from two unique talents (0.5% each) and some items: that share of each hit ignores all reduction,
so a target takes damage x t + damage x (1 - t) x (1 - its total damage reduction) (the game's FAQ works it with t = 1%);
it hits the best-armored tanks hardest. Ours is research.json's `real damage %` (Deepened Wound, Dec 10: 0.5%; none in
the reports so far, which keep the research of their day). The opponents' is fitted (`true_theirs`) and stands in for
theirs in the planner's fights and the toughness, not our research's. From Dec 5 to 10 every ship had 1% (a misreading
of the FAQ's example); our hits' share of it was making up for something else: taken out, the loss on the 8 reports went
from 10.53 to 12.07 (6 of 8 results still right; their true damage fitted 1.23%). Refitted on 9 (Dec 10, with
llicariusil and the stand-in hulls): k_ours 1.42, k_theirs 1.80, their true damage 0.67%, loss 11.37, 7 of 9 results
right (GT9904 of Nov 28 and Kisl still the other way). On 10 (Dec 10, with Finan): k_ours 1.45, k_theirs 1.94, their
true damage 0.04%, loss 14.36, 7 of 10 right: Finan stays a model victory (159 s; real: defeat at 150 s, 62%). Both
sparring fights of Dec 10 came in below the model (our damage 16% and 19% under it, the most of the 10; against Finan
mostly the Argo in Main: model 5.7M, real 3.6M), and Finan's replay turns at 10% less of our fire, so no one fire
factor fits it with the others.
Fitted until Dec 4 without true damage, armor went to 3,995 and resistance to 173, at their bounds, and the planner took
armor for worthless; with 1% for every ship, the game's values fit the 8 reports better than that (loss 10.52 against
11.39; 10.48 since Dec 5, with every opponent legendary named), and armor left free landed on 919. out/replays.md puts each report next to its replay. calibrate's opponent models (predict)
don't have true damage yet. The row split of incoming fire is
not fitted: it is settings.json `enemy.row_share`, the admiral screens' "Formation Attack to Enemies" (the attacker's
formation decides it: 71/15/11/3 for most admirals, others in archive/All_Admirals_stats.txt, e.g. Ann 64/24/10/2).
Fitted (Dec 2) it went to 4% for the rear row, below every admiral's, and the planner then saw no worth in defence on
rear ships. Since Dec 11 each opponent fleet's own admiral splits its fire (duel.admirals_of, in the replays and the
planner alike): the sparring screens don't name it, but its formation shows it. data/formations.json holds every
admiral's formation (slots per row, the class each slot recommends) and split; a fleet's admiral is the one whose
formation has room for its rows (Sophia Ednak alone has no rear row, Sho Wu alone 4 front, 1 main and 3 rear, Ann
alone 2 front), then with the fewest of its ships off a recommended class (the game takes any ship in any slot; only a
slot's perk needs its class), each of a player's fleets with another admiral. Admirals that fit equally share their
splits (Jane, Ivan Krupski and Jonathan Power are all 3/2/3: 71/15/11/3, 71/15/10/4, 70/13/15/2). A fleet the result
screen lists in part keeps `row_share`; Zephy Serra, Serena and Ragna have no formation screen yet. Their skills stay
ours of the same fleet number (their levels don't show). On the 12 reports no fleet came out Sho Wu (4/1/3: only
CharlieBrown's Fleet 1, Oct 31, no loadout), Kalak or Ann: DKING's were Mary, Morpheus, Sophia and two of
Elena/Jane/Krupski/Jonathan Power. The replays' loss went from 20.29 to 19.98 (Kisl 2.63 to 2.30); refitted on 12 reports
(Dec 11 00:59): k_ours 1.445, k_theirs 1.938, loss 19.93, 9 of 12 results right.

The battle screen (the fight's replay, before "Skip Battle") shows the opponent's admirals as portraits along the top,
and import-fight reads them into the report's `opponent_admirals` (left to right; tools/sig.swift takes each face at
12 x 12 pixels, from the frame where it's brightest, as the portraits fade in). data/portraits.json holds the faces
known, from the enemy bar only: there the same admiral differs by at most 8 (mean RGB difference) across fights and
two admirals by at least 18, a face within 13 is that admiral's; our own bar's frames are another colour. A face not
known goes into data/portraits.json under an id (P1, P2, ...) with no name, onto icon_sheets/new_admirals_<report>.png,
and into the report as "?P1"; once its "admiral" is filled in there, the reports' "?P1" reads as that name. The
portraits are not in the report's fleet order (DKING's Morpheus, third on the bar, led its Fleet 4; the formations
place him), so duel.admirals_of seats them: each fleet one of the portraits, one fleet each, by the formations as
above; a fleet listed in part, or a portrait whose formation isn't known, takes any seat with `row_share`'s split.
Read on Dec 11 from the four reports that have the screen: DKING Mary, Elena, Ivan Krupski (Fleet 3), Morpheus,
Sophia Ednak; Finan, Backstabber and llicariusil Philip Kindred, Mary, Morpheus, Jane and Sergeyev. None had Sho Wu,
and every split stayed 71/15/11/3 but Krupski's (71/15/10/4): the replays' loss moved by 0.007. A replay opened
from the event's report list ("Enemy ×5", "1x Speed" or "3x Speed", no "Skip Battle") shows the same bar; a
dead fleet's portrait leaves it and the rest move left, so only the frames with the count at its highest are read.
The event's view of an opponent names each fleet's admiral in its fleet dropdown (BudvaD31, Dec 12: Fleet 1 Ivan,
2 Mary, 3 Morpheus, 4 Philip, 5 Sophia), as duel.admirals_of had seated them. Two fights against one player in one
capture are imported one at a time, by their frames (`import-fight photos/<capture>/{0001..0518}.png`); the second
gets its own name (2026-12-12_BudvaD31-defence, `"we_attacked": false`, a copy of the loadout). A fight runs until one side is gone (900 s at the latest): the game has no 4-minute limit (momoyu, Dec 2,
lasted 318 s; GuardianSix, Nov 28, ended at 240 s because our last ship fell then); since Dec 13 nothing is measured
against 240 s (a win against the length of its own fight now, above).

How close it gets (Nov 29, the four Nov 28 reports): before fitting, Fleet 1's damage within 2-14% of the report in
every fight, but the fights run to the 4-minute cap; fitted (in-sample; with every ship's real stars and the
System Detail's rules, loss 3.33) all four results are right (KOCMOHAXT a win at 202 s for 228 s), Fleet 1's damage
within 1-18%, the other fleets' within 1-70%, and our Fleets 4-5 fall up to 64 s too early: their fire doesn't spread over our fleets as evenly as the model has it, or the game's
rounds waste much of a strong fleet's fire on ships already dying. Fitted on three and predicting the fourth (the
start from k 1.3/1.5 only): three results right, Fleet 1 within
8-28%, and the fitted values move a lot from fit to fit (hit chance 0.24-0.41, armor constant 600-1,300): four fights
don't pin eight unknowns. The random pick of target fleets alone moves Fleet 1's damage by 2-7% (one standard
deviation) between runs of the same fight, so even a perfect model can't match one fight to 1%. calibrate's opponent
models, for comparison, at each report's own fitted fire level: Fleet 1 within 10-35%, two of the four results wrong.
With `planner_opponent` "replays" (settings.json) they are what optimize, upgrades and the reports fight (see "The
fight" above); calibrate's opponent stays for `predict` and for `planner_opponent` "pool".

**fights/rounds/\*.txt**: a report's round log (the battle's round-by-round messages), named as the report: one line
per fleet hit in a round, `seconds clock us|them fleet damage absorbed`, as the game words it ("The Fleet 1 of GaMora
has received 142K damage (122K absorbed)": `4 09:33:57 us 1 142000 122000`; `them` for the opponent's fleets). Lines
starting with # are notes. calibrate compares each 30 s of it with the model (as shares of the fight, since the log
misses some hits) and, for the "fleets" model, when the opponent's weak fleets were last hit.

**readouts.json**: what the game showed on a ship's screen, with the `items`, `level`, `fleet` and `position` it was
read with (`fleet: null` for out of a fleet), the `date` it was read (`"2026-11-29"`), `enhancements` (only for a
readout taken before you switched one on the same day: the ones on then; otherwise the date and the enhancements'
`since` say it), and `shown` as the game writes it: `"DPS": "6.38k"`, `"HP": "379k"`, `"WR": "203/805/323"`. A readout
also has to keep what research, enhancements and admiral rows its screen had, or the next change makes it look wrong:
the first `check` after you add one (and apply-admirals, apply-computers, dismantle and destroy before they change
anything) writes into it the enhancements on that day, its hull's research.json bonuses (`research`) and its fleet and
row bonus (`screen_bonus`) as data/ has them then, so add a readout before you change those. The readouts from before
Nov 29 have no date and keep none of that; research and enhancements have changed since, so `check` leaves them out
(`--undated` compares them with today's data anyway) and `fit-readouts` skips them: retake them, with the date.
`check` compares the model with each one and says how far off it is (`--all` lists the near ones too). `python nsa.py
fit-readouts --ship "Lam Lv30 #2"` sets that ship's `base` and hull resistance from its readout (without --ship it does
every dated readout). Do this for a new hull, a benched hull with no stats yet, or after a new enhancement. A new hull also needs its `leadership` (left `null`, the planner leaves the hull out),
`hull_lv1`, `enhancements`, `skills`, `flagship_skill` and, if it is in a Gaia sub-manual, its hull type in that
entry's `"ships"` in research.json.

## Check these first

- **Admiral skills** (admirals.json) are exact from the skill screens of Nov 7. Mary's Resistance: Dreadnought does
  nothing while Fleet 4 has no dreadnought.

- **Puck Lv35**: Efficient Firepower +80% is assumed from its reported DPS. Change `enhancements.attack`
  in ships.json if its Hulls entry says otherwise.
- **Byagoona**: its rare medium missile now has attack 1190 (its readout's 849 DPS; it had 1610).
- **Subweapon strikes** (Troy, Argo): fixed part plus the per-level part, without final damage. An early fit with ship
  factors put Argo's damage factor at about 0.66 and Troy's at 0.55 (the model rated both higher than the reports
  showed, by much less than it underrated Troy before, 4.0); ship factors are off now (`use_ship_factors` false), and
  more fight reports will settle it.
- **Fleet 3 readouts**: all of them match row levels 7 for Front and Main; admirals.json has 8. Right if you levelled
  those rows after the readouts.
- **Copied hulls**: Gloon Lv30, Demeter Lv30, Lam Lv1 and Vida Lv1 (bench), and Caelum Lv30, Vida Lv30 #2, Tigris
  Lv30 and Ophion Lv43 (fleets) have the hull values and base of the hull of the same type: a dated readout of each
  and fit-readouts give them their own.
- **Lura**: HP 122k against 125k shown. The gap is what a +2.4% HP Gaia sub-manual would give (as Tigris, Hunter,
  Athena and Crescent have): if Lura is in one, add it to that entry's `"ships"` in research.json.
- **Kaunuzoth and Koliada**: DPS 1–2% off because their rare beams are estimates.
- **Undead Zeus**: its resistance needs x1.2695 instead of the rules' 1.26 (`adjust` in ships.json); cause unknown.
- **Sceptrum Lv31**: its hull resistance comes from its readout (about 97 at level 30); the Hulls tab's 98 fits
  Sceptrum Lv37 (its `hull_wr_shown`).

## Limits

- The opponent is a model fitted to the reports in data/fights (15 from Nov 12-28 2026). Ship stats are close; fight
  outcomes are rough: out/predictions.md keeps the score of how well it predicts fights it hasn't seen. Trust big
  differences, not 0.1% ones, and add reports as they come: each one sharpens the fit.
- The "pool" opponent is one pool of strength whose fire drops smoothly as it wears down; in the game its weak fleets
  fall in the first minute and the rest of the fight is against its strong one. The "fleets" model has that, but its
  split between its fleets is fitted (or given as `strength` in opponent_detail), not known per opponent.
- The fitted split by row is one average over your opponents. Why the game's fire leans on the main row more than the
  formation screens say isn't known; an opponent that really does (Ann 24%, Kalak 21%) can be added as a scenario.
- The per-ship factors from `calibrate` (off now: `"use_ship_factors": false`) move with the ship. With them on, a plan
  that moves a ship with a big factor to another fleet counts on that factor holding there; check such moves with
  `"use_ship_factors": false` before you trust them.
- Skills that the table can't express are approximations: Strategic Maneuver's evasion assumes a comprehensive rating of
  about 1,000; Interference Overdrive's evasion is fixed at Troy's level 36; Missile Sanction adds to missile damage on
  hull while the target's shield holds.
- Admirals stay with their fleets.
