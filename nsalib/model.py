"""Ship stats and the fight simulation.

A ship's own screen comes from the game's rules in settings.json ("stats"): hull primaries at the hull's level, plus the
components at their shown whole-number values, times one multiplier per stat (base research + class + hull research +
the ship's enhancements + breakthrough). screen() adds what the in-fleet screen also shows: the admiral's fleet bonus
and the row bonuses. In a fight, admiral skills, row, flagship and ship skills come on top from admirals.json and
effects.json: bonuses of one kind add up (attack with attack, damage with damage, final damage with final damage), the
kinds multiply, and damage reductions multiply each other: (1 - r1) x (1 - r2) ... (the game's System Detail).

The fight runs from event to event (a shield breaking, a ship dying). Between events every rate is constant, so it is
exact for the model and fast. Skills of a ship stop when it dies; conditions such as "exactly 3 destroyers" or "while its
shield holds" are re-checked at every event, and a timed one ("time<12": Protection Force's first 12 s) ends at its mark.

All five fleets fight one shared opponent (Battle): its fire spreads over the living fleets by fleet_pressure, so when a
fleet falls the others take its share. In calibrate its strength wears down with the damage it takes, its fire with it,
as in your reports; calibrate fits how much fire and how much damage one million of its strength stands for. The
planner's opponent is strength_ratio (1.1) times your strength, from your latest fight report, and doesn't wear down: a
fleet's score is the damage it deals before it falls.
"""
import math
from collections import OrderedDict
from .data import pos_row, CLASSES, GUNS, own_strength

RES_I = {'kin': 0, 'beam': 1, 'mis': 2}
TYPES = ('beam', 'kin', 'mis')


SUB_SP = {'mis': 0.5, 'beam': 0.15, 'kin': 0.3}     # shield penetration of a subweapon strike: that of most guns of its type
TIME_EPS = 1e-6     # a fight time this close to a condition's mark (time<12) counts as reached
ROW_ORDER = ('Front', 'Main', 'Flagship', 'Rear')   # front to back, as the formation screen shows the rows


def row_fire(share, occupied, rule):
    """Each occupied row's share of the fire on a fleet (the caller normalises). share: the attacker's split by row
    (settings.json enemy.row_share); occupied: the rows with a living ship. An empty row's share goes by `rule`
    (settings.json enemy.empty_row_fire): "spread" over the occupied rows in proportion (the model until Dec 2),
    "flagship" to the flagship (PvE tests, Dec 2: with only Front and Flagship filled, the flagship took about 26% of
    the fire, near 3 + 15 + 11 = 29%, not the 4% "spread" gives), "next" to the next occupied row behind it (Front,
    Main, Flagship, Rear), or in front of it when none is behind. With the flagship gone, "flagship" spreads."""
    out = {r: share.get(r, 0.0) for r in occupied}
    if rule not in ('flagship', 'next') or not out:
        return out
    for k, r in enumerate(ROW_ORDER):
        if r in out:
            continue
        if rule == 'flagship':
            to = 'Flagship' if 'Flagship' in out else None
        else:
            to = next((x for x in ROW_ORDER[k + 1:] if x in out), None) or \
                 next((x for x in reversed(ROW_ORDER[:k]) if x in out), None)
        if to:
            out[to] += share.get(r, 0.0)
    return out


def reflective(s, R):
    """Armor a ship gains in combat from its own resistance (Pacificator's Reflective Armor: every 10 laser resistance
    gives 2 armor, 5 enhanced): armor_per_res.beam (.kin, .mis) times that resistance in combat (R: kin, beam, mis)."""
    return sum(s.get('armor_per_res.' + t, 0.0) * R[RES_I[t]] for t in TYPES)


def hit(acc, evd):
    """The game's final accuracy: what a gun's attacks deal on average, as a share of a hit. Above 100% every attack
    hits and deals that much more damage (130%: x1.3, a separate multiplier), so it has no cap."""
    if acc >= evd:
        return 0.30 + (acc - evd) / 10000.0
    gap = evd - acc
    return 0.30 - 0.30 * gap / (5000.0 + gap)


def add_stat(d, k, v):
    """A bonus into a ship's sums: bonuses of one kind add up, but a damage reduction multiplies what the others
    leave of the damage taken, (1 - r1) x (1 - r2) ... (the game's rule), kept as the total change."""
    if k.startswith('dmg_taken'):
        d[k] = (1 + d.get(k, 0.0)) * (1 + v) - 1
    else:
        d[k] = d.get(k, 0.0) + v


def step(table, level):
    """Value of a breakthrough table {"60": 0.15, "70": 0.33} at a hull level."""
    v = 0.0
    for k, x in (table or {}).items():
        if level >= int(k):
            v = max(v, x)
    return v


def shown(x):
    """A number as the game shows it: whole below 1000, cut to 2 decimals in k below 100k, rounded to whole k above,
    and from a million on 2 decimals in M ("1,12M": Agony Hecate's shield, Dec 4; taken as rounded)."""
    if x >= 1000000:
        return ('%.2f' % (math.floor(x / 10000 + 0.5) / 100)).rstrip('0').rstrip('.') + 'M'
    if x >= 100000:
        return '%dk' % math.floor(x / 1000 + 0.5)
    if x >= 1000:
        return ('%.2f' % (math.floor(x / 10 + 1e-9) / 100)).rstrip('0').rstrip('.') + 'k'
    return '%d' % math.floor(x + 1e-9)


def parse_shown(t):
    """'3.61k' -> (3610, 10): the value and the step the game cuts or rounds to; None for '' or '—'."""
    t = (t or '').strip().replace(',', '')
    if not t or t in ('-', '—'):
        return None
    k, m = t[-1] in 'kK', t[-1] in 'mM'
    v = float(t[:-1] if k or m else t) * (1000 if k else 1000000 if m else 1)
    if v >= 100000:
        return v, 0.0                    # rounded: the middle of the range is the value itself
    return v, (10.0 if v >= 1000 else 1.0)


def same_shown(a, b):
    pa, pb = parse_shown(a), parse_shown(b)
    return pa is not None and pb is not None and abs(pa[0] - pb[0]) < 1e-6


