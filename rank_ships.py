#!/usr/bin/env python3
"""Ranks the configuration-reference ships of data/reference_ships.json (all at Lv80, items Lv20) in two roles, as a
tank in the front row and as a damage dealer in the main or rear row, plus what each is worth as flagship.

Each ship goes into a standard fleet at the same level and fights the opponent of data/calibration.json the way
nsalib/model.py fights (fire shared by row and handed to the other rows when one is wiped out, shields first, skills
stop when their ship dies, the three scenarios of settings.json). Its value in a role is the fleet's extra damage with it
in that row against the slot left empty: a tank earns it by keeping the others alive, a damage dealer by its own damage,
and both by their fleet skills. Soak is the opponent's raw damage the ship takes before it dies.

    python rank_ships.py            writes out/ship_tables.md and out/ship_ranks.json, and prints the tables

out/ship_ranks.json gives each hull its standing (its best role of tank, damage dealer and flagship, against the best
ship in that role, 0 to 1);
`nsa.py upgrades` favours the hulls that stand high (settings.json upgrades.rank_favor).
"""
import json, os, statistics, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from nsalib.data import read_json
from nsalib.model import hit

settings = read_json(os.path.join(HERE, 'data', 'settings.json'))
cal_path = os.path.join(HERE, 'data', 'calibration.json')
cal = read_json(cal_path) if os.path.exists(cal_path) else {'enemy': {}}
E = dict(settings['enemy'])
E.update({k: v for k, v in cal['enemy'].items() if k in ('dps', 'evasion', 'armor', 'resistance', 'unshielded_share', 'fire_mix')})
if cal['enemy'].get('model') == 'fleets':     # most of a fight is against the opponent's strong fleet
    E.update(cal['enemy']['main_target'])
U = E['unshielded_share']; CMIX = E['targets_class_mix']; FROM = E['fire_from_class']
TYPES = ('beam', 'kin', 'mis'); RES_I = {'kin': 0, 'beam': 1, 'mis': 2}
SUB_SP = {'mis': .5, 'beam': .15, 'kin': .3}
FIGHT_S = 110.0                       # Fleet 1 lasted 90-129 s in the reports: the length a 12 s opening counts against
GUN = {  # the reference items at Lv20: atk, cd, acu, sp
    ('mis', 'L'): (13870, 6, 4500, .55), ('mis', 'M'): (8320, 6, 4500, .55), ('mis', 'S'): (2770, 6, 4500, .55),
    ('beam', 'L'): (5150, 3, 6500, .20), ('beam', 'M'): (3090, 3, 6500, .20), ('beam', 'S'): (1290, 4, 7000, .20),
    ('kin', 'L'): (3530, 1, 2500, .35), ('kin', 'M'): (2110, 1, 2500, .35), ('kin', 'S'): (1680, 2, 2000, .35)}
OWN_GUN = {'Grim Eclipse': {('mis', 'L'): (9420, 5, 4000, .50)}, 'Spectral Aether': {('kin', 'L'): (8220, 3, 2500, .30)}}

# the standard fleet (your hulls at reference level); the candidate fills the open slot of its role
BASE = [('Crescent', 'Front'), ('Sceptrum', 'Front'), ('Argo', 'Main'), ('Troy', 'Main'),
        ('Mechanical', 'Rear'), ('Yz', 'Rear'), ('Athena', 'Rear'), ('Undead Zeus', 'Flagship')]
ROLES = {'tank': [('Front', {})], 'damage': [('Rear', {'Athena': 'Front'}), ('Main', {'Troy': 'Front'})]}
FILLER = {'BB': 'Tigris', 'CL': 'Nebula', 'DD': 'Pyxis', 'DN': 'Lura', 'FF': 'Desolate Nesoi', 'Flagship': 'Musca Borealis'}

