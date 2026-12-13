"""Fight reports with the opponent's loadout (data/fights/loadouts/) fought again ship against ship.

The opponent's ship screens show the bare ship: its hull at its level plus its items, without research, enhancements,
breakthrough or admiral (Nov 29: rebuilt from their items and levels, the 10 ships with every item named match HP,
shield, armor and DPS exactly). So each of its ships is rebuilt as the fight has it: the bare values times the game's
multipliers, as model.multipliers gives them for our ships: its hull's research (ours stands in for theirs), the
breakthrough of its level, its enhancements by its stars (a loadout without stars: all six from Lv70, else
`stars_low`), and the skills and flagship skill of ships.json's copy of that hull, enhanced as its stars say (a hull
ships.json lacks: stand_in(), from data/reference_ships.json). Their
fleets then are FleetSims like ours (fleet numbers 101-105), with our admirals of the same fleet number standing in for
theirs, so skills, conditions and timed skills work as in the planner.

The fight (Duel): every gun meets every ship it can hit, with its own accuracy against that ship's evasion and its
damage against that ship's armor, resistance and shield. A fleet's fire spreads evenly over the other side's living
fleets (the game picks a fleet at random each round; this is the expected value, mc=True picks one per round as the
game does), and within a fleet over its rows by `row_share`, shared by a row's living ships. Event to event: a shield
breaking, a ship dying, a timed skill ending. The rules the game mechanics tab gives (hit chance, armor and resistance)
have constants calibrate can't see in a report, and the opponent's research and admirals are its own: `fit` sets
those and each side's fire factor to the reports with a loadout (data/duel.json; calibrate writes calibration.json
anew each time, so they are kept apart). The row split is not fitted: settings.json enemy.row_share (rules_of), and
for an opponent fleet whose admiral its formation tells (admirals_of, data/formations.json) that admiral's split."""
import copy, itertools, math, os, random, re, statistics, time
from collections import Counter
from .data import Ship, skill_rows, parse_effects, read_json, DataError, fleet_first, fleet_weights, top_change, SHIFT_TOL, STAT_KEYS
from .model import Assembly, FleetSim, multipliers, reflective, row_fire, SUB_SP, TIME_EPS, LRU

TYPES = ('beam', 'kin', 'mis')
RI = {'kin': 0, 'beam': 1, 'mis': 2}
CLS = ('FF', 'DD', 'CL', 'BB', 'DN')
ROUND = 3.25                     # the round logs: a round every 3 or 4 s
WIN = 2.0                        # settings.json replay_win: a win as soon as the fight ends now counts this many losses (Planner.fight)
LIMIT = 900.0                    # a replay stops here at the latest: fights run on until a side is gone (momoyu, Dec 2:
                                 # 318 s; GuardianSix, Nov 28, ended at 240 s because our last ship fell then, not a limit)
# where fit starts: the game mechanics tab's rules, fire as the loadouts give it, the admiral screens' row split
RULES = {'k_ours': 1.0, 'k_theirs': 1.0, 'front': 0.71, 'main': 0.15, 'rear': 0.11, 'armor_k': 900.0,
         'res_hull_k': 500.0, 'res_shd_k': 900.0, 'hit_base': 0.30, 'hit_up': 10000.0, 'hit_low': 5000.0,
         'true_dmg': 0.0, 'true_theirs': 0.01}
# the game's own rules, never fitted: armor/(900 + armor) and resistance/(500 + resistance) of hull damage,
# resistance/(900 + resistance) of shield damage (the wiki's Armor and Resistance page), and the hit chance of the System
# Detail's Weapon Accuracy Formula. Fitted (Dec 2), armor went to 3,995 and resistance to 173, at their bounds: the fit
# used them to make up for something else, and the planner took armor for worthless. Held at the game's values the 8
# reports fit as well (Dec 4: loss 11.75 against 11.39). True damage (the game's FAQ, "True Damage mechanism", worked
# with a shooter's 1%: taken = damage x 1% + damage x 99% x (1 - total damage reduction)) is a shooter's own stat, from
# two unique talents (0.5% each) and some items, not a base every ship has: true_dmg, the base, is 0 (Dec 5-10 it was
# 1% for every ship, a misreading of that example). Ours is research.json's ("real damage %": Deepened Wound, Dec 10);
# the opponents' (true_theirs) is fitted, as their research is unknown.
GAME = {k: RULES[k] for k in ('armor_k', 'res_hull_k', 'res_shd_k', 'hit_base', 'hit_up', 'hit_low', 'true_dmg')}


def rules_path(data):
    return os.path.join(data.folder, 'duel.json')


def rules_of(data):
    """The fitted rules (data/duel.json), else RULES; the row split of incoming fire always from settings.json
    row_share: the admiral screens' "Formation Attack to Enemies", 71/15/11/3 for most admirals (the attacker's
    formation decides it; archive/All_Admirals_stats.txt lists them all). Fitted, it drifted to 4% for the rear row
    (Dec 2), below every admiral's, and the planner then saw no worth in defence on the rear ships."""
    p = rules_path(data)
    r = dict(RULES, **(read_json(p).get('rules') or {})) if os.path.exists(p) else dict(RULES)
    r.update(GAME)
    rs = (data.settings.get('enemy') or {}).get('row_share') or {}
    for k, row in (('front', 'Front'), ('main', 'Main'), ('rear', 'Rear')):
        if row in rs:
            r[k] = float(rs[row])
    return r


def row_split(r):
    fl = max(0.0, 1.0 - r['front'] - r['main'] - r['rear'])
    tot = r['front'] + r['main'] + r['rear'] + fl
    return {'Front': r['front'] / tot, 'Main': r['main'] / tot, 'Rear': r['rear'] / tot, 'Flagship': fl / tot}


def hit_chance(acc, evd, r):
    b = r['hit_base']
    if acc >= evd:                  # no cap: above 100% every attack hits and deals that much more (model.hit)
        return b + (acc - evd) / r['hit_up']
    gap = evd - acc
    return b - b * gap / (r['hit_low'] + gap)


# ------------------------------------------------------------------------------------------------ what they shoot
TYPE_I = {'kin': 0, 'beam': 1, 'mis': 2}


def threat_of(guns, reports):
    """What the opponents shoot, as toughness() takes it: {'guns': [(share of all fire, type index kin/beam/mis,
    accuracy, shield penetration)], 'mix': {type: share}, 'reports': n}. guns: (weight, type index, accuracy, shield
    penetration) of every gun, weighted as Planner.threat does; alike guns are merged, for speed."""
    groups = {}
    for w, ti, acu, sp in guns:
        k = (ti, round(acu / 25.0) * 25.0, round(sp, 2))
        groups[k] = groups.get(k, 0.0) + w
    n = sum(groups.values()) or 1.0
    out = [(w / n, ti, acu, sp) for (ti, acu, sp), w in sorted(groups.items()) if w > 0]
    return {'guns': out, 'mix': {t: sum(g[0] for g in out if g[1] == i) for t, i in TYPE_I.items()}, 'reports': reports}