# ------------------------------------------------------------------------------------------------ assembly stats
class Assembly:
    __slots__ = ('HP', 'SHD', 'Armor', 'RES', 'EVD', 'ACU', 'HPb', 'SHDb', 'ARb', 'RESb', 'flat', 'm', 'att', 'guns', 'dps', 'level', 'fx')


def multipliers(data, ship, level):
    """The ship screen's multiplier per stat and its attack bonuses (general and per gun type) at a hull level."""
    S = data.stats
    rar = ship.rarity
    cls = S['class'][ship.cls]
    hr = data.hull_research(ship)
    E, A = ship.enh, ship.adjust
    base = S['base']
    def tot(k, *extra):
        return base.get(k, 0.0) + cls.get(k, 0.0) + hr.get(k, 0.0) + E.get(k, 0.0) + A.get(k, 0.0) + sum(extra)
    m = {'hp': tot('hp_pct', step(S['breakthrough_hp'].get(rar), level)),
         'shd': tot('shd_pct'),
         'armor': tot('armor_pct'),
         'res': tot('res_pct'),
         # kinetic/laser/missile resistance % on top of 'res' (research per resistance type)
         'res_t': tuple(hr.get(k, 0.0) + E.get(k, 0.0) + A.get(k, 0.0) for k in ('res_pct.kin', 'res_pct.beam', 'res_pct.mis'))}
    perk = S['attack_per_level_above_30'][rar] * max(0, level - 30)
    att = {'': base['attack'][rar] + cls.get('attack', 0.0) + hr.get('attack', 0.0) + E.get('attack', 0.0) + A.get('attack', 0.0)
           + perk + step(S['breakthrough_attack'].get(rar), level)}
    for g in GUNS:
        k = 'attack.' + g
        att[g] = S['gun_research'].get(g, 0.0) + hr.get(k, 0.0) + E.get(k, 0.0) + A.get(k, 0.0)
    return m, att, float(cls.get('wr', 0.0)) + hr.get('wr', 0.0)


def assembly(data, ship, level, items):
    """The ship's own screen at a hull level with these items. items: list of (ItemType, level)."""
    hh, hs, ha, hw = ship.hull_stats(level)
    hp = shd = ar = evd = acu = 0.0
    res = [0.0, 0.0, 0.0]
    guns = []
    fx = {}                    # wafers: what they add in a fight (with the overload unless settings say it is off)
    over = data.settings.get('wafer_overload', True)
    for t, lv in items:
        for k, v in list(t.effects.items()) + (list(t.overload.items()) if over else []):
            fx[k] = fx.get(k, 0.0) + v
        st = t.stats(lv)
        if t.section == 'Weapons':
            guns.append((st['atk'] / st['cd'], st['atk'], st['acu'], st['sp'], t.gun, t.size))
            continue
        hp += st['hp']; shd += st['shd']; ar += st['armor']; evd += st['evd']
        r = st['res']; res[0] += r[0]; res[1] += r[1]; res[2] += r[2]
        if t.section == 'Units':
            acu += st['acu']
    m, att, flat = multipliers(data, ship, level)
    a = Assembly()
    a.m, a.att, a.flat, a.guns, a.fx = m, att, flat, guns, fx
    a.level = level
    a.HPb = hh + hp
    a.SHDb = hs + ship.chips.get('shd', 0.0) + shd
    a.ARb = ha + ar
    a.RESb = (hw + res[0], hw + res[1], hw + res[2])
    a.HP = a.HPb * m['hp']
    a.SHD = a.SHDb * m['shd']
    a.Armor = a.ARb * m['armor']
    a.RES = tuple(flat + x * (m['res'] + d) for x, d in zip(a.RESb, m['res_t']))
    b = ship.base or {}
    hr = data.hull_research(ship)
    # hull + research.json (research, talents, manuals ...) + flat enhancements (Radar Disruptor ...) + items
    a.EVD = b.get('evd', 0.0) + hr.get('evd', 0.0) + ship.enh.get('evd', 0.0) + evd
    a.ACU = b.get('acu', 0.0) + hr.get('acu', 0.0) + ship.enh.get('acu', 0.0) + acu
    a.dps = sum(g[0] * (1 + att[''] + att.get(g[4] or '', 0.0)) for g in guns)
    return a


def screen_bonus(data, fleet, pos):
    """Bonuses the in-fleet ship screen includes: the admiral's fleet bonus (effects marked screen) and the row bonus."""
    b = {}
    if not fleet:
        return b
    for e in data.effects:
        if e.screen and not e.conds and (e.owner_kind == 'all' or (e.owner_kind == 'fleet' and e.owner == fleet)):
            b[e.stat] = b.get(e.stat, 0.0) + e.value
    adm = data.admirals[fleet]
    row = pos_row(pos)
    lv = adm['row_levels'].get(row, 0)
    for k, v in adm['row_bonus_per_level'].get(row, {}).items():
        b[k] = b.get(k, 0.0) + v * lv
    return b


def screen(data, a, fleet=None, pos=None, bonus=None):
    """What the ship screen shows, in a fleet position (fleet bonus and row bonus included) or out of a fleet. bonus:
    those as a readout stamped them, in place of admirals.json's now."""
    b = screen_bonus(data, fleet, pos) if bonus is None else bonus
    mv = a.m['res'] + b.get('res_pct', 0.0)
    g = a.guns
    return {'DPS': sum(x[0] * (1 + a.att[''] + a.att.get(x[4] or '', 0.0) + b.get('attack', 0.0) + b.get('attack.' + (x[4] or ''), 0.0))
                       for x in g),
            'ACU': a.ACU + b.get('acu', 0.0) + (sum(x[2] for x in g) / len(g) if g else 0.0),
            'HP': a.HPb * (a.m['hp'] + b.get('hp_pct', 0.0)),
            'SHD': a.SHDb * (a.m['shd'] + b.get('shd_pct', 0.0)),
            'Armor': a.ARb * (a.m['armor'] + b.get('armor_pct', 0.0)),
            'EVD': a.EVD + b.get('evd', 0.0),
            'WR': tuple(a.flat + x * (mv + d) for x, d in zip(a.RESb, a.m['res_t']))}


