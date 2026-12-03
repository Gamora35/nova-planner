# Skills in the model

Every skill the replays and the planner use, and how they apply it. Generated 2026-12-02 from ships.json, admirals.json, research.json and effects.json. Values are the enhanced ones where an enabled "Enhance ... skill" entry on that copy changes them.

## General rules

- A ship's skill buffs only itself unless the skill names a target (its fleet, or a class in it).
- Skills are passives for the whole fight: a buff for other ships stays on after the giver dies.
- Class and ship counts ("exactly 3 destroyers", "9 ships", "has a cruiser") are the fleet at the start. Only "while" conditions are re-checked during the fight: a standing shield, the first 12 s.
- A flagship skill works only while its ship sits in the Flagship slot.
- The same skill from two copies of one hull (two Argos, two Lams) counts once, the better copy's value. The same skill from two different hulls stacks (Hunter's and Mechanical's Forced Invasion).
- Bonuses of one kind add up (attack with attack, damage with damage, final damage with final damage); the kinds multiply each other. Damage reductions multiply: (1 - r1) x (1 - r2).
- Opponents: their ships use the skills of ships.json's copy of the same hull, enhanced as their stars say. A hull you don't own has no skills in the replays. Their admirals aren't on the screens, so our admiral of the same fleet number stands in.

## Open points

The user, Dec 2: not reviewed one by one; assume the skills work as listed (class counts at the start, buffs outlasting their ship).

1. **Inpesca, Parallel Gunforce** (damage +22% with 2+ cruisers): its note, from you on Nov 2, says "while at least 2 cruisers are left in the fight". Under the new rule the count is the fleet at the start. Which is it?
2. **Pacificator, Battleship Consolidation** (final damage +30% with 3+ battleships): my note says "with 3+ battleships alive". Now counted at the start.
3. **Demeter, Safety Sanctuary**: applied while Demeter's own shield holds.
4. **Leshy, Synced Volley**: the enhanced value (6.82% of attack per second; unenhanced 90% every 24 s = 3.75%) was never checked on the enhancement page.
5. **Dogoda and Vida, Advanced Ship Hull**: enhanced to -38% from the ship screen; the enhancement page said -30%.
6. **Opponent hulls with no skills in the replays** (no copy in ships.json): Ares, Honor, Krang, Max, Spectral Aether.
7. **Opponents' admirals**: ours of the same fleet number stand in (Jane for their Fleet 1, and so on), with our levels.
8. **Not modelled**: FTL on Shadow Nox's Pivot Forcefield (no effect in a fight). Pacificator's Reflective Armor is modelled since Dec 3.

## Ship skills

### Agony Hecate (BB)
Yours: Agony Hecate (Fleet 2 Main 2). Also on opponents.

- **Skill: Energy Amplification**: laser damage +50%. Applies to itself.
- **Skill: Self-adaptive Shield**: shield damage taken -75%; hull damage taken -20%. Applies to itself.
- **Skill: Weakness Assault**: damage to ships without a shield +40%. Applies to itself.
- **Flagship skill: Advanced Defense**: shield damage taken -12%. Applies to every ship in its fleet; only while it is the flagship.

### Antu'valu (BB)
Yours: Antu'valu (Fleet 4 Front 4). Also on opponents.

- **Skill: Advanced Ship Hull**: hull damage taken -30%. Applies to itself. _Note: HP damage taken -30% in combat_
- **Skill: Hardened Bullet**: missile shield penetration +35%. Applies to itself. _Note: shield penetration +35% for this ship's missile weapons in combat (counted as +35 points on the gun's own)_
- **Skill: Huge Firepower**: large damage +67%. Applies to itself. _Note: this ship's L-sized weapons +67% damage in combat_
- **Flagship skill: Gunforce Dominance**: large damage +12%. Applies to every ship in its fleet; only while it is the flagship. _Note: L-sized weapons in the fleet +12% damage, only as flagship_

### Apollo-Indus (DD)
Yours: Apollo-Indus (Fleet 3 Main 3). Also on opponents.