def toughness(th, hp, shd, armor, res, evd, r, k_hull=1.0, k_shd=1.0):
    """The opponents' fire (th: threat_of, at its mix of types, accuracies and shield penetration) it takes, before
    any reduction, to destroy a ship: what the fight's rules (pair()) let through of it to the shield and the hull,
    its shield first. k_hull, k_shd: damage taken multipliers. th['true']: the shooters' own true damage share."""
    t = min(1.0, r.get('true_dmg', 0.0) + th.get('true', 0.0))
    shield = hull_up = hull_down = 0.0
    for w, ti, acu, sp in th['guns']:
        h = w * hit_chance(acu, evd, r)
        x = res[ti]
        lh = (t + (1 - t) * (1 - armor / (r['armor_k'] + armor)) * (1 - x / (r['res_hull_k'] + x))) * k_hull
        ls = (t + (1 - t) * (1 - x / (r['res_shd_k'] + x))) * k_shd
        shield += h * (1 - sp) * ls; hull_up += h * sp * lh; hull_down += h * lh
    if hull_down <= 0:
        return float('inf')
    t1 = shd / shield if shield > 0 else 0.0
    if hull_up * t1 >= hp:
        return hp / hull_up
    return t1 + (hp - hull_up * t1) / hull_down


def ship_toughness(sim, i, th, r):
    """toughness() of ship i of our compiled fleet sim, with its effects at the start of a fight (armor, resistance,
    evasion and damage taken from skills, wafers and the admiral), as the fight's _defence has them."""
    n = len(sim.names)
    t0, sim.t = sim.t, 0.0
    try:
        x = sim._sums(i, [True] * n, [True] * n, sim._counts([True] * n))
    finally:
        sim.t = t0
    a = sim.asm[i]
    rp = x.get('res_pct', 0.0)
    R = tuple(a.RES[j] + a.RESb[j] * rp for j in range(3))
    armor = a.Armor + a.ARb * x.get('armor_pct', 0.0) + reflective(x, R)
    evd = (a.EVD + x.get('evd', 0.0)) * (1 + x.get('evd_pct', 0.0) + x.get('evd_pct_per_level', 0.0) * a.level)
    k = 1 + x.get('dmg_taken', 0.0)
    return toughness(th, sim.hpmax[i], sim.shdmax[i], armor, R, evd, r, k * (1 + x.get('dmg_taken_hp', 0.0)),
                     k * (1 + x.get('dmg_taken_shd', 0.0)))


# ------------------------------------------------------------------------------------------------ the opponent rebuilt
def templates(data):
    """hull -> the ships.json row its ships are copied from (the one listing the most enhancements)."""
    out = {}
    for s in data.ships.values():
        k = (len([n for n in (s.raw.get('enhancements') or {}) if not n.startswith('_') and not n.endswith('fleet part')]),
             s.hull_lv1[0] > 0, bool(s.raw.get('skills')))
        if s.hull not in out or k > out[s.hull][0]:
            out[s.hull] = (k, s.raw)
    return {h: r for h, (_, r) in out.items()}


def enh_groups(raw):
    """Its enhancements in ships.json's order, one star each (a skill's fleet part goes with the skill)."""
    groups = []
    for n, v in (raw.get('enhancements') or {}).items():
        if n.startswith('_') or not isinstance(v, dict):
            continue
        if n.endswith('fleet part') and groups:
            groups[-1].append(n)
        else:
            groups.append([n])
    return groups


def _gun(data, name, kind, level):
    """(atk per s, atk, accuracy, shield penetration, type, size) of a loadout weapon: the catalog's item if named,
    else the average of the catalog's weapons of its size and type at its rarity."""
    size, typ = kind.split()
    t = data.catalog.get(name) if name else None
    if t and t.section == 'Weapons':
        v = t.stats(level)
        return [v['atk'] / v['cd'], v['atk'], v['acu'], v['sp'], t.gun, t.size]
    pool = [x for x in data.catalog.values() if x.section == 'Weapons' and x.gun == typ and x.size == size]
    pick = [x for x in pool if name and x.rarity == name.split()[0]] or pool
    if not pick:
        return None
    vals = [x.stats(min(level, x.max_level or level)) for x in pick]
    n = float(len(vals))
    return [sum(v['atk'] / v['cd'] for v in vals) / n, sum(v['atk'] for v in vals) / n, sum(v['acu'] for v in vals) / n,
            sum(v['sp'] for v in vals) / n, typ, size]


ENH_STATS = ('hp_pct', 'shd_pct', 'armor_pct', 'attack')     # the screen bonuses a stand-in's enhancements give
_REF = {}


def reference_ships(data):
    """data/reference_ships.json's ships by name ({} without the file), read once per data folder and change."""
    p = os.path.join(data.folder, 'reference_ships.json')
    if not os.path.exists(p):
        return {}
    k = (p, os.path.getmtime(p))
    if k not in _REF:
        _REF.clear()
        _REF[k] = {r['name']: r for r in read_json(p).get('ships', [])}
    return _REF[k]


def stand_in(data, hull, cls, tm):
    """A ships.json-like row for a hull no row of ships.json has (an opponent's ship): from its entry in
    data/reference_ships.json (Lv80, 6 stars, Lv20 items) its skills ("own" on itself, "fleet" on its fleet's ships of
    those classes, its subweapon "strike", its flagship skill) and six enhancements, one star each, that add up to its
    stand_in_enhancements (HP, shield, armor and attack bonuses estimated from the reference screen), else to the
    average of what ours of its class get from all six. None without a reference entry. Without it, Dec 10's Fury
    Zelos was rebuilt with research and level alone: 327k HP against the reference's 553k, and Max's fleet skill
    (its cruisers +32% final damage) left out."""
    r = reference_ships(data).get(hull)
    if not r or r.get('owned'):
        return None
    cls = r.get('class') or cls
    est = r.get('stand_in_enhancements')
    if not est:                                 # ours of that class, all six on
        same = [x for x in tm.values() if x.get('class') == cls]
        est = {k: sum(v.get(k, 0.0) for x in same for n, v in (x.get('enhancements') or {}).items()
                      if isinstance(v, dict) and 'skill' not in v and not n.startswith('_')) / max(1, len(same))
               for k in ENH_STATS}
    enh = {'Stand-in enhancement %d' % (i + 1): dict({k: est.get(k, 0.0) / 6.0 for k in ENH_STATS}, enabled=True)
           for i in range(6)}
    known = lambda k: k.split('.')[0] in STAT_KEYS
    skills = {}
    own = {k: v for k, v in (r.get('own') or {}).items() if known(k)}
    if own:
        skills['Reference skills'] = own
    for i, f in enumerate(r.get('fleet') or []):
        stat, v, classes, cond = (list(f) + [None, None])[:4]
        conds = []
        if stat == 'opening_shield':            # fleet damage taken -v for the first 12 s
            stat, v = 'dmg_taken', -float(v)
            conds.append('time<12')
        m = re.match(r'^(\d+)(FF|DD|CL|BB|DN)$', cond or '')
        if m:                                   # "2DN": the fleet starts with at least 2 dreadnoughts
            conds.append('count:%s>=%s' % (m.group(2), m.group(1)))
        elif cond:
            continue                            # a condition effects.json can't say: left out
        if known(stat):
            e = {'target': 'fleet:' + classes if classes and classes != 'all' else 'fleet', stat: v}
            if conds:
                e['condition'] = ','.join(conds)
            skills['Reference fleet skill %d' % (i + 1)] = e
    if r.get('strike'):
        t, dmg, every = r['strike'][:3]
        skills['Reference subweapon'] = {'strike.' + t: float(dmg), 'strike_every.' + t: float(every)}
    flag = {k: v for k, v in (r.get('flagship') or {}).items() if known(k)}
    return {'class': cls, 'rarity': 'legendary', 'slots': {}, 'enhancements': enh, 'skills': skills,
            'flagship_skill': {'Reference flagship skill': dict(flag, target='fleet')} if flag else {},
            '_stand_in': 'data/reference_ships.json'}