SHIPS = read_json(os.path.join(HERE, 'data', 'reference_ships.json'))['ships']
OWNED = {r.get('hull') or r['name'] for r in read_json(os.path.join(HERE, 'data', 'ships.json'))['ships'] if not r.get('destroyed')}
for _s in SHIPS:                        # owned: a copy of the hull in ships.json that isn't destroyed (not the file's flag)
    _s['owned'] = _s['name'] in OWNED
for _s in SHIPS:            # your hulls as they'd be with Lv20 score-125 items, like the newer ships' references
    _s.update({k: v for k, v in _s.get('items125', {}).items() if not k.startswith('_')})
BY = {s['name']: s for s in SHIPS}


def classes(t):
    return list(CMIX) if t == 'all' else t.split('/')


def mitig(sp, ap, rp, hps=0.0, dts=0.0):
    Ae = E['armor'] * max(0.0, 1 - ap); Re = E['resistance'] * max(0.0, 1 - rp)
    hullf = (1 - Ae / (900 + Ae)) * (1 - Re / (500 + Re)); shdf = 1 - Re / (900 + Re)
    return (1 - U) * (sp * hullf * (1 + hps) + (1 - sp) * shdf * (1 + dts)) + U * hullf


def output(s, b):
    """Damage per second to the opponent: the guns (screen DPS split by the reference items), subweapon strikes,
    Mega Cannon and Missile Circulator."""
    g = []
    for n, t, z in s['guns']:
        atk, cd, acu, sp = GUN[(t, z)] if s.get('items125') else OWN_GUN.get(s['name'], {}).get((t, z), GUN[(t, z)])
        g += [(atk / cd, cd, acu, sp, t, z)] * n
    raw_tot = sum(x[0] for x in g)
    ship_acu = s['acu'] - sum(x[2] for x in g) / len(g)       # the screen adds the guns' average accuracy
    cdm = b.get('cd_mult', 1.0)
    vs = sum(w * b.get('damage_vs.' + c, 0.0) for c, w in CMIX.items()) + U * b.get('damage_vs.unshielded', 0.0)
    F = 1 + b.get('final_damage', 0.0)
    pen = lambda t: (b.get('armor_pen', 0.0) + b.get('armor_pen.' + t, 0.0), b.get('res_pen', 0.0) + b.get('res_pen.' + t, 0.0))
    out = 0.0
    for raw, cd, gacu, sp, t, z in g:
        dps = s['dps'] * raw / raw_tot * cdm
        D = 1 + b.get('damage', 0.0) + b.get('damage.' + t, 0.0) + b.get('damage.' + z, 0.0) + vs
        h = hit(ship_acu + gacu + b.get('acu', 0.0) + b.get('acu.' + t, 0.0), E['evasion'])
        m = mitig(min(1.0, sp + b.get('sp', 0.0)), *pen(t), b.get('damage_hp_shielded', 0.0) if t == 'mis' else 0.0,
                  b.get('damage_to_shield', 0.0))
        out += (dps + dps * cd * b.get('volley', 0.0)) * h * D * F * m
    if s.get('strike'):                      # never misses, damage bonuses count, final damage doesn't (as in model.py)
        t, dmg, every = s['strike']
        per_s = sum(1 / x[1] for x in g if x[4] == t) * cdm / every
        D = 1 + b.get('damage', 0.0) + b.get('damage.' + t, 0.0) + vs
        out += per_s * dmg * D * mitig(SUB_SP[t], *pen(t), b.get('damage_hp_shielded', 0.0) if t == 'mis' else 0.0)
    if b.get('mega_cannon'):
        R = s['wr'][0] * (1 + b.get('res_pct', 0.0))
        out += b['mega_cannon'] * R * (1 + b.get('damage', 0.0) + b.get('damage.kin', 0.0) + vs) * F * mitig(.325, *pen('kin'))
    if s.get('circulator'):
        per_armor, every = s['circulator']
        A = s['armor'] * (1 + b.get('armor_pct', 0.0))
        out += per_armor * A / every * (1 + b.get('damage', 0.0) + b.get('damage.mis', 0.0) + vs) * F * mitig(.5, *pen('mis'))
    return out