def screen_text(v):
    """screen() values as the game writes them; WR as kinetic/laser/missile."""
    out = {k: shown(x) for k, x in v.items() if k != 'WR'}
    out['WR'] = '/'.join('%d' % math.floor(x + 1e-6) for x in v['WR'])
    return out


# ------------------------------------------------------------------------------------------------ opponent
def enemy_params(data, scenario=None, fleet=None):
    """Settings' opponent, overridden by the calibration, then by the scenario's row-share changes. A fleet with its own
    split (row_share_by_fleet, calibrate fits one for Fleet 1) gets that one."""
    e = dict(data.settings['enemy'])
    cal = data.calibration
    if cal:
        for k, v in cal.get('enemy', {}).items():
            e[k] = v
    e['row_share'] = scenario_rows((e.get('row_share_by_fleet') or {}).get(str(fleet)) or e['row_share'], scenario)
    if e.get('model') == 'fleets':                 # our guns meet its strong fleet and its others (calibrate fits both)
        e['targets'] = targets_of(e)
        e['target_mix'] = list(e.get('planner_mix') or [1.0, 0.0])
    return e


def scenario_rows(rs, scenario):
    """A split of the fire by row with a scenario's own row shares in place, the other rows scaled to the rest."""
    rs = dict(rs)
    ov = (scenario or {}).get('row_share')
    if ov:
        rest = 1.0 - sum(ov.values())
        others = sum(v for k, v in rs.items() if k not in ov)
        for k in rs:
            rs[k] = ov[k] if k in ov else rs[k] * rest / others
    return rs


def targets_of(e):
    """Opponent model "fleets": what our guns meet in its strong fleet and in its other fleets (evasion, armor and
    resistance of each; the rest as the opponent's)."""
    base = {k: v for k, v in e.items() if k not in ('targets', 'target_mix')}
    return [dict(base, **e['main_target']), dict(base, **e['other_target'])]


def our_strength(data):
    """Your strength (the game's number): settings.json enemy.our_strength, else the latest fight report's."""
    v = data.settings['enemy'].get('our_strength')
    if v:
        return float(v)
    reps = sorted((r for r in data.fights if r.get('our_strength')), key=lambda r: str(r.get('date', '')))
    return float(reps[-1]['our_strength']) if reps else 12e6


def battle_enemy(data, scenario=None):
    """The shared opponent of a planning fight: strength_ratio x your strength (a scenario can set its own ratio), with
    the fire and damage per million strength from the calibration (settings.json without one)."""
    e = enemy_params(data, scenario, None)
    ratio = float((scenario or {}).get('strength_ratio', e.get('strength_ratio', 1.1)))
    m = ratio * our_strength(data) / 1e6
    return {'dps': float(e['fire_per_m']) * m, 'pool': float(e['hp_per_m']) * m, 'pressure': e['fleet_pressure'],
            'strength': m * 1e6}


def ship_factors(data):
    """Calibrated per-ship factors, with a dead band: factors within +-25% (setting ship_factor_deadband) count as 1 and
    larger ones are pulled in by that much, so the search can't chase noise by moving items to a ship with a factor of 1.1."""
    cal = data.calibration
    if not cal or not data.settings.get('use_ship_factors', True):
        return {}
    band = math.log(1 + float(data.settings.get('ship_factor_deadband', 0.25)))
    out = {}
    for n, fx in cal.get('ship_factors', {}).items():
        o = {}
        for k in ('damage', 'focus'):
            l = math.log(max(fx.get(k, 1.0), 1e-6))
            o[k] = math.exp(math.copysign(max(0.0, abs(l) - band), l))
        out[n] = o
    return out