def rebuild(data, sh, name, tm, stars_low=3):
    """(Ship, Assembly, stars) of one loadout ship as the fight has it. A hull ships.json doesn't have: stand_in()."""
    raw = copy.deepcopy(tm.get(sh['hull']) or stand_in(data, sh['hull'], sh['class'], tm)
                        or {'class': sh['class'], 'rarity': 'legendary', 'slots': {}})
    raw.update(name=name, hull=sh['hull'], level=sh['level'], fleet=None)
    raw.pop('chips', None)                                # ours: its chips aren't on the screen
    raw['class'] = sh.get('class') or raw['class']
    stars = sh.get('stars')
    if stars is None:
        stars = 6 if sh['level'] >= 70 else stars_low
    on = {n for g in enh_groups(raw)[:stars] for n in g}
    for n, v in (raw.get('enhancements') or {}).items():
        if isinstance(v, dict):
            v['enabled'] = n in on
    ship = Ship(raw, data.stats)
    m, att, flat = multipliers(data, ship, sh['level'])
    hr = data.hull_research(ship)
    a = Assembly()
    a.m, a.att, a.flat, a.fx, a.level = m, att, flat, {}, sh['level']
    a.HPb, a.SHDb, a.ARb = float(sh['HP']), float(sh['SHD']), float(sh['Armor'])
    a.RESb = (float(sh['res_kin']), float(sh['res_beam']),
              float(sh['res_mis'] if sh.get('res_mis') is not None else sh['res_beam']))   # missile, where read; else as laser
    a.HP, a.SHD, a.Armor = a.HPb * m['hp'], a.SHDb * m['shd'], a.ARb * m['armor']
    a.RES = tuple(flat + x * (m['res'] + d) for x, d in zip(a.RESb, m['res_t']))
    # guns: each weapon's own fire and accuracy, scaled so they add up to the screen's DPS; the screen's accuracy is
    # the ship's own plus its guns' average
    kinds = list(sh.get('weapons') or [])
    kinds += kinds[-1:] * sh.get('hidden_weapons', 0)
    named = [(n, lv) for n, lv in zip(sh['items'].get('weapons') or [], sh['components'].get('weapons') or []) if n is not None]
    named += named[-1:] * (len(kinds) - len(named))
    guns = [g for g in (_gun(data, n, kd, lv or 20) for (n, lv), kd in zip(named, kinds)) if g]
    tot = sum(g[0] for g in guns)
    if tot > 0:
        for g in guns:
            g[0] *= sh['DPS'] / tot; g[1] *= sh['DPS'] / tot
    else:
        guns = []
    a.guns = [tuple(g) for g in guns]
    avg = sum(g[2] for g in guns) / len(guns) if guns else 0.0
    a.EVD = float(sh['EVD']) + hr.get('evd', 0.0) + ship.enh.get('evd', 0.0)
    a.ACU = float(sh['ACU']) - avg + hr.get('acu', 0.0) + ship.enh.get('acu', 0.0)
    a.dps = sum(g[0] * (1 + att[''] + att.get(g[4], 0.0)) for g in a.guns)
    return ship, a, stars


class View:
    """data as the opponent's FleetSims see it: its ships, skills and admirals in place of ours."""
    def __init__(self, base, ships, effects, admirals):
        self._b, self.ships, self.effects, self.admirals = base, ships, effects, admirals

    def __getattr__(self, k):
        return getattr(self._b, k)


def their_fleets(data, doc, tag, stars_low=3):
    """The opponent of a loadout: ({fleet + 100: FleetSim}, {ship name: its power}, [(name, hull, stars)])."""
    tm = templates(data)
    ships, rows, built, power, info = {}, [], [], {}, []
    for f, lst in sorted(doc['fleets'].items(), key=lambda x: int(x[0])):
        seen, line = {}, []
        for k, sh in enumerate(lst):
            name = '%s F%s %d %s' % (tag, f, k + 1, sh['hull'])
            ship, a, st = rebuild(data, sh, name, tm, stars_low)
            ships[name] = ship
            rows += skill_rows(ship)
            row = 'Flagship' if sh['row'].lower().startswith('flag') else sh['row'].capitalize()
            seen[row] = seen.get(row, 0) + 1
            line.append((name, row if row == 'Flagship' else '%s %d' % (row, seen[row]), a))
            power[name] = float(sh['power'])
            info.append((name, sh['hull'], st))
        built.append((int(f), line))
    # research's, as ours; not our true damage (Deepened Wound): theirs is the fitted true_theirs (pair)
    eff = parse_effects(rows, set(ships)) + [e for e in data.effects if e.owner_kind == 'all' and e.stat != 'true_dmg']
    adm = {}
    for f, _ in built:
        if f in data.admirals:                               # our admiral of that fleet number stands in for theirs
            adm[100 + f] = data.admirals[f]
            for e in data.effects:
                if e.owner_kind == 'fleet' and e.owner == f:
                    x = copy.copy(e); x.owner = 100 + f; eff.append(x)
        else:
            adm[100 + f] = {'row_levels': {}, 'row_bonus_per_level': {}}
    view = View(data, ships, eff, adm)
    sims = {100 + f: FleetSim(view, 100 + f, line, {'targets': [{}]}, {}) for f, line in built}
    rep = next((x for x in getattr(data, 'fights', None) or [] if x.get('name') == tag), None)
    for f, (who, split, _) in admirals_of(data, doc, rep).items():
        if split is not None and 100 + f in sims:
            sims[100 + f].split, sims[100 + f].admiral = split, who
    return sims, power, info


# ------------------------------------------------------------------------------------------------ their admirals
ROWS4 = ('Front', 'Main', 'Rear', 'Flagship')


def formations(data):
    """data/formations.json's admirals: {name: {'split': [front, main, rear, flagship] in %, 'slots': {row: [classes]}
    or None}}; {} without the file."""
    path = os.path.join(getattr(data, 'folder', '') or '', 'formations.json')
    return (read_json(path).get('admirals') or {}) if os.path.exists(path) else {}


def _row_fit(classes, slots):
    """The fewest of a row's ships off their slot's recommended classes, the row's ships in any of its slots; None
    when the row holds more ships than the formation has slots there."""
    if len(classes) > len(slots):
        return None
    best = None
    for pos in itertools.permutations(range(len(slots)), len(classes)):
        m = sum(1 for c, p in zip(classes, pos) if slots[p] != 'any' and c not in slots[p].split('/'))
        best = m if best is None or m < best else best
    return best


def opponent_pool(data, rep):
    """The opponent's admirals as the report's battle screen shows them (rep's opponent_admirals, import-fight reads
    the portraits), a "?P3" by its name once data/portraits.json has one; None without them."""
    got = (rep or {}).get('opponent_admirals')
    if not got:
        return None
    path = os.path.join(getattr(data, 'folder', '') or '', 'portraits.json')
    named = {p.get('id'): p.get('admiral') for p in read_json(path).get('portraits') or []} if os.path.exists(path) else {}
    return [(named.get(n[1:]) or n) if str(n).startswith('?P') else n for n in got]