def defence(s, b):
    """(shield damage, hull damage while shielded, hull damage unshielded) per unit of the opponent's fire."""
    armor = s['armor'] * (1 + b.get('armor_pct', 0.0))
    res = [r * (1 + b.get('res_pct', 0.0)) for r in s['wr']]
    evd = (s['evd'] + b.get('evd', 0.0)) * (1 + b.get('evd_pct', 0.0))
    k_all = b.get('dmg_taken', 0.0) + b.get('dmg_taken_from.CLBB', 0.0) * (FROM['CL'] + FROM['BB'])
    kh = max(.05, 1 + k_all + b.get('dmg_taken_hp', 0.0)); ks = max(.05, 1 + k_all + b.get('dmg_taken_shd', 0.0))
    Ae = armor * (1 - E['armor_pen']); ar = Ae / (900 + Ae)
    sr = h1 = h2 = 0.0
    for t in TYPES:
        x = E['fire_mix'][t] * hit(E['accuracy'][t], evd)
        r = res[RES_I[t]]; sp = E['shield_pen'][t]
        sf = (1 - r / (900 + r)) * ks; hf = (1 - ar) * (1 - r / (500 + r)) * kh
        sr += x * (1 - sp) * sf; h1 += x * sp * hf; h2 += x * hf
    return sr, h1, h2


def soak(s, b):
    """Raw damage of the opponent the ship takes before it dies."""
    sr, h1, h2 = defence(s, b)
    shd = s['shd'] * (1 + b.get('shd_pct', 0.0))
    ts = shd / sr
    return s['hp'] / h1 if h1 * ts >= s['hp'] else ts + (s['hp'] - h1 * ts) / h2


def buffs(i, line, alive, t):
    s = line[i][0]
    b = dict(s.get('own', {}))
    seen = set()
    for j, (o, row) in enumerate(line):
        if not alive[j] or o['name'] in seen:
            continue
        seen.add(o['name'])
        for stat, v, tgt, _ in o.get('fleet', []):
            if stat == 'opening_shield':
                if t < 12:
                    b['dmg_taken'] = b.get('dmg_taken', 0.0) - v
            elif s['class'] in classes(tgt):
                b[stat] = b.get(stat, 0.0) + v
        if row == 'Flagship':
            for stat, v in o.get('flagship', {}).items():
                if stat == 'final_damage.DN':
                    if s['class'] == 'DN':
                        b['final_damage'] = b.get('final_damage', 0.0) + v
                else:
                    b[stat] = b.get(stat, 0.0) + v
    for stat, v in s.get('_carried', {}).items():
        b[stat] = b.get(stat, 0.0) + v
    return b


def fight(line, row_share, cap=600.0):
    n = len(line)
    hp = [s['hp'] for s, _ in line]
    shd = [s['shd'] * (1 + s.get('own', {}).get('shd_pct', 0.0)) for s, _ in line]
    alive = [True] * n; shield = [x > 0 for x in shd]; dealt = 0.0; t = 0.0
    while t < cap and any(alive):
        rows = {}
        for i in range(n):
            if alive[i]:
                rows.setdefault(line[i][1], []).append(i)
        share = [0.0] * n
        for r, idx in rows.items():
            for i in idx:
                share[i] = row_share[r] / len(idx)
        tot = sum(share)
        dt = cap - t if t >= 12 else 12 - t
        rate = [None] * n
        for i in range(n):
            if not alive[i]:
                continue
            s = line[i][0]; b = buffs(i, line, alive, t)
            sr, h1, h2 = defence(s, b)
            out = 0.0 if t < s.get('own', {}).get('idle_s', 0) else output(s, b)
            f = E['dps'] * share[i] / tot
            if shield[i]:
                a, c = sr * f, h1 * f
                ti = min(shd[i] / a if a > 0 else 1e18, hp[i] / c if c > 0 else 1e18)
            else:
                a, c = 0.0, h2 * f
                ti = hp[i] / c if c > 0 else 1e18
            rate[i] = (a, c, out); dt = min(dt, ti)
        dt = max(dt, 1e-6); t += dt
        for i in range(n):
            if not alive[i]:
                continue
            a, c, out = rate[i]
            dealt += out * dt
            if shield[i]:
                shd[i] -= a * dt
                if shd[i] <= 1e-6 * max(1.0, line[i][0]['shd']):
                    shd[i] = 0.0; shield[i] = False
            hp[i] -= c * dt
            if hp[i] <= 1e-6 * line[i][0]['hp']:
                alive[i] = False
    return dealt