# ------------------------------------------------------------------------------------------------ fight
class FleetSim:
    """Compiled fleet: ships, their stats and the effects that can apply, for one opponent scenario."""

    def __init__(self, data, fleet, lineup, enemy, factors):
        """lineup: list of (ship name, position, Assembly)."""
        self.data, self.fleet, self.enemy = data, fleet, enemy
        # what our guns shoot at: one opponent, or (opponent model "fleets") its strong fleet and its other fleets, each
        # with its own evasion, armor and resistance; mix: the share of our fire on each, unless the battle sets it
        self.targets = enemy.get('targets') or [enemy]
        self.mix = list(enemy.get('target_mix') or [1.0 / len(self.targets)] * len(self.targets))
        self.names = [n for n, _, _ in lineup]
        self.pos = [p for _, p, _ in lineup]
        self.rows = [pos_row(p) for p in self.pos]
        self.asm = [a for _, _, a in lineup]
        self.cls = [data.ships[n].cls for n in self.names]
        n = len(lineup)
        idx = {nm: i for i, nm in enumerate(self.names)}
        self.dmg_f = [factors.get(nm, {}).get('damage', 1.0) for nm in self.names]
        # subweapon strikes: "a fixed X plus Y per ship level"; settings.json strike_per_level_counts false drops the
        # per-level part (your video of Argo's strikes shows it counts)
        self.strike_lv = bool(data.settings.get('strike_per_level_counts', True))
        self.focus = [factors.get(nm, {}).get('focus', 1.0) for nm in self.names]
        adm = data.admirals[fleet]
        init_counts = {c: self.cls.count(c) for c in CLASSES}
        init_counts['*'] = n
        # static sums and dynamic effects per ship
        self.static = [dict() for _ in range(n)]
        self.dyn = [[] for _ in range(n)]
        for i in range(n):
            row = self.rows[i]
            lv = adm['row_levels'].get(row, 0)
            for k, v in adm['row_bonus_per_level'].get(row, {}).items():
                add_stat(self.static[i], k, v * lv)
            for k, v in self.asm[i].fx.items():
                add_stat(self.static[i], k, v)
            for k, v in data.ships[self.names[i]].chips.items():     # chips: shield on the screen, the rest in a fight
                if k != 'shd':
                    add_stat(self.static[i], k, v)
        # two copies of the same hull give a buff for others once (two different hulls with the same skill stack):
        # one entry per hull and skill, the best copy's value. Passives last the whole fight (the user, Dec 2): a buff
        # for others stays on after its ship dies, and a class count (Tripled Firepower: 3 destroyers) is the fleet's
        # make-up at the start; only conditions that say "while" (a standing shield, the first 12 s) are re-checked.
        # settings.json passives_whole_fight false: buffs stop when their ship dies and class counts are of living ships.
        # live_class_counts (on unless false; PvE test of Dec 12: Tripled Firepower stopped when the third destroyer
        # died, though Kthaw'keth's death had not stopped it): a class count (count:DD==3) is of living ships even
        # with passives_whole_fight; ships>=9 and has:CL stay the make-up at the start.
        self.keep = bool(data.settings.get('passives_whole_fight', True))
        self.live_counts = not self.keep or bool(data.settings.get('live_class_counts', True))
        def skill_key(e):
            return (data.ships[e.owner].hull, e.note.split(':')[0].split(' (')[0].strip(), e.stat, e.target, tuple(e.conds))
        copies = {}
        for e in data.effects:
            if e.owner_kind == 'ship' and e.target != 'self' and e.owner in idx and not (e.flagship and self.pos[idx[e.owner]] != 'Flagship'):
                copies.setdefault(skill_key(e), []).append((idx[e.owner], e.value))
        for e in data.effects:
            if e.owner_kind == 'fleet' and e.owner != fleet:
                continue
            if e.owner_kind == 'ship':
                if e.owner not in idx:
                    continue
                o = idx[e.owner]
                if e.flagship and self.pos[o] != 'Flagship':
                    continue
                grp = copies.get(skill_key(e)) if e.target != 'self' else None
                if grp and len(grp) > 1:
                    if grp[0][0] != o:
                        continue                                   # counted with the first copy
                    o = tuple(x for x, _ in grp)
            else:
                o = -1
            targets = self._targets(e.target, o) if not isinstance(o, tuple) else sorted(set().union(*(self._targets(e.target, x) for x in o)))
            static_ok = True; dyn_conds = []
            for c in e.conds:
                if c[0] == 'has':                                  # fleet make-up at the start
                    if init_counts.get(c[1], 0) < 1:
                        static_ok = False
                elif c[0] == 'count' and (c[1] == '*' or not self.live_counts):   # number of ships (of a class) at the start
                    if not _cmp(init_counts.get(c[1], 0), c[2], c[3]):
                        static_ok = False
                else:                                              # own shield, time; class counts of living ships
                    dyn_conds.append(c)
            if not static_ok:
                continue
            for i in targets:
                if isinstance(o, tuple):
                    if self.keep and not dyn_conds:
                        add_stat(self.static[i], e.stat, max(v for _, v in grp))
                    else:
                        self.dyn[i].append((o, dyn_conds, e.stat, tuple(v for _, v in grp)))
                elif (o == -1 or o == i or self.keep) and not dyn_conds:
                    add_stat(self.static[i], e.stat, e.value)
                else:
                    self.dyn[i].append((o, dyn_conds, e.stat, e.value))
        # the times a condition such as time<12 changes at (Protection Force: the fight's first 12 s)
        self.marks = sorted({c[2] for d in self.dyn for _, conds, _, _ in d for c in conds if c[0] == 'time'})
        self.t = 0.0
        # max HP and shield, with the bonuses present at the start
        alive = [True] * n
        sums0 = [self._sums(i, alive, [True] * n, self._counts(alive)) for i in range(n)]
        self.hpmax = [a.HP + a.HPb * s.get('hp_pct', 0.0) for a, s in zip(self.asm, sums0)]
        self.shdmax = [max(0.0, a.SHD + a.SHDb * s.get('shd_pct', 0.0)) for a, s in zip(self.asm, sums0)]
        self.memo = {}                  # alive and shield flags -> what plan() works out from them (_state)

    def _targets(self, t, o):
        n = len(self.names)
        if t in ('fleet', 'all'):
            return list(range(n))
        if t == 'self':
            return [o] if o >= 0 else []
        out = set()
        for part in t.split('+'):
            if part == 'self':
                if o >= 0:
                    out.add(o)
            elif part.startswith('fleet:'):
                cl = part[6:].split('/')
                out.update(i for i in range(n) if self.cls[i] in cl)
        return sorted(out)

    def _counts(self, alive):
        c = {k: 0 for k in CLASSES}
        for i, a in enumerate(alive):
            if a:
                c[self.cls[i]] += 1
        c['*'] = sum(alive)
        return c

    def _sums(self, i, alive, shield, counts):
        s = dict(self.static[i])
        for o, conds, stat, v in self.dyn[i]:
            if isinstance(o, tuple):                   # copies of one hull: the best (living, unless keep) copy's value
                live = [x for x, a in zip(v, o) if alive[a] or self.keep]
                if not live:
                    continue
                v = max(live)
            elif o >= 0 and not alive[o] and not self.keep:
                continue
            ok = True
            for c in conds:
                if c[0] == 'shield':
                    if not shield[i]:
                        ok = False; break
                elif c[0] == 'time':
                    if (self.t >= c[2] - TIME_EPS) != (c[1] == '>='):
                        ok = False; break
                elif not _cmp(counts.get(c[1], 0), c[2], c[3]):
                    ok = False; break
            if ok:
                add_stat(s, stat, v)
        return s

    # ---------------------------------------------------------------- rates
    def _rates(self, i, s, need=None):
        """(shield damage/s, hull damage/s while shielded, hull damage/s unshielded) per unit of fire, and [output/s
        against each target] (0 for the targets `need` leaves out: an opponent fleet already destroyed)."""
        e = self.enemy; a = self.asm[i]
        rp = s.get('res_pct', 0.0)
        R = (a.RES[0] + a.RESb[0] * rp, a.RES[1] + a.RESb[1] * rp, a.RES[2] + a.RESb[2] * rp)
        armor = a.Armor + a.ARb * s.get('armor_pct', 0.0) + reflective(s, R)
        evd = (a.EVD + s.get('evd', 0.0)) * (1 + s.get('evd_pct', 0.0) + s.get('evd_pct_per_level', 0.0) * a.level)
        frm = sum(w * s.get('dmg_taken_from.' + c, 0.0) for c, w in e['fire_from_class'].items())
        k_all = (1 + s.get('dmg_taken', 0.0)) * (1 + frm)          # damage reductions multiply
        kh = max(0.05, k_all * (1 + s.get('dmg_taken_hp', 0.0)))
        ks = max(0.05, k_all * (1 + s.get('dmg_taken_shd', 0.0)))
        Ae = armor * (1 - e['armor_pen']); ar = Ae / (900 + Ae)
        sr = h1 = h2 = 0.0
        for t in TYPES:
            x = e['fire_mix'][t] * hit(e['accuracy'][t], evd)
            r = R[RES_I[t]]; sp = e['shield_pen'][t]
            sf = (1 - r / (900 + r)) * ks
            hf = (1 - ar) * (1 - r / (500 + r)) * kh
            sr += x * (1 - sp) * sf; h1 += x * sp * hf; h2 += x * hf
        fires = s.get('no_attack', 0.0) <= 0                # Protection Force: Dzta'madr holds its fire meanwhile
        return sr, h1, h2, [self._out(a, s, R, tg) * self.dmg_f[i] if fires and (need is None or need[k]) else 0.0
                            for k, tg in enumerate(self.targets)]

    def _out(self, a, s, R, e):
        """A ship's damage per second against the target e (its evasion, armor, resistance, unshielded share)."""
        u = e['unshielded_share']
        F = 1 + s.get('final_damage', 0.0)
        vs = sum(w * s.get('damage_vs.' + c, 0.0) for c, w in e['targets_class_mix'].items()) + u * s.get('damage_vs.unshielded', 0.0)
        dmg_base = 1 + s.get('damage', 0.0) + vs
        att_base = 1 + a.att[''] + s.get('attack', 0.0)
        acu = a.ACU + s.get('acu', 0.0)
        dts = s.get('damage_to_shield', 0.0)
        volley = s.get('volley', 0.0)
        out = 0.0
        for raw, atk, gacu, sp, t, z in a.guns:
            if t is None:
                continue
            A = att_base + a.att.get(t, 0.0) + s.get('attack.' + t, 0.0)
            D = dmg_base + s.get('damage.' + t, 0.0) + s.get('damage.' + z, 0.0) + (1 - u) * s.get('damage_vs.shielded.' + t, 0.0)
            h = hit(acu + gacu + s.get('acu.' + t, 0.0), e['evasion'])
            sp = min(1.0, sp + s.get('shield_pen', 0.0) + s.get('shield_pen.' + t, 0.0))   # skills add points to the gun's own
            m = self._mitig(e, sp, s.get('armor_pen', 0.0) + s.get('armor_pen.' + t, 0.0), s.get('res_pen', 0.0) + s.get('res_pen.' + t, 0.0),
                            s.get('damage_hp_shielded.' + t, 0.0), dts, u)
            out += ((raw + atk * volley) * h + raw * s.get('extra_hits.' + t, 0.0)) * A * D * F * m   # subweapon strikes never miss
        for t in ('mis', 'beam', 'kin'):
            st = s.get('strike.' + t, 0.0)
            if not st:
                continue
            # a fixed-damage subweapon strike after every N attacks of this weapon type (Troy's Missile Subcannon, Argo's
            # Laser Subcannon): guaranteed hit, no attack bonuses; damage bonuses count, final damage not (the game applies
            # final damage after the damage perks; your Oct 31 reports fit better without it)
            per_s = sum(g[0] / g[1] for g in a.guns if g[4] == t and g[1] > 0) / max(s.get('strike_every.' + t, 20.0), 1.0)
            dmg = st + (s.get('strike_per_level.' + t, 0.0) * a.level if self.strike_lv else 0.0)
            D = dmg_base + s.get('damage.' + t, 0.0)
            out += per_s * dmg * D * self._mitig(e, SUB_SP.get(t, 0.3), s.get('armor_pen', 0.0) + s.get('armor_pen.' + t, 0.0),
                                                      s.get('res_pen', 0.0) + s.get('res_pen.' + t, 0.0),
                                                      s.get('damage_hp_shielded.' + t, 0.0), dts, u)
        mc = s.get('mega_cannon', 0.0)
        if mc:
            D = dmg_base + s.get('damage.kin', 0.0)
            out += mc * R[0] * D * F * self._mitig(e, 0.325, s.get('armor_pen', 0.0) + s.get('armor_pen.kin', 0.0), 0.0, 0.0, dts, u)
        return out

    @staticmethod
    def _mitig(e, sp, ap, rp, hps, dts, u):
        Ae = e['armor'] * max(0.0, 1 - ap); Re = e['resistance'] * max(0.0, 1 - rp)
        hullf = (1 - Ae / (900 + Ae)) * (1 - Re / (500 + Re))
        shdf = 1 - Re / (900 + Re)
        return (1 - u) * (sp * hullf * (1 + hps) + (1 - sp) * shdf * (1 + dts)) + u * hullf

    # ---------------------------------------------------------------- run
    def start(self):
        n = len(self.names)
        self.hp = list(self.hpmax); self.shd = list(self.shdmax)
        self.alive = [True] * n; self.shield = [x > 0 for x in self.shd]
        self.life = [0.0] * n; self.dealt = [0.0] * n
        self.out_rate = 0.0; self.out_by = [0.0] * len(self.targets); self.taken = 0.0
        self.t = 0.0

    MEMO = 512          # states kept per fleet (a fight goes through about twice as many as the fleet has ships)

    def _state(self, need):
        """What plan() needs that changes only at this fleet's own events (a shield breaking, a ship dying): each ship's
        share of the fleet's fire (by row, by focus within a row) and its rates per unit of fire. Kept by the alive and
        shield flags (and the time marks passed), so the other fleets' events and the fire level changing don't work them
        out again (that was four fifths of the fight's time), nor does the next fight of the same fleet."""
        key = (tuple(self.alive), tuple(self.shield), need, sum(self.t >= m - TIME_EPS for m in self.marks))
        got = self.memo.get(key)
        if got is None:
            n, alive = len(self.names), self.alive
            rows = {}
            for i in range(n):
                if alive[i]:
                    rows.setdefault(self.rows[i], []).append(i)
            share = [0.0] * n
            eff = row_fire(self.enemy['row_share'], rows, (self.data.settings.get('enemy') or {}).get('empty_row_fire', 'spread'))
            for r, idx in rows.items():
                for i in idx:
                    share[i] = eff[r] / len(idx) * self.focus[i]
            ptot = sum(share) or 1.0
            counts = self._counts(alive)
            got = ([x / ptot for x in share],
                   [self._rates(i, self._sums(i, alive, self.shield, counts), need) if alive[i] else None for i in range(n)])
            if len(self.memo) >= self.MEMO:
                self.memo.clear()
            self.memo[key] = got
        return got

    def plan(self, fire, mix=None):
        """The rates now under `fire` (the opponent's fire on this fleet per second), our fire split over the targets
        by `mix` (default self.mix); returns the time to the next event (a shield breaking, a ship dying). out_rate: the
        fleet's damage per second until then; out_by: what it would deal per second with all its fire on each target."""
        n = len(self.names); alive = self.alive
        mix = mix or self.mix
        nt = len(self.targets)
        need = tuple(x > 0 for x in mix) if nt > 1 else None
        share, per = self._state(need)
        self.out_by = [0.0] * nt
        self.rate = [None] * n
        dt = 1e18; self.out_rate = 0.0
        for i in range(n):
            if not alive[i]:
                continue
            sr, h1, h2, outs = per[i]
            if nt == 1:
                out = outs[0]; self.out_by[0] += out
            else:
                out = 0.0
                for k in range(nt):
                    out += mix[k] * outs[k]; self.out_by[k] += outs[k]
            f = fire * share[i]
            if self.shield[i]:
                a, b = sr * f, h1 * f
                ti = min(self.shd[i] / a if a > 0 else 1e18, self.hp[i] / b if b > 0 else 1e18)
            else:
                a, b = 0.0, h2 * f
                ti = self.hp[i] / b if b > 0 else 1e18
            self.rate[i] = (a, b, out)
            self.out_rate += out
            dt = min(dt, ti)
        for m in self.marks:                        # a timed condition ends (or starts) there
            if self.t < m - TIME_EPS:
                return min(dt, m - self.t)
        return dt

    def advance(self, dt, t):
        """dt seconds at the planned rates, t the time after them. Returns the damage dealt meanwhile."""
        done = 0.0; self.taken_dt = 0.0
        for i in range(len(self.names)):
            if not self.alive[i]:
                continue
            a, b, out = self.rate[i]
            self.dealt[i] += out * dt; done += out * dt
            self.taken_dt += (a + b) * dt
            if self.shield[i]:
                self.shd[i] -= a * dt
                if self.shd[i] <= 1e-6 * max(1.0, self.shdmax[i]):
                    self.shd[i] = 0.0; self.shield[i] = False
            self.hp[i] -= b * dt
            if self.hp[i] <= 1e-6 * max(1.0, self.hpmax[i]):
                self.alive[i] = False; self.life[i] = t
        self.t = t
        return done

    def result(self, t):
        life = [t if a else l for a, l in zip(self.alive, self.life)]
        return {'damage': sum(self.dealt), 'ship_damage': list(self.dealt), 'life': life}

    def run(self, cap=600.0, pressure=1.0):
        """This fleet alone under constant fire (rank_ships and tests; the planner uses Battle)."""
        if not self.names:
            return {'damage': 0.0, 'ship_damage': [], 'life': []}
        self.start()
        t = 0.0
        fire = self.enemy['dps'] * pressure
        while t < cap and any(self.alive):
            dt = max(min(self.plan(fire), cap - t), 1e-6)
            t += dt
            self.advance(dt, t)
        return self.result(t)