def admirals_of(data, doc, rep=None):
    """{fleet: (admiral, its split {row: share} or None, [(misfits, admiral) of every one that fits])} for an
    opponent's loadout: which admiral leads each fleet. A formation (data/formations.json) fits a fleet when each row
    holds no more ships than the formation has slots there; among those, the one with the fewest ships off a
    recommended class. A player leads each fleet with another admiral, so the fleets are told together, and where the
    report has the battle screen's portraits (opponent_pool) only those admirals count: then a fleet the result screen
    lists only in part (its other ships' rows guessed at import) takes any of them, and so does an admiral without a
    formation known (Zephy Serra, Serena, Ragna, a portrait not named yet), with the rules' split (settings.json
    enemy.row_share). Where several admirals fit equally (Jane, Ivan Krupski and Jonathan Power are all 3 front,
    2 main, 3 rear), the fleet's split is theirs averaged and its admiral reads "A / B". Without portraits, a fleet
    listed in part or that fits no formation keeps the rules' split (None); so do portraits no seating fits (misread)."""
    allF = formations(data)
    F = {n: a for n, a in allF.items() if a.get('slots')}
    if not F:
        return {}
    listed = {}
    for f, v in ((rep or {}).get('opponent_detail') or {}).items():
        if isinstance(v, dict) and v.get('ships') is not None:
            listed[int(f)] = len([x for x in str(v['ships']).split(',') if x.strip()])
    share = ((getattr(data, 'settings', None) or {}).get('enemy') or {}).get('row_share') or {}
    default = [100.0 * share.get(r, 0.0) for r in ROWS4] if share else [71.0, 15.0, 11.0, 3.0]
    split_of = lambda n: (allF.get(n) or {}).get('split') or default
    fleet_rows = {}
    for f, lst in doc['fleets'].items():
        if not lst:
            continue
        rows = {r: [] for r in ROWS4}
        for sh in lst:
            row = 'Flagship' if str(sh.get('row', '')).lower().startswith('flag') else str(sh.get('row', '')).capitalize()
            if row in rows:
                rows[row].append(sh.get('class') or '?')
        fleet_rows[int(f)] = (rows, int(f) in listed and listed[int(f)] < len(lst))

    def fit(name, rows):
        tot = 0
        for r in ROWS4:
            m = _row_fit(rows[r], F[name]['slots'].get(r) or [])
            if m is None:
                return None
            tot += m
        return tot

    def candidates(pool):                       # {fleet: [(misfits, admiral, or its place in pool)]}
        cands = {}
        for f, (rows, cut) in fleet_rows.items():
            if pool is None:
                out = [] if cut else [(m, n) for n in F for m in [fit(n, rows)] if m is not None]
            else:
                out = [(0 if (cut or n not in F) else fit(n, rows), k) for k, n in enumerate(pool)]
                out = [x for x in out if x[0] is not None]
            if out:
                cands[f] = sorted(out)
        return cands

    pool = opponent_pool(data, rep)
    for use, distinct in ([(pool, True)] if pool else []) + [(None, True), (None, False)]:
        cands = candidates(use)                 # each fleet its own admiral; else each its best alone
        fleets = sorted(cands)
        best, picks = None, {f: set() for f in fleets}
        for combo in itertools.product(*[cands[f] for f in fleets]):
            keys = [x for _, x in combo]
            if distinct and len(set(keys)) < len(keys):
                continue
            tot = sum(m for m, _ in combo)
            if best is None or tot < best:
                best, picks = tot, {f: set() for f in fleets}
            if tot == best:
                for f, (_, x) in zip(fleets, combo):
                    picks[f].add(x)
        if best is not None or not fleets:
            break
    name = (lambda x: use[x]) if use else (lambda x: x)
    out = {}
    for f in fleets:
        names = sorted(set(name(x) for x in picks[f]))
        fits = [(m, name(x)) for m, x in cands[f]]
        if not names:
            out[f] = (None, None, fits)
            continue
        sp = [sum(split_of(n)[i] for n in names) / len(names) for i in range(4)]
        tot = sum(sp) or 1.0
        out[f] = (' / '.join(names), {r: sp[i] / tot for i, r in enumerate(ROWS4)}, fits)
    return out


# ------------------------------------------------------------------------------------------------ the fight
class Side:
    """One fleet's sums, defence and attack per ship, worked out again only at its own events. memo: a dict that keeps
    them across fights (the planner's: one per set of rules), by the fleet's token and its state."""
    def __init__(self, sim, memo=None):
        self.sim, self.key, self.memo = sim, None, memo
        self.tok = getattr(sim, 'token', None) or id(sim)

    def refresh(self, rows):
        s = self.sim
        key = (tuple(s.alive), tuple(s.shield), sum(s.t >= m - TIME_EPS for m in s.marks))
        if key == self.key:
            return
        self.key = key
        got = self.memo.get((self.tok, key)) if self.memo is not None else None
        if got is None:
            n = len(s.names)
            counts = s._counts(s.alive)
            sums = [s._sums(i, s.alive, s.shield, counts) if s.alive[i] else None for i in range(n)]
            by_row = {}
            for i in range(n):
                if s.alive[i]:
                    by_row.setdefault(s.rows[i], []).append(i)
            got = (self._weights(rows, by_row), [self._defence(i, x) if x else None for i, x in enumerate(sums)],
                   [self._attack(i, x) if x else None for i, x in enumerate(sums)], by_row, {})
            if self.memo is not None:
                self.memo[(self.tok, key)] = got
        self.w, self.dfn, self.off, self.by_row, self.wx = got

    def _weights(self, rows, by_row):
        """Each living ship's share of the fire on this fleet: the shooter's row split (rows) over the occupied rows,
        a row's share over its ships, times each ship's focus."""
        s = self.sim
        w = [0.0] * len(s.names)
        eff = row_fire(rows, by_row, (s.data.settings.get('enemy') or {}).get('empty_row_fire', 'spread'))
        for r, idx in by_row.items():
            for i in idx:
                w[i] = eff[r] / len(idx) * s.focus[i]
        tw = sum(w) or 1.0
        return [x / tw for x in w]

    def weights(self, split):
        """The ships' shares of the fire of a shooter whose admiral splits it as `split` (FleetSim.split, from its
        formation: admirals_of); None: the rules' split (the duel's rows)."""
        if split is None:
            return self.w
        k = tuple(split[r] for r in ROWS4)
        w = self.wx.get(k)
        if w is None:
            w = self.wx[k] = self._weights(split, self.by_row)
        return w

    def _defence(self, i, x):
        a = self.sim.asm[i]
        rp = x.get('res_pct', 0.0)
        evd = (a.EVD + x.get('evd', 0.0)) * (1 + x.get('evd_pct', 0.0) + x.get('evd_pct_per_level', 0.0) * a.level)
        k = 1 + x.get('dmg_taken', 0.0)                     # damage reductions multiply (model.add_stat)
        R = tuple(a.RES[j] + a.RESb[j] * rp for j in range(3))
        return (a.Armor + a.ARb * x.get('armor_pct', 0.0) + reflective(x, R), R, evd,
                k * (1 + x.get('dmg_taken_hp', 0.0)), k * (1 + x.get('dmg_taken_shd', 0.0)),
                {c: x.get('dmg_taken_from.' + c, 0.0) for c in CLS}, self.sim.cls[i])

    def _attack(self, i, x):
        s, a = self.sim, self.sim.asm[i]
        if x.get('no_attack', 0.0) > 0:                       # Protection Force: it holds its fire
            return None
        F = (1 + x.get('final_damage', 0.0)) * s.dmg_f[i]
        dmg = 1 + x.get('damage', 0.0)
        att = 1 + a.att[''] + x.get('attack', 0.0)
        acu = a.ACU + x.get('acu', 0.0)
        vol = x.get('volley', 0.0)
        pen = lambda k, t: x.get(k, 0.0) + x.get(k + '.' + t, 0.0)
        guns = []
        for raw, atk, gacu, sp, t, z in a.guns:
            if t is None:
                continue
            A = att + a.att.get(t, 0.0) + x.get('attack.' + t, 0.0)
            guns.append(((raw + atk * vol) * A * F, raw * x.get('extra_hits.' + t, 0.0) * A * F,
                         acu + gacu + x.get('acu.' + t, 0.0), min(1.0, sp + pen('shield_pen', t)),
                         pen('armor_pen', t), pen('res_pen', t), x.get('damage_hp_shielded.' + t, 0.0),
                         dmg + x.get('damage.' + t, 0.0) + x.get('damage.' + z, 0.0), x.get('damage_vs.shielded.' + t, 0.0), RI[t]))
        sure = []                     # hits that never miss: subweapon strikes (no attack bonus or final damage), Mega Cannon
        for t in TYPES:
            st = x.get('strike.' + t, 0.0)
            if st:
                per_s = sum(g[0] / g[1] for g in a.guns if g[4] == t and g[1] > 0) / max(x.get('strike_every.' + t, 20.0), 1.0)
                v = st + (x.get('strike_per_level.' + t, 0.0) * a.level if s.strike_lv else 0.0)
                sure.append((per_s * v * s.dmg_f[i], SUB_SP.get(t, 0.3), pen('armor_pen', t), pen('res_pen', t),
                             x.get('damage_hp_shielded.' + t, 0.0), dmg + x.get('damage.' + t, 0.0), RI[t]))
        mc = x.get('mega_cannon', 0.0)
        if mc:
            R0 = a.RES[0] + a.RESb[0] * x.get('res_pct', 0.0)
            sure.append((mc * R0 * F, 0.325, pen('armor_pen', 'kin'), 0.0, 0.0, dmg + x.get('damage.kin', 0.0), 0))
        return (guns, sure, s.cls[i], {c: x.get('damage_vs.' + c, 0.0) for c in CLS}, x.get('damage_vs.unshielded', 0.0),
                x.get('damage_to_shield', 0.0), x.get('true_dmg', 0.0))


