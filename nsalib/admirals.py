"""Admiral upgrade planner: which skill or formation row level to buy next for each admiral, with that admiral's
Memory Expansion Packs.

Every candidate is one level of one skill (+1) or one formation row (+1). Its value is the gain of the admiral's own
fleet in the fight simulation; its price the memory it costs (admirals.json upgrade_costs: a skill by its level, a row
per formation slot it holds). Each pick is the best gain per memory pack, later picks see earlier ones, until the
admiral's packs run out. Nerve Implant Slots, Commanding Configurations, RC and coins are shared by all admirals and
only checked when you give them.
"""
import copy
from .data import parse_effects, all_effect_rows

SHARED = ('nerve', 'config', 'rc', 'coins')
LABEL = {'memory': 'memory', 'nerve': 'Nerve Implant Slots', 'config': 'Commanding Configurations', 'rc': 'RC', 'coins': 'coins'}


def skill_cost(costs, level):
    return costs['skill'].get(str(level))


def row_cost(costs, level, slots):
    c = costs['formation_per_slot'].get(str(level))
    return {k: v * slots for k, v in c.items()} if c else None


def skill_cap(costs, admiral_level):
    """Highest skill level the admiral's level allows (skill_needs_admiral_level)."""
    r = costs.get('skill_needs_admiral_level')
    if not r:
        return 99
    return (admiral_level - r.get('offset', 0)) // r['per_level']


def candidates(data, f):
    adm = data.admirals[f]
    costs = data.admirals_doc['upgrade_costs']
    top = min(skill_cap(costs, adm['level']), int(costs.get('skill_max', 10)))     # the game's highest levels (Dec 13)
    row_top = int(costs.get('formation_max', 20))
    out = []
    for name, e in (adm.get('skills') or {}).items():
        if name.startswith('_') or not isinstance(e, dict) or e.get('level') is None:
            continue
        L = int(e['level'])
        if L == 0 or L + 1 > top:
            continue
        c = skill_cost(costs, L)
        if c:
            out.append(('skill', name, L, c))
    for row, lst in adm['slots'].items():
        L = int(adm['row_levels'].get(row, 0))
        if L >= row_top:
            continue
        c = row_cost(costs, L, len(lst))
        if c:
            out.append(('row', row, L, c))
    return out


def _set(data, f, c, level):
    adm = data.admirals[f]
    if c[0] == 'skill':
        adm['skills'][c[1]]['level'] = level
    else:
        adm['row_levels'][c[1]] = level
    data.effects = parse_effects(all_effect_rows(data.effect_rows, data.admirals, data.ships.values()), set(data.ships))


def plan(data, ev, state, budgets, shared=None, log=None):
    """budgets: {fleet: memory packs}. shared: optional {'nerve': n, 'config': n, 'rc': n, 'coins': n}.
    Returns {fleet: [pick, ...]}; data.admirals is left as it was."""
    saved = copy.deepcopy(data.admirals)
    left = dict(shared or {})
    out = {}
    try:
        for f in sorted(budgets):
            mem = budgets[f]
            picks = []
            ev.clear()
            base = ev.fleet_value(state, f)
            while True:
                best = None
                for c in candidates(data, f):
                    cost = c[3]
                    if cost['memory'] > mem or any(cost.get(k, 0) > left[k] for k in left):
                        continue
                    _set(data, f, c, c[2] + 1)
                    ev.clear()
                    v = ev.fleet_value(state, f)
                    _set(data, f, c, c[2])
                    g = v / base - 1
                    if g <= 1e-9:
                        continue
                    ratio = g / cost['memory']
                    if best is None or ratio > best[0]:
                        best = (ratio, c, v, g)
                if best is None:
                    break
                _, c, v, g = best
                _set(data, f, c, c[2] + 1)
                mem -= c[3]['memory']
                for k in left:
                    left[k] -= c[3].get(k, 0)
                picks.append({'kind': c[0], 'name': c[1], 'from': c[2], 'to': c[2] + 1, 'cost': dict(c[3]), 'gain': g,
                              'memory_left': mem})
                base = v
                if log:
                    log('  %s' % line(data.admirals[f]['admiral'], picks[-1]))
            out[f] = picks
    finally:
        for f, adm in saved.items():            # in place: data.admirals_doc holds the same dicts
            data.admirals[f].clear()
            data.admirals[f].update(adm)
        data.effects = parse_effects(all_effect_rows(data.effect_rows, data.admirals, data.ships.values()), set(data.ships))
        ev.clear()
    return out


def line(admiral, p):
    what = '%s %s %d → %d' % (p['name'], 'skill' if p['kind'] == 'skill' else 'row', p['from'], p['to'])
    cost = ', '.join('%s %s' % (format(round(v), ','), LABEL[k]) for k, v in p['cost'].items() if v)
    return '%s: %s: fleet %+.2f%% (%s)' % (admiral, what, p['gain'] * 100, cost)


def merge(picks):
    """Consecutive levels of the same skill or row become one line."""
    out = []
    for p in picks:
        q = out[-1] if out else None
        if q and q['kind'] == p['kind'] and q['name'] == p['name'] and q['to'] == p['from']:
            q['to'] = p['to']; q['gain'] = (1 + q['gain']) * (1 + p['gain']) - 1; q['memory_left'] = p['memory_left']
            for k, v in p['cost'].items():
                q['cost'][k] = q['cost'].get(k, 0) + v
        else:
            out.append({k: (dict(v) if isinstance(v, dict) else v) for k, v in p.items()})
    return out