def value(line):
    tot = 0.0
    for sc in settings['scenarios']:
        rs = dict(E['row_share']); rs.update(sc.get('row_share', {}))
        tot += sc['weight'] * fight(line, rs)
    return tot


def base_without(x, moves, flag=None):
    """The standard fleet with x's own copy replaced by a filler of its class, rows moved as the role needs."""
    out = []
    for n, row in BASE:
        row = moves.get(n, row)
        if n == x['name']:
            n = FILLER['Flagship' if row == 'Flagship' else x['class']]
        if flag and row == 'Flagship':
            continue
        out.append((BY[n], row))
    return out


def with_ship(x, row):
    """x in `row`, and its carried ships (a mothership's bays) beside it."""
    line = [(x, row)]
    for n in x.get('carries', {}).get('ships', []):
        c = dict(BY[n], flagship={}); c['_carried'] = x['carries'].get('bonus', {})
        line.append((c, row))
    return line


def role_value(x, role):
    best = (0.0, None)
    for row, moves in ROLES[role]:
        b = base_without(x, moves)
        g = value(b + with_ship(x, row)) - value(b)
        best = max(best, (g, row), key=lambda z: z[0])
    return best


def variant(x, change):
    y = json.loads(json.dumps(x))
    for k, v in change.items():
        if k == 'own':
            y['own'].update(v)
        else:
            y[k] = v
    return y


def md_table(head, rows, right=()):
    """A markdown table with every column padded to one width; columns in `right` are right-aligned."""
    cells = [list(map(str, head))] + [[str(c) for c in r] for r in rows]
    w = [max(len(r[i]) for r in cells) for i in range(len(head))]
    pad = lambda r: '| ' + ' | '.join(c.rjust(w[i]) if i in right else c.ljust(w[i]) for i, c in enumerate(r)) + ' |'
    rule = '| ' + ' | '.join('-' * (w[i] - 1) + ':' if i in right else '-' * w[i] for i in range(len(head))) + ' |'
    return [pad(cells[0]), rule] + [pad(r) for r in cells[1:]]