def pair(A, B, r):
    """Fleet A's whole fire on fleet B per second, each target's share of the fire (B.weights of A's split: its
    admiral's, admirals_of) in it: ([(shield, hull while shielded, hull unshielded)] per ship of B (None: not hit),
    [what each ship of A deals, at B's shields now])."""
    sa, sb = A.sim, B.sim
    ak, rk, sk = r['armor_k'], r['res_hull_k'], r['res_shd_k']
    b, up, low = r['hit_base'], r['hit_up'], r['hit_low']
    # true damage: this share of a hit ignores every reduction: the base, the opponents' fitted share, the shooter's own
    t0 = r.get('true_dmg', 0.0) + (r.get('true_theirs', 0.0) if sa.fleet > 100 else 0.0)
    shooters = [(i, A.off[i]) for i in range(len(sa.names)) if sa.alive[i] and A.off[i]]
    rates = [None] * len(sb.names)
    dealt = [0.0] * len(sa.names)
    Bw = B.weights(getattr(sa, 'split', None))
    for j in range(len(sb.names)):
        if not sb.alive[j] or Bw[j] <= 0:
            continue
        armor, R, evd, kh0, ks0, frm, cj = B.dfn[j]
        wj, up_j = Bw[j], sb.shield[j]
        mit = {}                              # (armor pen, resistance pen, type) -> (hull factor, shield factor)
        Sj = H1j = H2j = 0.0
        for i, (guns, sure, ci, vs, vu, dts, td) in shooters:
            t = min(1.0, t0 + td)
            kf = 1 + frm.get(ci, 0.0)
            kh = max(0.05, kh0 * kf) * wj * (1 - t)       # the reduced share; t * wj is the true damage's
            ks = max(0.05, ks0 * kf) * wj * (1 - t)
            tw = t * wj
            vsj = vs[cj]
            S = H1 = H2 = 0.0
            for main, extra, acu, sp, ap, rp, hps, D, vsh, ti in guns:
                h = b + (acu - evd) / up if acu >= evd else b - b * (evd - acu) / (low + evd - acu)   # hit_chance
                X = main * h + extra
                m = mit.get((ap, rp, ti))
                if m is None:
                    Ae = armor * max(0.0, 1 - ap); Re = R[ti] * max(0.0, 1 - rp)
                    m = mit[(ap, rp, ti)] = ((1 - Ae / (ak + Ae)) * (1 - Re / (rk + Re)), 1 - Re / (sk + Re))
                Dsh = D + vsj + vsh
                S += X * Dsh * (1 - sp) * (tw + m[1] * ks) * (1 + dts)
                H1 += X * Dsh * sp * (tw + m[0] * kh) * (1 + hps)
                H2 += X * (D + vsj + vu) * (tw + m[0] * kh)
            for v, sp, ap, rp, hps, D, ti in sure:
                m = mit.get((ap, rp, ti))
                if m is None:
                    Ae = armor * max(0.0, 1 - ap); Re = R[ti] * max(0.0, 1 - rp)
                    m = mit[(ap, rp, ti)] = ((1 - Ae / (ak + Ae)) * (1 - Re / (rk + Re)), 1 - Re / (sk + Re))
                X = v * (D + vsj)
                S += X * (1 - sp) * (tw + m[1] * ks) * (1 + dts)
                H1 += X * sp * (tw + m[0] * kh) * (1 + hps)
                H2 += X * (tw + m[0] * kh)
            Sj += S; H1j += H1; H2j += H2
            dealt[i] += (S + H1) if up_j else H2
        rates[j] = (Sj, H1j, H2j)
    return rates, dealt