class Battle:
    """All fleets against one shared opponent. Its fire, `dps` while at full strength, spreads over the living fleets in
    proportion to `pressure` (Fleet 1 = 1); a fleet that falls passes its share on. Every bit of damage our fleets deal
    wears down its `pool` (the damage it takes to destroy it) and its fire drops with it: times (what is left)^`shape`,
    so a shape below 1 keeps its fire up longer (our fire spread over its fleets kills few ships early, then the last
    ones fall fast). The fight ends when one
    side is gone or at the time cap. pool None: it never wears down (the planner's opponent: a fight you'd win would
    only share out a fixed amount of damage between your fleets, so a fleet is scored on what it deals before it falls)."""
    STEP = 3.0                  # the fire is re-set at least this often as the opponent wears down (pool None: no need)

    def __init__(self, sims, dps, pool, pressure, shape=1.0):
        self.sims, self.dps, self.pool, self.shape = sims, dps, pool, shape
        self.pressure = {int(k): float(v) for k, v in pressure.items()}

    def run(self, cap=600.0, record=None):
        """record: a list that gets (start, seconds, {fleet: damage it took}, [damage the opponent took]) per step."""
        sims = {f: s for f, s in self.sims.items() if s.names}
        for s in sims.values():
            s.start()
        pool = self.pool or 1.0
        left = pool; t = 0.0
        while t < cap and left > 1e-9 * pool:
            live = [f for f, s in sims.items() if any(s.alive)]
            if not live:
                break
            fire = self.dps * (left / pool) ** self.shape
            wt = sum(self.pressure.get(f, 1.0) for f in live)
            dt = min(self.STEP, cap - t) if self.pool else cap - t
            for f in live:
                dt = min(dt, sims[f].plan(fire * self.pressure.get(f, 1.0) / wt))
            out = sum(sims[f].out_rate for f in live)
            if self.pool and out > 0:
                dt = min(dt, left / out)
            dt = max(dt, 1e-6)
            t += dt
            done = sum(sims[f].advance(dt, t) for f in live)
            if record is not None:
                record.append((t - dt, dt, {f: sims[f].taken_dt for f in live}, [done]))
            if self.pool:
                left -= done
        res = {f: (s.result(t) if s.names else {'damage': 0.0, 'ship_damage': [], 'life': []}) for f, s in self.sims.items()}
        return res, {'end': t, 'enemy_left': max(0.0, left) / pool, 'won': left <= 1e-9 * pool}