- **Skill: Damage Link**: damage +30%. Applies to itself; the fleet starts with at least 2 DDs (deaths don't change it).
- **Skill: Enhanced Firepower**: damage +120%. Applies to itself.
- **Flagship skill: Group Ambush**: accuracy +400. Applies to every ship in its fleet; only while it is the flagship.
- **Skill: Specialized Defense**: off: its enhancement isn't switched on. _Note: unlocked by its enhancement_

### Argo (DD)
Yours: Argo Lv80 #1 (Fleet 1 Rear 3), Argo Lv80 #2 (Fleet 1 Main 2). Also on opponents.

- **Skill: Chips (level 5)**: damage +25%; damage taken -20%. Applies to itself. _Note: chips level 5_
- **Skill: Gritted Control**: damage to enemy FFs +62%; damage to enemy DDs +62%; damage to enemy CLs +62%. Applies to itself.
- **Skill: Laser Subcannon** [Argo Lv80 #1]: laser subweapon strike of 28,000 fixed damage (never misses); ... plus 2,090 per ship level; ... after every 28 laser attacks. Applies to itself. _Note: guaranteed subweapon strike of 28,000 + 2,090 per ship level laser damage after every 28 laser attacks of the ship (all laser slots counted together); damage bonuses count, attack bonuses not_
- **Skill: Laser Subcannon** [Argo Lv80 #2]: laser subweapon strike of 28,000 fixed damage (never misses); ... plus 2,090 per ship level; ... after every 13 laser attacks. Applies to itself. _Note: guaranteed subweapon strike of 28,000 + 2,090 per ship level laser damage after every 28 laser attacks of the ship (all laser slots counted together); damage bonuses count, attack bonuses not_
- **Skill: Neutron Ray**: laser armor penetration +30%; laser resistance penetration +30%. Applies to itself. _Note: enhanced_
- **Flagship skill: Improved Structure**: armor +8%. Applies to every ship in its fleet; only while it is the flagship.

### Athena (CL)
Yours: Athena (Fleet 4 Rear 2). Also on opponents.

- **Skill: Armor Render**: kinetic armor penetration +25%. Applies to itself.
- **Skill: Enhanced Firepower**: damage +50%. Applies to itself.
- **Skill: Guidance System**: accuracy +1,400. Applies to itself.
- **Flagship skill: Cruiser Dissection**: damage to enemy CLs +8%. Applies to every ship in its fleet; only while it is the flagship.

### Byagoona (FF)
Yours: Byagoona (spare). Also on opponents.

- **Skill: Advanced Ship Hull**: hull damage taken -19%. Applies to itself. _Note: you, Nov 2_
- **Skill: Guidance System**: accuracy +800. Applies to itself. _Note: you, Nov 2_
- **Flagship skill: Force Deflection**: damage taken -3.5%. Applies to every ship in its fleet; only while it is the flagship.

### Caelum (DD)
Yours: Caelum Lv45 (Fleet 3 Main 2), Caelum Lv30 (Fleet 4 Flagship). Also on opponents.

- **Skill: Calculated Interception**: evasion +1,900. Applies to itself.
- **Skill: Enhanced Firepower**: damage +55%. Applies to itself.
- **Flagship skill: Kinetic Supercharge**: kinetic damage +8%. Applies to every ship in its fleet; only while it is the flagship.

### Chthonians (DD)
Yours: Chthonians (Fleet 5 Main 1).

- **Skill: Calculated Interception**: evasion +840. Applies to itself.
- **Skill: Enhanced Firepower**: damage +40%. Applies to itself.
- **Flagship skill: Energy Counteraction**: laser damage +6%. Applies to every ship in its fleet; only while it is the flagship.

### Crescent (BB)
Yours: Crescent (Fleet 1 Front 1). Also on opponents.

- **Skill: Enhanced Firepower**: damage +50%. Applies to itself.
- **Skill: Strategic Maneuver**: evasion +604. Applies to itself. _Note: 500 + 9 per 10 Comprehensive Rating: +104 at level 40 (you, Nov 2); grows with the rating_
- **Skill: Tangible Layer**: armor +48%. Applies to itself.
- **Flagship skill: Improved Structure**: armor +8%. Applies to every ship in its fleet; only while it is the flagship.

### Ctoggha (FF)
Yours: Ctoggha (spare). Also on opponents.

- **Skill: Enhanced Firepower**: damage +40%. Applies to itself.
- **Flagship skill: Kinetic Supercharge**: kinetic damage +6%. Applies to every ship in its fleet; only while it is the flagship.

### Demeter (FF)
Yours: Demeter Lv65 (Fleet 2 Rear 2), Demeter Lv30 (spare). Also on opponents.

- **Skill: Enhanced Firepower** [Demeter Lv65]: damage +55%. Applies to itself.
- **Skill: Enhanced Firepower** [Demeter Lv30]: damage +25%. Applies to itself.
- **Skill: Safety Sanctuary** [Demeter Lv65]: damage +59%. Applies to itself; while the receiving ship's shield holds (re-checked). _Note: (enhanced): while its shield holds_
- **Skill: Safety Sanctuary** [Demeter Lv30]: damage +26%. Applies to itself; while the receiving ship's shield holds (re-checked). _Note: (enhanced): while its shield holds_
- **Flagship skill: Rallied Firepower**: damage +4%. Applies to every ship in its fleet; only while it is the flagship.

### Desolate Nesoi (FF)
Yours: Desolate Nesoi (Fleet 2 Rear 1). Also on opponents.

- **Skill: Agile Maneuver**: damage taken from enemy CLs -35%; damage taken from enemy BBs -35%. Applies to itself.
- **Skill: Enhanced Firepower**: damage +40%. Applies to itself.
- **Skill: Weakness Assault**: damage to ships without a shield +40%. Applies to itself.
- **Flagship skill: Gunforce Dominance**: medium damage +12%. Applies to every ship in its fleet; only while it is the flagship. _Note: medium weapons_

### Dogoda (DD)
Yours: Dogoda Lv33 (Fleet 5 Rear 1), Dogoda Lv32 (spare). Also on opponents.

- **Skill: Advanced Ship Hull**: hull damage taken -38%. Applies to itself. _Note: HP damage taken -19% in combat_
- **Skill: Guidance System**: accuracy +800. Applies to itself.
- **Flagship skill: Frigate Dissection**: damage to enemy FFs +6%. Applies to every ship in its fleet; only while it is the flagship.

### Dygra (BB)
Yours: Dygra (Fleet 4 Main 2). Also on opponents.

- **Skill: Advanced Ship Hull**: hull damage taken -38%. Applies to itself.
- **Skill: Guidance System**: accuracy +800. Applies to itself.
- **Flagship skill: Improved Structure**: armor +4%. Applies to every ship in its fleet; only while it is the flagship.

### Dzta'madr (CL)
Yours: Dzta'madr (Fleet 1 Front 3). Also on opponents.

- **Skill: Directed Attack**: damage to enemy CLs +15%; damage to enemy BBs +15%. Applies to every ship in its fleet.
- **Skill: Protection Force**: damage taken -50%. Applies to every ship in its fleet; the first 12 s of the fight (re-checked). _Note: the fleet takes 50% less damage for the first 12 s of a fight; also the own part below_
- **Skill: Protection Force, own part**: the ship does not fire. Applies to itself; the first 12 s of the fight (re-checked). _Note: Dzta'madr can't attack meanwhile_
- **Skill: System Coordination**: armor +10%. Applies to itself; the fleet starts with at least 3 CLs (deaths don't change it). _Note: also the fleet part below_
- **Skill: System Coordination, fleet part**: hull damage taken -8%. Applies to the fleet's CLs; the fleet starts with at least 3 CLs (deaths don't change it).
- **Flagship skill: Group Ambush**: accuracy +450. Applies to every ship in its fleet; only while it is the flagship.

### Gloon (CL)
Yours: Gloon Lv44 (Fleet 4 Front 3), Gloon Lv30 (spare). Also on opponents.

- **Skill: Advanced Ship Hull** [Gloon Lv44]: hull damage taken -40%. Applies to itself.
- **Skill: Advanced Ship Hull** [Gloon Lv30]: hull damage taken -20%. Applies to itself.
- **Skill: Combined Powder**: final damage +15%. Applies to itself + the fleet's FFs; the fleet starts with at least 2 FFs (deaths don't change it).
- **Flagship skill: Directed Attack**: damage to enemy DDs +6%; damage to enemy CLs +6%. Applies to every ship in its fleet; only while it is the flagship.

### Hunter (BB)
Yours: Hunter (Fleet 1 Front 2). Also on opponents.

- **Skill: Calculated Interception**: evasion +900. Applies to itself.
- **Skill: Forced Invasion**: final damage +28%. Applies to the fleet's DDs.
- **Skill: Tangible Layer**: armor +46%. Applies to itself.
- **Flagship skill: Cruiser Dissection**: damage to enemy CLs +8%. Applies to every ship in its fleet; only while it is the flagship.

### Inpesca (DD)
Yours: Inpesca (spare). Also on opponents.

- **Skill: Advanced Ship Hull**: hull damage taken -40%. Applies to itself. _Note: you, Nov 2_
- **Skill: Parallel Gunforce**: damage +22%. Applies to itself; the fleet starts with at least 2 CLs (deaths don't change it). _Note: while at least 2 cruisers are left in the fight (you, Nov 2)_

### Kaunuzoth (DN)
Yours: Kaunuzoth (spare). Also on opponents.

- **Skill: Calculated Interception**: evasion +840. Applies to itself.
- **Skill: Enhanced Firepower**: damage +20%. Applies to itself.
- **Flagship skill: Group Ambush**: accuracy +350. Applies to every ship in its fleet; only while it is the flagship.

### Koliada (DD)
Yours: Koliada (Fleet 5 Front 2). Also on opponents.

- **Skill: Advanced Ship Hull**: hull damage taken -40%. Applies to itself.
- **Skill: Fortified Shield**: damage taken -20%. Applies to itself; the fleet starts with exactly 3 DDs (deaths don't change it). _Note: exactly 3 destroyers_
- **Flagship skill: Destroyer Dissection**: damage to enemy DDs +6%. Applies to every ship in its fleet; only while it is the flagship.

### Kthaw'keth (CL)
Yours: Kthaw'keth Lv70 (Fleet 1 Rear 1), Kthaw'keth Lv30 (Fleet 3 Main 1). Also on opponents.

- **Skill: Entirety Shield**: damage taken from enemy CLs -12%; damage taken from enemy BBs -12%; damage taken from enemy DNs -12%. Applies to the fleet's DDs.
- **Skill: Tripled Firepower**: final damage +34%. Applies to the fleet's DDs; the fleet starts with exactly 3 DDs (deaths don't change it). _Note: (enhanced): exactly 3 destroyers_
- **Flagship skill: Cruiser Dissection**: damage to enemy CLs +6%. Applies to every ship in its fleet; only while it is the flagship.

### Lam (BB)
Yours: Lam Lv30 #2 (Fleet 4 Rear 1), Lam Lv30 #1 (Fleet 5 Main 3), Lam Lv1 (spare). Also on opponents.

- **Skill: Calculated Interception**: evasion +840. Applies to itself.
- **Skill: Enhanced Firepower** [Lam Lv30 #2, Lam Lv30 #1]: damage +50%. Applies to itself.
- **Skill: Enhanced Firepower** [Lam Lv1]: damage +20%. Applies to itself.
- **Flagship skill: Destroyer Dissection**: damage to enemy DDs +5%. Applies to every ship in its fleet; only while it is the flagship.

### Leshy (FF)
Yours: Leshy (spare). Also on opponents.

- **Skill: Synced Volley**: an extra strike with all weapons worth 6.8% of their attack per second. Applies to itself. _Note: extra strike with every gun every 24 s at 90%_
- **Flagship skill: Armed Nucleus**: damage +3.5%. Applies to every ship in its fleet; only while it is the flagship.

### Lura (DN)
Yours: Lura (Fleet 3 Flagship). Also on opponents.

- **Skill: Enhanced Firepower**: damage +25%. Applies to itself.
- **Skill: Tangible Layer**: armor +28%. Applies to itself.
- **Flagship skill: Group Barrier**: damage to shields +16%. Applies to every ship in its fleet; only while it is the flagship.

### Mechanical (CL)
Yours: Mechanical (Fleet 1 Rear 2). Also on opponents.

- **Skill: Calculated Interception**: evasion +845. Applies to itself.
- **Skill: Forced Invasion**: final damage +27%. Applies to the fleet's DDs.
- **Skill: Solidified Shield**: shield +40%. Applies to itself.
- **Flagship skill: Destroyer Dissection**: damage to enemy DDs +8%. Applies to every ship in its fleet; only while it is the flagship.

### Musca Borealis (CL)
Yours: Musca Borealis (Fleet 2 Front 3). Also on opponents.

- **Skill: Advanced Ship Hull**: hull damage taken -42%. Applies to itself.
- **Skill: Guidance System**: accuracy +1,600. Applies to itself.
- **Flagship skill: Engine Preload**: not in the model. _Note: fleet FTL +12%: travel speed, no effect in a fight_

### Mycenae (BB)
Yours: Mycenae (Fleet 2 Main 1). Also on opponents.

- **Skill: Kinetic Entanglement**: kinetic damage +60%. Applies to itself.
- **Skill: Mega Cannon**: mega cannon: 2.889 damage per second per point of the target's kinetic resistance. Applies to itself. _Note: every 9 s 260 damage per 10 kinetic resistance_
- **Skill: Ultra-defense Protocol**: resistance +36%. Applies to itself.
- **Flagship skill: Force Deflection**: damage taken -4%. Applies to every ship in its fleet; only while it is the flagship.

### Nebula (CL)
Yours: Nebula Lv75 (Fleet 2 Front 1), Nebula Lv31 (Fleet 4 Front 1), Nebula Lv30 (Fleet 5 Main 2). Also on opponents.

- **Skill: Enhanced Firepower** [Nebula Lv75, Nebula Lv31]: damage +55%. Applies to itself.
- **Skill: Enhanced Firepower** [Nebula Lv30]: damage +25%. Applies to itself.
- **Skill: Tangible Layer** [Nebula Lv75, Nebula Lv31]: armor +65%. Applies to itself.
- **Skill: Tangible Layer** [Nebula Lv30]: armor +28%. Applies to itself.
- **Flagship skill: Photon Guidance**: laser damage +8%. Applies to every ship in its fleet; only while it is the flagship.

### Ophion (DD)
Yours: Ophion Lv43 (Fleet 3 Main 4), Ophion Lv42 (Fleet 4 Main 1). Also on opponents.

- **Skill: Advanced Ship Hull**: hull damage taken -40%. Applies to itself.
- **Skill: Guidance System**: accuracy +1,600. Applies to itself.
- **Flagship skill: Interconnected Matrix**: missile damage +8%. Applies to every ship in its fleet; only while it is the flagship.

### Pacificator (BB)
Yours: Pacificator (Fleet 2 Flagship). Also on opponents.

- **Skill: Battleship Consolidation**: final damage +30%. Applies to itself + the fleet's BBs; the fleet starts with at least 3 BBs (deaths don't change it). _Note: with 3+ battleships alive, the fleet's battleships +30% final damage_
- **Skill: Energy Amplification**: laser damage +50%. Applies to itself. _Note: this ship's laser damage +50% in combat_
- **Flagship skill: Collaborative Defense**: resistance +8%. Applies to every ship in its fleet; only while it is the flagship. _Note: fleet resistance +8%, only as flagship_
- **Skill: Reflective Armor**: armor in combat +0.2 per point of its laser resistance in combat (2 per 10; 5 per 10 with its enhancement, off on yours). Applies to itself. _Note: every 10 laser resistance of this ship gives 2 armor in combat_

### Posvist (CL)
Yours: Posvist (spare). Also on opponents.

- **Skill: Calculated Interception**: evasion +840. Applies to itself.
- **Skill: Enhanced Firepower**: damage +50%. Applies to itself.
- **Flagship skill: Visualized Trajectory**: missile damage +6%. Applies to every ship in its fleet; only while it is the flagship.

### Puck (FF)
Yours: Puck Lv60 (Fleet 4 Front 2), Puck Lv35 (Fleet 5 Flagship). Also on opponents.

- **Skill: Advanced Ship Hull** [Puck Lv60]: hull damage taken -42%. Applies to itself.
- **Skill: Advanced Ship Hull** [Puck Lv35]: hull damage taken -23%. Applies to itself.
- **Skill: Guidance System** [Puck Lv60]: accuracy +1,600. Applies to itself.
- **Skill: Guidance System** [Puck Lv35]: accuracy +800. Applies to itself.
- **Flagship skill: Group Ambush**: accuracy +400. Applies to every ship in its fleet; only while it is the flagship.

### Pyxis (DD)
Yours: Pyxis (Fleet 1 Main 1). Also on opponents.

- **Skill: Advanced Ship Hull**: hull damage taken -28%. Applies to itself.
- **Skill: Quantum Fire Control**: damage +110%. Applies to itself.
- **Skill: Solidified Shield**: shield +60%. Applies to itself.
- **Flagship skill: Directed Attack**: damage to enemy CLs +8%; damage to enemy BBs +8%. Applies to every ship in its fleet; only while it is the flagship.

### Sceptrum (BB)
Yours: Sceptrum Lv37 (Fleet 2 Front 2), Sceptrum Lv31 (Fleet 3 Front 2). Also on opponents.

- **Skill: Advanced Ship Hull** [Sceptrum Lv37]: hull damage taken -42%. Applies to itself.
- **Skill: Advanced Ship Hull** [Sceptrum Lv31]: hull damage taken -23%. Applies to itself.
- **Skill: Guidance System** [Sceptrum Lv37]: accuracy +1,600. Applies to itself.
- **Skill: Guidance System** [Sceptrum Lv31]: accuracy +800. Applies to itself.
- **Flagship skill: Improved Structure**: armor +8%. Applies to every ship in its fleet; only while it is the flagship.

### Shadow Nox (CL)
Yours: Shadow Nox (Fleet 3 Rear 1). Also on opponents.

- **Skill: Bidirection Restraint**: damage to enemy CLs +73%; damage to enemy BBs +73%. Applies to itself.
- **Skill: Moderate Firepower**: medium damage +80%. Applies to itself. _Note: this ship's M-sized weapons +80% damage in combat_
- **Skill: Targeted Impulse**: missile accuracy +1,350. Applies to itself. _Note: accuracy +1,350 for this ship's missile weapons in combat_
- **Flagship skill: Pivot Forcefield**: missile damage +9%; damage taken -6%. Applies to every ship in its fleet; only while it is the flagship. _Note: fleet missile damage +9%, FTL +10%, damage taken -6% while flagship_

### Tigris (BB)
Yours: Tigris Lv44 (Fleet 3 Front 1), Tigris Lv30 (Fleet 5 Front 3). Also on opponents.

- **Skill: Precise Protection** [Tigris Lv44]: armor +65%. Applies to itself.
- **Skill: Precise Protection** [Tigris Lv30]: armor +28%. Applies to itself.
- **Skill: Quantum Fire Control** [Tigris Lv44]: damage +55%. Applies to itself.
- **Skill: Quantum Fire Control** [Tigris Lv30]: damage +25%. Applies to itself.
- **Flagship skill: Interconnected Matrix**: missile damage +8%. Applies to every ship in its fleet; only while it is the flagship.

### Troy (DD)
Yours: Troy (Fleet 2 Rear 3). Also on opponents.

- **Skill: Interference Overdrive**: evasion % +3%; evasion % per ship level +0.14%. Applies to itself. _Note: evasion +3% + 0.14% per ship level in combat_
- **Skill: Missile Sanction**: missile hull damage to targets whose shield still holds +80%. Applies to itself. _Note: missile damage to HP +80% while the target's shield holds_
- **Skill: Missile Subcannon**: missile subweapon strike of 70,000 fixed damage (never misses); ... plus 5,090 per ship level; ... after every 20 missile attacks. Applies to itself. _Note: guaranteed subweapon strike of 70,000 + 5,090 per ship level missile damage after every 20 missile attacks of the ship (all missile slots counted together); damage bonuses count, attack bonuses not_
- **Flagship skill: Battleship Dissection**: damage to enemy BBs +8%. Applies to every ship in its fleet; only while it is the flagship.

### Undead Zeus (CL)
Yours: Undead Zeus (Fleet 1 Flagship). Also on opponents.

- **Skill: Bidirection Restraint**: damage to enemy CLs +51%; damage to enemy BBs +51%. Applies to itself.
- **Skill: Energy Track**: laser accuracy +1,900. Applies to itself. _Note: accuracy +1,900 for this ship's laser weapons (confirmed in the game, Nov 2; the Hulls tab spells it Enery Track)_
- **Skill: Synced Volley**: an extra strike with all weapons worth 34.4% of their attack per second. Applies to itself. _Note: extra strike with all weapons every 18 s at 310% of weapon damage_
- **Flagship skill: Speeding Strike**: laser damage +16%; damage +18%. Applies to every ship in its fleet; only while it is the flagship.

### Vida (CL)
Yours: Vida Lv30 #1 (Fleet 5 Rear 2), Vida Lv30 #2 (Fleet 5 Front 1), Vida Lv1 (spare). Also on opponents.

- **Skill: Advanced Ship Hull** [Vida Lv30 #1, Vida Lv30 #2]: hull damage taken -38%. Applies to itself. _Note: HP damage taken -19% in combat_
- **Skill: Advanced Ship Hull** [Vida Lv1]: hull damage taken -19%. Applies to itself. _Note: HP damage taken -19% in combat_
- **Skill: Guidance System**: accuracy +800. Applies to itself.
- **Flagship skill: Rapid Response**: evasion +350. Applies to every ship in its fleet; only while it is the flagship.

### Yz (CL)
Yours: Yz (Fleet 3 Front 3). Also on opponents.

- **Skill: Comprehensive Protection**: hull damage taken -40%; shield damage taken -55%. Applies to itself.
- **Skill: Energy Amplification**: laser damage +40%. Applies to itself.
- **Skill: Impaling Force**: armor penetration +28%. Applies to itself.
- **Flagship skill: Force Deflection**: damage taken -7%. Applies to every ship in its fleet; only while it is the flagship.
- **Skill: Impaling Force, fleet part**: off: its enhancement isn't switched on. _Note: with its enhancement_

## Admirals

### Fleet 1: Jane
- Row bonuses, to the ships in that row: Front (level 13): armor +26%, HP +18.2%; Main (level 14): laser attack +36.4%; Rear (level 13): laser attack +26%; Flagship (level 17): attack +68%.
- Jane fleet bonus: armor +14%, every ship in its fleet.
- Jane Steady Output lv 7: damage +7%, every ship in its fleet.
- Jane Safeguard: Cruiser lv 5: armor +7.5%, every ship in its fleet; the fleet starts with a CL.
- Jane Beam Volley lv 8: damage +4.8%, every ship in its fleet.
- Jane Beam Volley lv 8 (with ships>=9): damage +2.4%, every ship in its fleet; the fleet starts with at least 9 ships (deaths don't change it).
- Jane Beam Volley lv 8: laser attack +4.8%, every ship in its fleet.
- Jane Beam Volley lv 8 (with ships>=9): laser attack +2.4%, every ship in its fleet; the fleet starts with at least 9 ships (deaths don't change it).

### Fleet 2: Elena
- Row bonuses, to the ships in that row: Front (level 8): shield +28%, armor +12.8%; Main (level 9): HP +14.4%; Rear (level 8): accuracy +400, attack +17.6%; Flagship (level 11): attack +24.2%.
- Elena fleet bonus: shield +24%, every ship in its fleet.
- Elena Steady Output lv 6: damage +6%, every ship in its fleet.
- Elena Precision: Frigate lv 3: accuracy +120, every ship in its fleet; the fleet starts with a FF.
- Elena Power Augmentation lv 6: damage +3.6%, every ship in its fleet.
- Elena Power Augmentation lv 6 (with ships>=9): damage +1.8%, every ship in its fleet; the fleet starts with at least 9 ships (deaths don't change it).
- Elena Power Augmentation lv 6: damage taken -3.6%, every ship in its fleet.
- Elena Power Augmentation lv 6 (with ships>=9): damage taken -1.8%, every ship in its fleet; the fleet starts with at least 9 ships (deaths don't change it).

### Fleet 3: Morpheus
- Row bonuses, to the ships in that row: Front (level 11): shield +38.5%, evasion +385; Main (level 8): kinetic attack +24%, evasion +240; Rear (level 9): HP +18%; Flagship (level 11): accuracy +440.
- Morpheus fleet bonus: attack +8%, every ship in its fleet.
- Morpheus Steady Output lv 5: damage +5%, every ship in its fleet.
- Morpheus Repulse: Destroyer lv 5: evasion +200, every ship in its fleet; the fleet starts with a DD.
- Morpheus Kinetic Volley lv 5: damage +3%, every ship in its fleet.
- Morpheus Kinetic Volley lv 5 (with ships>=9): damage +1.5%, every ship in its fleet; the fleet starts with at least 9 ships (deaths don't change it).
- Morpheus Kinetic Volley lv 5: kinetic attack +3%, every ship in its fleet.
- Morpheus Kinetic Volley lv 5 (with ships>=9): kinetic attack +1.5%, every ship in its fleet; the fleet starts with at least 9 ships (deaths don't change it).

### Fleet 4: Mary
- Row bonuses, to the ships in that row: Front (level 6): resistance +12%, attack +9%; Main (level 5): evasion +250, HP +4%; Rear (level 5): attack +10%, accuracy +250; Flagship (level 5): attack +9%.
- Mary fleet bonus: evasion +500, every ship in its fleet.
- Mary Steady Output lv 4: damage +4%, every ship in its fleet.
- Mary Resistance: Dreadnought lv 4: resistance +6%, every ship in its fleet; the fleet starts with a DN.
- Mary Guerrilla Master lv 4: damage +2.8%, every ship in its fleet.
- Mary Guerrilla Master lv 4 (with ships>=9): damage +1.4%, every ship in its fleet; the fleet starts with at least 9 ships (deaths don't change it).
- Mary Guerrilla Master lv 4: damage taken -2.8%, every ship in its fleet.
- Mary Guerrilla Master lv 4 (with ships>=9): damage taken -1.4%, every ship in its fleet; the fleet starts with at least 9 ships (deaths don't change it).

### Fleet 5: Sergeyev
- Row bonuses, to the ships in that row: Front (level 5): resistance +8%, armor +5%; Main (level 5): attack +7.5%, resistance +7.5%; Rear (level 7): attack +19.6%, shield +14%; Flagship (level 7): attack +10.5%.
- Sergeyev fleet bonus: resistance +12%, every ship in its fleet.
- Sergeyev Steady Output lv 3: damage +3%, every ship in its fleet.
- Sergeyev Defense: Battleship lv 2: resistance +3.1%, every ship in its fleet; the fleet starts with a BB.
- Sergeyev Shield Destruction lv 4: shield damage taken -6%, every ship in its fleet.
- Sergeyev Shield Destruction lv 4: damage +3.2%, every ship in its fleet.
- Sergeyev Shield Destruction lv 4 (with ships>=9): damage +3.2%, every ship in its fleet; the fleet starts with at least 9 ships (deaths don't change it).

## Account-wide

- Beam Enhancement (talent): laser damage +10%, every ship in every fleet.
- Ultimate Warzone Ever - Victor (equipped) (title): damage taken -5%, every ship in every fleet.