class Duel:
    """ours, theirs: {fleet: FleetSim} (theirs numbered 101-105); power: their ships' power; r: the rules. memo,
    cache: dicts that keep each fleet's work (Side.refresh) and each pair of fleets' fire (pair) across fights, by the
    fleets' tokens (FleetSim.token, unique while they last) and states: the planner's, one per set of rules. kills:
    credit each of our ships lost to the opponent's fleets that did its damage (the replays' table; the planner
    doesn't need it)."""
    def __init__(self, ours, theirs, power, r, cap=LIMIT, memo=None, cache=None, kills=True):
        self.sides = [{f: Side(s, memo) for f, s in ours.items() if s.names},
                      {f: Side(s, memo) for f, s in theirs.items() if s.names}]
        self.power, self.r, self.cap, self.kills = power, r, cap, kills
        self.cache = cache
        self.rows = row_split(r)
        self.k = (r['k_ours'], r['k_theirs'])

    def run(self, mc=False, seed=0):
        rng = random.Random(seed)
        for side in self.sides:
            for x in side.values():
                x.sim.start(); x.key = None
        cache = self.cache if self.cache is not None else {}
        sides, kills = self.sides, self.kills
        took = [{f: {} for f in side} for side in sides]            # damage each ship took, by the fleet that dealt it
        t, pick, next_round = 0.0, {}, 0.0
        while t < self.cap - 1e-9:
            live = [[f for f, x in side.items() if any(x.sim.alive)] for side in sides]
            if not live[0] or not live[1]:
                break
            for k in (0, 1):
                for f in live[k]:
                    sides[k][f].refresh(self.rows)
            if mc:
                if t >= next_round - 1e-9:
                    pick = {(k, f): rng.choice(live[1 - k]) for k in (0, 1) for f in live[k]}
                    next_round = t + ROUND
                for (k, f), g in list(pick.items()):          # a target that fell within the round: another
                    if g not in live[1 - k]:
                        pick[(k, f)] = rng.choice(live[1 - k])
            rate = [{f: [[0.0, 0.0, 0.0] for _ in sides[k][f].sim.names] for f in live[k]} for k in (0, 1)]
            out = [{f: [0.0] * len(sides[k][f].sim.names) for f in live[k]} for k in (0, 1)]
            got = []                                           # (side, fleet, by fleet, its rates on it) for the kills
            for k in (0, 1):
                for fa in live[k]:
                    A = sides[k][fa]
                    tgts = [pick[(k, fa)]] if mc else live[1 - k]
                    kk = self.k[k] / len(tgts)
                    oa = out[k][fa]
                    for fb in tgts:
                        B = sides[1 - k][fb]
                        ck = (A.tok, A.key, B.tok, B.key)
                        p = cache.get(ck)
                        if p is None:
                            p = cache[ck] = pair(A, B, self.r)
                        rates, dealt = p
                        rt = rate[1 - k][fb]
                        for j, x in enumerate(rates):
                            if x:
                                y = rt[j]; y[0] += x[0] * kk; y[1] += x[1] * kk; y[2] += x[2] * kk
                        for i, v in enumerate(dealt):
                            oa[i] += v * kk
                        if kills:
                            got.append((1 - k, fb, fa, rates, kk))
            dt = self.cap - t
            if mc:
                dt = min(dt, max(next_round - t, 1e-6))
            for k in (0, 1):
                for f in live[k]:
                    s = sides[k][f].sim
                    for m in s.marks:
                        if s.t < m - TIME_EPS:
                            dt = min(dt, m - s.t); break
                    for j, (S, H1, H2) in enumerate(rate[k][f]):
                        if s.alive[j]:
                            if s.shield[j]:
                                dt = min(dt, s.shd[j] / S if S > 0 else dt, s.hp[j] / H1 if H1 > 0 else dt)
                            elif H2 > 0:
                                dt = min(dt, s.hp[j] / H2)
            dt = max(dt, 1e-6)
            for k in (0, 1):
                for f in live[k]:
                    dl = sides[k][f].sim.dealt
                    for i, v in enumerate(out[k][f]):
                        dl[i] += v * dt
            for side, fb, fa, rates, kk in got:
                s = sides[side][fb].sim
                for j, x in enumerate(rates):
                    if x:
                        by = took[side][fb].setdefault(j, {})
                        by[fa] = by.get(fa, 0.0) + ((x[0] + x[1]) if s.shield[j] else x[2]) * kk * dt
            t += dt
            for k in (0, 1):
                for f in live[k]:
                    s = sides[k][f].sim
                    for j, (S, H1, H2) in enumerate(rate[k][f]):
                        if not s.alive[j]:
                            continue
                        if s.shield[j]:
                            s.shd[j] -= S * dt; s.hp[j] -= H1 * dt
                            if s.shd[j] <= 1e-6 * max(1.0, s.shdmax[j]):
                                s.shd[j] = 0.0; s.shield[j] = False
                        else:
                            s.hp[j] -= H2 * dt
                        if s.hp[j] <= 1e-6 * max(1.0, s.hpmax[j]):
                            s.alive[j] = False; s.life[j] = t
                    s.t = t
        return self.result(t, took)

    def result(self, t, took):
        ours, theirs = self.sides
        res = {'end': t, 'won': not any(any(x.sim.alive) for x in theirs.values()),
               'lost': not any(any(x.sim.alive) for x in ours.values()), 'ours': {}, 'theirs': {}, 'kills': {}}
        for f, x in ours.items():
            s = x.sim
            life = [t if a else l for a, l in zip(s.alive, s.life)]
            res['ours'][f] = {'damage': sum(s.dealt), 'life': max(life), 'alive': any(s.alive),
                              'ships': {n: (dd, l, a) for n, dd, l, a in zip(s.names, s.dealt, life, s.alive)}}
            for j, by in took[0][f].items():                  # a ship lost: credited to who did its damage, by share
                if not s.alive[j]:
                    tot = sum(by.values()) or 1.0
                    for g, v in by.items():
                        res['kills'][g - 100] = res['kills'].get(g - 100, 0.0) + v / tot
        lost = 0.0
        for f, x in theirs.items():
            dead = [n for n, a in zip(x.sim.names, x.sim.alive) if not a]
            lost += sum(self.power[n] for n in dead)
            res['theirs'][f - 100] = {'dead': len(dead), 'of': len(x.sim.names), 'damage': sum(x.sim.dealt),
                                      'ehp': sum(x.sim.hpmax) + sum(x.sim.shdmax)}
        res['their_lost'] = lost / (sum(self.power.values()) or 1.0)     # the loadouts' power, bare as their screens
        return res


# ------------------------------------------------------------------------------------------------ the reports, and the fit
FIT = [('k_ours', 0.5, 3.0), ('k_theirs', 0.5, 5.0), ('true_theirs', 0.0, 0.03)]   # the row split and GAME: rules_of


def with_loadout(data):
    """The fight reports that have the opponent's loadout, oldest first."""
    return [r for r in sorted(data.fights, key=lambda r: str(r.get('date', ''))) if r.get('name') in data.loadouts]


class Replay:
    """One report fought again: our fleets as fought (its setup), the opponent from its loadout."""
    def __init__(self, data, rep):
        from .calibrate import Fitter, AsFought
        F = Fitter(data, [rep['name']], 'pool')
        self.rep, self.obs = rep, F.obs[0]
        self.ours = {f: FleetSim(F.views[0], f, F.lineups[0][f], {'targets': [{}]}, {}) for f in F.lineups[0]}
        # our research stands in for theirs: the research of the fight's day, as its setup keeps it
        as_then = AsFought(data, {}, None, (rep.get('setup') or {}).get('research'))
        self.theirs, self.power, self.info = their_fleets(as_then, data.loadouts[rep['name']], rep['name'])

    def run(self, r, mc=False, seed=0):
        return Duel(self.ours, self.theirs, self.power, r).run(mc, seed)

    def loss(self, res):
        """How far a replay is from the report: each fleet's damage (log ratio) and life, each ship's life (as shares
        of the fight's length), how much of the opponent's strength went down and when the fight ended."""
        rep, T = self.rep, float(self.rep['duration_s'])
        miss = lambda m, real, alive: (max(0.0, T - m) if alive else m - real) / T
        L = 0.0
        for f, m in res['ours'].items():
            r = rep['fleets'][str(f)]
            L += math.log(max(m['damage'], 1.0) / r['damage']) ** 2 + miss(m['life'], r['life'], r.get('alive')) ** 2
        sl = [miss(life, o[1]['life'], o[1].get('alive')) ** 2
              for m in res['ours'].values() for n, (_, life, _) in m['ships'].items()
              for o in [self.obs['ships'].get(n)] if o and 'life' in o[1]]
        L += 5.0 * sum(sl) / max(1, len(sl))
        L += 4.0 * (res['their_lost'] - rep['opponent_lost'] / rep['opponent_strength']) ** 2
        return L + 2.0 * ((res['end'] - T) / T) ** 2


def _to(v, lo, hi):
    t = min(max((v - lo) / (hi - lo), 1e-4), 1 - 1e-4)
    return math.log(t / (1 - t))


def _from(x, lo, hi):
    return lo + (hi - lo) / (1 + math.exp(-x))


_R = {}


def _init(folder):
    from .data import Data
    d = Data(folder)
    for rep in with_loadout(d):
        _R[rep['name']] = Replay(d, rep)


def _loss(task):
    name, r = task
    x = _R[name]
    return x.loss(x.run(r))


# the simplex stops in the nearest dip: fit starts from the rules kept, from these, and keeps the best
STARTS = [{'k_ours': 1.3, 'k_theirs': 1.5, 'true_theirs': 0.01}]