class FleetsBattle:
    """All our fleets against the opponent's fleets (opponent model "fleets"): each of its fleets has its own fire
    (`fire`: at full strength), the damage it takes to destroy it (`pool`) and the target profile our guns meet in it
    (`target`: an index into the FleetSims' targets, 0 its strong fleet, 1 the others). Its fire drops as it wears
    down, times (what is left of that fleet)^`shape`, and stops when the fleet is destroyed. Our fire spreads over
    its living fleets in proportion to their pools^`spread` (0: evenly, so its weak fleets fall first; 1: by size).
    Its fire spreads over our living fleets by `pressure`, as in Battle."""
    STEP = 3.0

    def __init__(self, sims, foes, pressure, shape=1.0, spread=0.0):
        self.sims, self.foes, self.shape, self.spread = sims, foes, shape, spread
        self.pressure = {int(k): float(v) for k, v in pressure.items()}

    def run(self, cap=600.0, record=None):
        """As Battle.run; info also has 'foe_end' (when each of its fleets was destroyed, None if it wasn't), and the
        damage each of its fleets took and dealt ('foe_taken', 'foe_fire'); record steps get the damage per foe."""
        sims = {f: s for f, s in self.sims.items() if s.names}
        for s in sims.values():
            s.start()
        F = self.foes; nf = len(F)
        pools = [max(x['pool'], 1e-9) for x in F]
        left = list(pools); end = [None] * nf
        taken = [0.0] * nf; fired = [0.0] * nf
        total = sum(pools); t = 0.0
        nt = max(len(s.targets) for s in sims.values()) if sims else 1
        while t < cap:
            on = [k for k in range(nf) if left[k] > 1e-9 * pools[k]]
            live = [f for f, s in sims.items() if any(s.alive)]
            if not on or not live:
                break
            fk = [F[k]['fire'] * (left[k] / pools[k]) ** self.shape for k in on]
            fire = sum(fk)
            wk = [pools[k] ** self.spread for k in on]
            ws = sum(wk)
            alloc = [w / ws for w in wk]
            mix = [0.0] * nt
            for k, a in zip(on, alloc):
                mix[min(F[k]['target'], nt - 1)] += a
            wt = sum(self.pressure.get(f, 1.0) for f in live)
            dt = min(self.STEP, cap - t)
            for f in live:
                dt = min(dt, sims[f].plan(fire * self.pressure.get(f, 1.0) / wt, mix))
            out_by = [sum(sims[f].out_by[p] for f in live) for p in range(nt)]
            rate = [a * out_by[min(F[k]['target'], nt - 1)] for k, a in zip(on, alloc)]
            for k, r in zip(on, rate):
                if r > 0:
                    dt = min(dt, left[k] / r)
            dt = max(dt, 1e-6)
            t += dt
            for f in live:
                sims[f].advance(dt, t)
            got = []
            for j, k in enumerate(on):
                d = min(left[k], rate[j] * dt)
                left[k] -= d; taken[k] += d; fired[k] += fk[j] * dt
                got.append(d)
                if left[k] <= 1e-9 * pools[k]:
                    end[k] = t
            if record is not None:
                per = [0.0] * nf
                for k, d in zip(on, got):
                    per[k] = d
                record.append((t - dt, dt, {f: sims[f].taken_dt for f in live}, per))
        res = {f: (s.result(t) if s.names else {'damage': 0.0, 'ship_damage': [], 'life': []}) for f, s in self.sims.items()}
        lt = sum(max(0.0, x) for x in left)
        return res, {'end': t, 'enemy_left': lt / total, 'won': all(e is not None for e in end), 'foe_end': end,
                     'foe_taken': taken, 'foe_fire': fired}