def main():
    rows = []
    for x in SHIPS:
        b = buffs(0, [(x, 'Front')], [True], 99.0)
        r = {'s': x, 'soak': soak(x, b), 'own': output(x, b)}
        r['tank'], _ = role_value(x, 'tank')
        r['damage'], r['row'] = role_value(x, 'damage')
        if x.get('if_not_met'):
            y = variant(x, x['if_not_met'])
            r['tank_off'], r['damage_off'] = role_value(y, 'tank')[0], role_value(y, 'damage')[0]
        if x.get('carries'):
            y = variant(x, {'carries': {}})
            r['tank_alone'], r['damage_alone'] = role_value(y, 'tank')[0], role_value(y, 'damage')[0]
        # flagship: x leads the standard fleet (Zeus out), its skill on against no flagship skill
        b = base_without(x, {}, flag=True)
        line = b + with_ship(x, 'Flagship')
        on = value(line)
        off = value([(dict(s, flagship={}) if r_ == 'Flagship' else s, r_) for s, r_ in line])
        r['flag'] = on / off - 1
        rows.append(r)
        print('.', end='', flush=True)
    print()
    # the best in each role; a mothership counts without its carried ships (that value rests on an assumption)
    top = {k: max(r.get(k + '_alone', r[k]) for r in rows) for k in ('tank', 'damage', 'soak')}

    def grade(v, best):
        f = v / best
        return 'A' if f >= .7 else 'B' if f >= .5 else 'C' if f >= .3 else 'D'

    M = lambda v: '%.1fM' % (v / 1e6)
    L = ['# Ship tables', '', 'Made by `python rank_ships.py` from data/reference_ships.json: every ship at Lv80, items Lv20, '
         'in a standard fleet (%s) against the opponent of data/calibration.json. Your hulls carry Lv20 score-125 items '
         'and so do the newer ships (items125 in reference_ships.json: their reference items with every non-125 piece swapped for its '
         '125 counterpart).' % ', '.join('%s %s' % (n, r) for n, r in BASE), '',
         'Tank: extra fleet damage with the ship in the front row (it keeps the others alive while it holds). Damage: the same '
         'in the main or rear row. Soak: the opponent\'s raw damage the ship takes before it dies. Grades: A at 70% or more of '
         'the best in that column, B 50%, C 30%, D below. Leadership: the reference screen\'s figure (about 2x your hulls\' now).', '']
    for title, key in (('Tanks (front row)', 'tank'), ('Damage dealers (main or rear row)', 'damage')):
        body = []
        for k, r in enumerate(sorted(rows, key=lambda r: -r[key]), 1):
            s = r['s']; note = []
            if key + '_off' in r:
                note.append('condition not met: %s' % M(r[key + '_off']))
            if key + '_alone' in r:
                note.append('without carried ships: %s' % M(r[key + '_alone']))
            body.append([k, s['name'], s['class'], 'yes' if s['owned'] else '', M(r[key]), grade(r[key], top[key]),
                         '%.2f' % (r[key] / 1e6 / s['leadership'] * 100), M(r['soak']), s['leadership'], '; '.join(note)])
        L += ['## ' + title, ''] + md_table(['#', 'Ship', 'Class', 'Owned', 'Value', 'Grade', 'Per 100 lead', 'Soak', 'Lead', 'Note'],
                                            body, right=(0, 4, 6, 7, 8)) + ['']
    L += ['## As flagship', '', 'The fleet\'s gain from the ship\'s flagship skill when it leads the standard fleet.', '']
    L += md_table(['Ship', 'Owned', 'Flagship skill', 'Note'],
                  [[r['s']['name'], 'yes' if r['s']['owned'] else '', '%+.1f%%' % (r['flag'] * 100), r['s'].get('flagship_note', '')]
                   for r in sorted(rows, key=lambda r: -r['flag'])], right=(2,))
    L += ['', '## Conditions', '']
    L += ['- %s: %s' % (s['name'], s['condition']) for s in SHIPS if s.get('condition')]
    os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
    top_flag = max(r['flag'] for r in rows)
    ranks = {}
    for r in rows:
        roles = {k: min(1.0, r[k] / top[k]) for k in ('tank', 'damage')}
        roles['flagship'] = r['flag'] / top_flag
        role = max(roles, key=roles.get)
        ranks[r['s'].get('hull', r['s']['name'])] = {'standing': round(roles[role], 4), 'role': role,
                                                     **{k: round(v, 4) for k, v in roles.items()}}
    with open(os.path.join(HERE, 'out', 'ship_ranks.json'), 'w', encoding='utf-8') as f:
        json.dump({'_note': 'Written by rank_ships.py: per hull, its value as tank, damage dealer and flagship against the '
                   'best ship in that role (0 to 1); standing is the best of the three. nsa.py upgrades reads it.',
                   'hulls': ranks}, f, indent=1, ensure_ascii=False)
    path = os.path.join(HERE, 'out', 'ship_tables.md')
    open(path, 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    print('\n'.join(L))


if __name__ == '__main__':
    main()