def fit(data, names=None, log=print, workers=None, iters=700):
    """The rules fitted to the reports with a loadout (names: only those): {rule: value}, the loss."""
    from .calibrate import nelder_mead
    names = names or [r['name'] for r in with_loadout(data)]
    base = rules_of(data)
    workers = min(len(names), workers or max(1, (os.cpu_count() or 2) - 1))
    pool = mp_pool(data.folder, workers)
    t0 = time.time()
    rules = lambda x: dict(base, **{k: _from(xi, lo, hi) for xi, (k, lo, hi) in zip(x, FIT)})
    best = (None, 1e18)
    try:
        for st in [base] + [dict(base, **x) for x in STARTS]:
            x, L = nelder_mead(lambda x: sum(pool.map(_loss, [(n, rules(x)) for n in names])),
                               [_to(st[k], lo, hi) for k, lo, hi in FIT], step=0.5, iters=iters, tol=1e-5,
                               log=lambda s: log('%s (%.0f s)' % (s, time.time() - t0)))
            log('from k %.2f/%.2f, their true damage %.2f%%: loss %.3f' % (st['k_ours'], st['k_theirs'],
                                                                           100 * st.get('true_theirs', 0.0), L))
            if L < best[1]:
                best = (rules(x), L)
    finally:
        pool.close()
    return best


def mp_pool(folder, workers):
    import multiprocessing as mp
    return mp.get_context('spawn').Pool(workers, initializer=_init, initargs=(folder,))


# ------------------------------------------------------------------------------------------------ the planner's fight
ROWS = ('Flagship', 'Front', 'Main', 'Rear')


def _row(sh):
    return 'Flagship' if sh['row'].lower().startswith('flag') else sh['row'].capitalize()


def median_doc(docs):
    """A median opponent made of real ships (so their skills stay whole): per fleet rank (by power, strongest first)
    the formation most of the loadouts have, and per row slot (a row's ships by power) the ship of median power among
    theirs there."""
    ranked = [sorted(doc['fleets'].values(), key=lambda l: -sum(x['power'] for x in l)) for doc in docs]
    out = {}
    for r in range(max(map(len, ranked))):
        fl = [x[r] for x in ranked if len(x) > r]
        shape = Counter(tuple(sum(_row(x) == w for x in f) for w in ROWS) for f in fl).most_common(1)[0][0]
        ships = []
        for w, n in zip(ROWS, shape):
            cols = [sorted([x for x in f if _row(x) == w], key=lambda x: -x['power']) for f in fl]
            for k in range(n):
                cand = [c[k] for c in cols if len(c) > k] or [c[-1] for c in cols if c]
                med = statistics.median(x['power'] for x in cand)
                ships.append(min(cand, key=lambda x: abs(x['power'] - med)))
        out[str(r + 1)] = ships
    return {'fleets': out}