def _cmp(a, op, b):
    return a == b if op == '==' else a >= b if op == '>=' else a <= b if op == '<=' else a > b if op == '>' else a < b


# ------------------------------------------------------------------------------------------------ evaluator with caching
class LRU(OrderedDict):
    """A dict that forgets its least recently used entries past `size` (rather than everything at once when full)."""
    def __init__(self, size):
        super().__init__()
        self.size = size

    def get(self, key, default=None):
        if key not in self:
            return default
        self.move_to_end(key)
        return self[key]

    def __setitem__(self, key, value):
        super().__setitem__(key, value)
        self.move_to_end(key)
        if len(self) > self.size:
            self.popitem(last=False)


class Evaluator:
    def __init__(self, data):
        self.data = data
        self.scen = data.settings['scenarios']
        tot = sum(s['weight'] for s in self.scen)
        self.wts = [s['weight'] / tot for s in self.scen]
        self.enemies = {}
        self.foes = [battle_enemy(data, sc) for sc in self.scen]
        self.factors = ship_factors(data)
        self.cap = float(data.settings.get('time_cap_s', 600))
        # the caches go by a number per line-up of one fleet: a key of every fleet's whole line-up took 50 KB
        self.ids, self.next_id = LRU(5000), 0
        self.asm_cache = LRU(20000)
        self.sim_cache = LRU(1000)          # compiled fleets, with the rates they have worked out (FleetSim.memo)
        self.fleet_cache = LRU(100000)      # line-up of every fleet -> {fleet: value}: one shared fight values them all
        self.calls = 0
        self.tokens = 0                     # each compiled fleet's number, for the replays' caches (duel.Planner)
        # settings.json planner_opponent "replays": the fights are the replays against the opponents with a loadout,
        # ship against ship (duel.Planner); "pool" (the default): the calibrated opponent below
        self.replay = None
        if data.settings.get('planner_opponent', 'pool') == 'replays':
            from .duel import Planner
            self.replay = Planner(data, self)
        # settings.json fleet_strength "own" (the default, with fleet_first): a fleet's value is its own strength, its
        # damage with every other fleet as data/ has it (the backdrop), so a change in one fleet moves no other fleet's
        # value; "shared": its damage in the fight of all the fleets as they are, where a stronger Fleet 2 lowers Fleet
        # 1's damage (it destroys ships Fleet 1 would have shot at) and a tankier Fleet 3 raises it (it draws fire)
        self.own_mode = own_strength(data.settings)
        self.backdrop = None
        self.items0 = list(data.items)      # the items as data/ has them, for the backdrop (strengths)
        self.strength_cache = LRU(100000)

    def clear(self):
        """Forget the compiled fleets and fights (after changing data, such as an admiral's levels)."""
        self.sim_cache.clear(); self.fleet_cache.clear(); self.strength_cache.clear()
        if self.replay:
            self.replay.clear()

    def anchor(self, state):
        """The state the next moves start from (Search.value): with the replays, a move that comes out clearly worse
        against the median opponent is measured from it instead of fought against every opponent."""
        if self.replay:
            self.replay.anchor(state)

    def lineup_id(self, state, f):
        """A number for fleet f's line-up (positions, levels, items): the same line-up, the same number while it is
        remembered; a line-up forgotten and seen again gets a new one, so a cache can only miss, never mix them up."""
        sig = state.lineup_sig(f)
        i = self.ids.get(sig)
        if i is None:
            i = self.ids[sig] = self.next_id
            self.next_id += 1
        return i

    def enemy(self, k, fleet):
        key = (k, fleet)
        if key not in self.enemies:
            self.enemies[key] = enemy_params(self.data, self.scen[k], fleet)
        return self.enemies[key]

    def asm(self, state, name):
        sig = (name, state.level[name], state.items_sig(name))
        a = self.asm_cache.get(sig)
        if a is None:
            ship = self.data.ships[name]
            a = assembly(self.data, ship, state.level[name], [(state.data.items[u].type, state.ilvl[u]) for u in state.on[name]])
            self.asm_cache[sig] = a
        return a

    def sim(self, state, k, f, lid=None):
        """Fleet f compiled for scenario k (reused while its line-up is the same: a fight resets it). lid: its
        lineup_id, if worked out already."""
        key = (k, f, self.lineup_id(state, f) if lid is None else lid)
        s = self.sim_cache.get(key)
        if s is None:
            lineup = [(n, p, self.asm(state, n)) for n, p in sorted(state.fleet(f), key=lambda x: x[1])]
            lineup = [x for x in lineup if self.data.ships[x[0]].ready]
            s = FleetSim(self.data, f, lineup, self.enemy(k, f), self.factors)
            self.tokens += 1
            s.token = ('ours', self.tokens)
            self.sim_cache[key] = s
        return s

    def fleets_in(self, k):
        """The fleets that take part in scenario k: its "fleets" (an event such as Heaven's Veil allows three), else all."""
        return sorted(int(f) for f in self.scen[k].get('fleets') or self.data.admirals)

    def battle(self, state, detail=False):
        """{fleet: value}: with own_mode each fleet's own strength (strengths()), else its damage in the shared fight
        (shared()). With detail always the shared fight's, with its details (shared())."""
        if self.own_mode and not detail:
            return self.strengths(state)
        return self.shared(state, detail)

    def frozen(self):
        """data/ as it was when this Evaluator was made, as a State: the backdrop of strengths() and each replay's
        yardstick (duel.Planner.base)."""
        if self.backdrop is None:
            # its own list of items, as they were when this Evaluator was made: upgrades tries and makes conversions by
            # replacing data.items[u] in place, which changed the backdrop with them while strength_cache kept values from
            # before, so a fleet's value depended on what had been valued earlier (Dec 13: lines 1-251 of the upgrades
            # list gave Fleet 1 +13.96% one line at a time, +14.38% all at once)
            import copy
            from .state import State
            frozen = copy.copy(self.data)
            frozen.items = list(self.items0)
            self.backdrop = State(frozen)
        return self.backdrop

    def strengths(self, state):
        """{fleet: its own strength}: its damage in the fight with every other fleet as data/ has it (own_value against
        the backdrop); a fleet as data/ has it scores what it does in data/'s own fight. One fight per fleet that differs
        from data/, remembered by its line-up."""
        self.frozen()
        fleets = sorted(self.data.admirals)
        out, bd = {}, None
        for f in fleets:
            lid = self.lineup_id(state, f)
            v = self.strength_cache.get((f, lid))
            if v is None:
                if lid == self.lineup_id(self.backdrop, f):
                    bd = bd or self.shared(self.backdrop)
                    v = bd[f]
                else:
                    v = self.own_value(state, f, self.backdrop)
                self.strength_cache[(f, lid)] = v
            out[f] = v
        return out

    def shared(self, state, detail=False):
        """{fleet: damage dealt}, averaged over the scenarios, from one fight of all fleets against the shared opponent;
        a fleet that sits a scenario out scores nothing in it. With detail also [(scenario, {fleet: (FleetSim, result)},
        battle info)] (only the fleets in that scenario). With the replays (duel.Planner) a scenario against each opponent."""
        if self.replay:
            return self.replay.battle(state, detail)
        fleets = sorted(self.data.admirals)
        ids = {f: self.lineup_id(state, f) for f in fleets}
        sig = tuple(ids[f] for f in fleets)
        hit = None if detail else self.fleet_cache.get(sig)
        if hit is not None:
            return hit
        self.calls += 1
        tot = {f: 0.0 for f in fleets}; det = []
        for k, w in enumerate(self.wts):
            sims = {f: self.sim(state, k, f, ids[f]) for f in self.fleets_in(k)}
            foe = self.foes[k]
            res, info = Battle(sims, foe['dps'], None, foe['pressure']).run(self.cap)
            for f in sims:
                tot[f] += w * res[f]['damage']
            if detail:
                det.append((self.scen[k]['name'], {f: (sims[f], res[f]) for f in sims}, info))
        if detail:
            return tot, det
        self.fleet_cache[sig] = tot
        return tot

    def own_value(self, state, f, ref):
        """Fleet f's damage in the shared fight with every other fleet as in ref: what f's own line-up is worth, apart
        from how long the other fleets soak fire for it (the planner's opponent never wears down, so Fleet 1 falls just
        after the others and its fleet_value counts mostly their lives)."""
        if self.replay:
            return self.replay.own_value(state, f, ref)
        tot = 0.0
        for k, w in enumerate(self.wts):
            fl = self.fleets_in(k)
            if f not in fl:
                continue
            sims = {g: self.sim(state if g == f else ref, k, g) for g in fl}
            foe = self.foes[k]
            res, _ = Battle(sims, foe['dps'], None, foe['pressure']).run(self.cap)
            tot += w * res[f]['damage']
        return tot

    def fleet_value(self, state, f, detail=False):
        """Fleet f's value (battle()); with detail (its damage in the shared fight, [(scenario, FleetSim, result)]) for
        the scenarios it takes part in."""
        if not detail:
            return self.battle(state)[f]
        tot, det = self.shared(state, detail=True)
        return tot[f], [(name, fl[f][0], fl[f][1]) for name, fl, _ in det if f in fl]