class Planner:
    """The planner's fight with settings.json "planner_opponent": "replays": our fleets against the opponents of the
    fight reports with a loadout (each fight, a repeat against the same line-up too), ship against ship (Duel,
    data/duel.json's rules), each scenario's fleets against as many of each opponent's strongest fleets (Heaven's
    Veil: our Fleets 1-3 against its three strongest, a what-if from the 5-fleet reports). Each fight is measured
    against itself with data/ as it is (base), so every opponent counts the same: a fleet's score in it is its damage,
    in a win times max(1, replay_win x the length of that fight now / its length), as a share of the same with data/ as
    it is; its value is that share averaged over the opponents and scenarios, times its mean damage in them now (so the
    numbers read as damage). In a fight we win, sooner is better; in one we lose, more damage; a win counts at least
    as much as a loss with the same damage (fights have no time limit). A line-up is first fought against the median opponent (median_doc) alone: one that comes out
    worse there than the anchor (the state before the move, Search.value sets it) by more than settings.json
    replay_screen, at the highest-ranked fleet it changes (as fleet_first judges; else the weighted sum), isn't fought
    against the others, and its values are the anchor's times what the median says. upgrades sets no anchor: every
    line is fought against all of them."""
    def __init__(self, data, ev):
        reps = with_loadout(data)               # every fight counts: BudvaD31, fought twice on Dec 12, counts twice
        if not reps:
            raise DataError('settings.json planner_opponent "replays": no fight report has a loadout '
                            '(data/fights/loadouts/); use "pool"')
        self.data, self.ev = data, ev
        self.r = rules_of(data)
        self.first = fleet_first(data.settings)
        self.fleets = sorted(data.admirals)
        self.W = fleet_weights(data.settings, self.fleets)
        self.screen = float(data.settings.get('replay_screen', 0.0))
        self.win = float(data.settings.get('replay_win', WIN))
        self._base, self._scale = {}, None                  # each fight with data/ as it is: never cleared (clear())
        self.memo, self.cache = LRU(20000), LRU(40000)       # Side.refresh and pair(), across fights
        self.full, self.quick_v, self.own = LRU(100000), LRU(100000), LRU(40000)
        self.anchor_v = None
        self.quick_calls = 0
        self.opps = [self._opponent(r['name'], data.loadouts[r['name']]) for r in reps]
        self.median = self._opponent('median', median_doc([data.loadouts[r['name']] for r in reps]))
        self._threat = None                                 # what they shoot (threat), for tough()
        self.tough_c = LRU(50000)
        self.names = [r['name'] for r in reps]
        p = rules_path(data)
        self.fitted = read_json(p).get('fitted', '?') if os.path.exists(p) else 'never: the game mechanics tab\'s rules'

    def _opponent(self, name, doc):
        sims, power, _ = their_fleets(self.data, doc, name)
        for g, s in sims.items():
            s.token = ('them', name, g)
        order = sorted(sims, key=lambda g: -sum(power[n] for n in sims[g].names))
        return name, sims, power, order

    def clear(self):
        for c in (self.memo, self.cache, self.full, self.quick_v, self.own, self.tough_c):
            c.clear()
        self.anchor_v = None

    @property
    def threat(self):
        """threat_of the opponents of the reports with a loadout (the user, Dec 6: protect against what they shoot, and
        count a fleet by what it really did, not by its guns alone: a weak fleet full of missiles that falls in 10 s
        hardly matters). Each report weighs the same. Within one, each of its fleets by the Strength Destroyed of ours
        the report credits it with (opponent_detail kills; where the report lacks them, by its damage in the replay),
        each ship of a fleet by its damage in the replay against our fleets as data/ has them (one that falls early
        counts less), and each gun of a ship by its damage per second with the ship's attack bonuses. Worked out once a
        run, so each new report with a loadout counts at the next."""
        if self._threat is None:
            from .state import State
            st, ev = State(self.data), self.ev
            fl = ev.fleets_in(0)
            reps = {r['name']: r for r in with_loadout(self.data)}
            guns = []
            for name, sims, power, order in self.opps:
                ours = {f: ev.sim(st, 0, f) for f in fl}
                theirs = {g: sims[g] for g in order[:len(fl)]}
                pw = {n: power[n] for g in theirs for n in theirs[g].names}
                res = Duel(ours, theirs, pw, self.r, memo=self.memo, cache=self.cache, kills=False).run()
                dealt = {g: list(theirs[g].dealt) for g in theirs}       # read now: the next fight resets them
                det = (reps.get(name) or {}).get('opponent_detail') or {}
                kills = {100 + int(k): v.get('kills') for k, v in det.items() if isinstance(v, dict)}
                real = bool(kills) and all(kills.get(g) is not None for g in theirs) and sum(kills.get(g, 0) for g in theirs) > 0
                fw = {g: (kills[g] if real else res['theirs'][g - 100]['damage']) for g in theirs}
                tot = sum(fw.values()) or 1.0
                for g, sim in theirs.items():
                    if fw[g] <= 0:
                        continue
                    ds = sum(dealt[g])
                    for i, a in enumerate(sim.asm):
                        att = a.att or {}
                        gl = [(raw * (1 + att.get('', 0.0) + att.get(ty, 0.0)), TYPE_I[ty], a.ACU + acu, sp)
                              for raw, atk, acu, sp, ty, z in a.guns if ty in TYPE_I]
                        gs = sum(x[0] for x in gl)
                        if gs <= 0:
                            continue
                        sw = dealt[g][i] / ds if ds > 0 else gs / max(1e-9, sum(sum(x[0] for x in a2.guns) for a2 in sim.asm))
                        for w, ti, acu, sp in gl:
                            guns.append((fw[g] / tot * sw * w / gs / len(self.opps), ti, acu, sp))
            self._threat = threat_of(guns, len(self.opps))
            self._threat['true'] = self.r.get('true_theirs', 0.0)     # their true damage share, as pair() has it
            self._threat['real_kills'] = sum(1 for r in reps.values() if all(
                isinstance(v, dict) and v.get('kills') is not None for v in (r.get('opponent_detail') or {}).values())
                and r.get('opponent_detail'))
        return self._threat

    def tough(self, state, ship):
        """ship_toughness of a fielded ship of state against the opponents' fire (self.threat), or None (benched, not
        ready). Remembered by its fleet's line-up."""
        p = state.place.get(ship)
        if p is None or not self.data.ships[ship].ready:
            return None
        lid = self.ev.lineup_id(state, p[0])
        key = (p[0], lid, ship)
        v = self.tough_c.get(key)
        if v is None:
            sim = self.ev.sim(state, 0, p[0], lid)
            if ship not in sim.names:
                return None
            v = self.tough_c[key] = ship_toughness(sim, sim.names.index(ship), self.threat, self.r)
        return v

    def _duel(self, k, opp, sims_of):
        fl = self.ev.fleets_in(k)
        name, sims, power, order = opp
        ours = {f: sims_of(f) for f in fl}
        theirs = {g: sims[g] for g in order[:len(fl)]}
        pw = {n: power[n] for g in theirs for n in theirs[g].names}
        return ours, Duel(ours, theirs, pw, self.r, memo=self.memo, cache=self.cache, kills=False).run()

    def base(self, k, opp):
        """Scenario k's fight against opp with data/ as it is (Evaluator.frozen): its length, whether we win, each
        fleet's score (win_factor) in it. Worked out once per Planner, never cleared: what every line-up is measured
        against, whatever changes in between (admirals.py changes levels and clears the caches)."""
        key = (k, opp[0])
        b = self._base.get(key)
        if b is None:
            st, ev = self.ev.frozen(), self.ev
            ours, res = self._duel(k, opp, lambda f: ev.sim(st, 0, f))
            end = max(res['end'], 1.0)
            sc = self.win_factor(res['won'], end, end)
            b = self._base[key] = {'end': end, 'won': res['won'], 'damage': {f: res['ours'][f]['damage'] for f in ours},
                                   'score': {f: max(res['ours'][f]['damage'] * sc, 1.0) for f in ours}}
        return b

    @property
    def scale(self):
        """{fleet: its mean damage in the fights it is in, with data/ as it is}: what its value is in, so the values
        read as damage (only their changes count)."""
        if self._scale is None:
            sums = {f: [] for f in self.fleets}
            for k in range(len(self.ev.wts)):
                for opp in self.opps:
                    for f, x in self.base(k, opp)['damage'].items():
                        sums[f].append(x)
            self._scale = {f: (sum(v) / len(v) if v else 1.0) for f, v in sums.items()}
        return self._scale

    def win_factor(self, won, end, length_now):
        """A fight's damage counts times this: in a win max(1, replay_win x length_now / end), in a loss 1. So a sooner
        win counts more, a win never less than a loss with the same damage (Dec 13: with a fixed 240 s yardstick, a
        win after 240 s counted less: Feininger PE 13 -> 18 on Pyxis kept it alive 7 s longer, the Heaven's Veil replay
        of BudvaD31, a what-if from its 5-fleet report, became a win at 302 s, x0.79, and the level-up scored -0.85%),
        and there is no time limit to measure against (the user, Dec 13: no fight has one), so each fight is measured
        by its own length now: with 240 s the quick wins counted up to x3 (Crownstec's Heaven's Veil replay, 79 s) and
        the fights we lose x1, so a 1% gain against the weakest opponents was worth up to 3 times one where we lose.
        replay_win (2): a win as soon as the fight ends now counts as two losses with the same damage; a win only
        drops to x1 at twice its length now, so it is better sooner and worse later all the way there."""
        return max(1.0, self.win * length_now / max(end, 1.0)) if won else 1.0

    def fight(self, sims_of, opps, detail=False):
        """{fleet: value} against opps; with detail also [(scenario vs opponent, {fleet: (FleetSim, result)}, info)]. Each
        fight counts the same: a fleet's score in it (damage times win_factor) as a share of its score there with data/
        as it is (base), averaged, times scale."""
        ev = self.ev
        tot = {f: 0.0 for f in self.fleets}
        det = []
        S = self.scale
        for k, w in enumerate(ev.wts):
            fl = ev.fleets_in(k)
            for opp in opps:
                name = opp[0]
                b = self.base(k, opp)
                ours, res = self._duel(k, opp, sims_of)
                sc = self.win_factor(res['won'], res['end'], b['end'])
                for f in fl:
                    tot[f] += w * res['ours'][f]['damage'] * sc / b['score'][f] * S[f] / len(opps)
                if detail:
                    det.append(('%s vs %s' % (ev.scen[k]['name'], name),
                                {f: (ours[f], {'damage': res['ours'][f]['damage'], 'ship_damage': list(ours[f].dealt),
                                               'life': [res['ours'][f]['ships'][n][1] for n in ours[f].names],
                                               'alive': res['ours'][f]['alive']})
                                 for f in fl}, res))
        return (tot, det) if detail else tot

    def _sims(self, state):
        ids = {f: self.ev.lineup_id(state, f) for f in self.fleets}
        return tuple(ids[f] for f in self.fleets), lambda f: self.ev.sim(state, 0, f, ids[f])

    def quick(self, state):
        sig, sims_of = self._sims(state)
        v = self.quick_v.get(sig)
        if v is None:
            self.quick_calls += 1
            v = self.quick_v[sig] = self.fight(sims_of, [self.median])
        return v

    def battle(self, state, detail=False):
        sig, sims_of = self._sims(state)
        if detail:
            return self.fight(sims_of, self.opps, detail=True)
        v = self.full.get(sig)
        if v is not None:
            return v
        a = self.anchor_v
        if a is not None and a[0] != sig and self.screen > 0:
            q, (_, qa, fa) = self.quick(state), a
            if self.first:
                f, d = top_change(qa, q, {g: max(qa[g], 1e-9) for g in qa}, SHIFT_TOL)
                worse = f is not None and d < -self.screen
            else:
                worse = sum(self.W[g] * (q[g] - qa[g]) / max(qa[g], 1e-9) for g in q) < -self.screen * sum(self.W.values())
            if worse:
                return {g: fa[g] * q[g] / max(qa[g], 1e-9) for g in q}
        self.ev.calls += 1
        v = self.full[sig] = self.fight(sims_of, self.opps)
        return v

    def anchor(self, state):
        """The state a move starts from: what screened line-ups are measured against."""
        sig, _ = self._sims(state)
        if self.anchor_v is None or self.anchor_v[0] != sig:
            self.anchor_v = (sig, self.quick(state), self.battle(state))

    def own_value(self, state, f, ref):
        """Fleet f's value with every other fleet as in ref (Evaluator.own_value)."""
        ev = self.ev
        key = tuple(ev.lineup_id(state if g == f else ref, g) for g in self.fleets) + (f,)
        v = self.own.get(key)
        if v is None:
            v = self.own[key] = self.fight(lambda g: ev.sim(state if g == f else ref, 0, g), self.opps)[f]
        return v
