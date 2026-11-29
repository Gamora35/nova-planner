"""Research order: which research level to do next for the most fleet gain.

Every entry of research.json's Research part with a "level", a "max_level" and a "step" (what each further level
adds, as the game shows it: 1.5 for +1.5%) is a candidate for one level. Its value is the fleet-weighted gain the fight
simulation gives for it (each fleet's gain as a share of its value now, weighted as nsalib.data.fleet_weights: Fleet 1
first with settings.json fleet_first, else fleet_weights). The best one is
taken, the levels change and the rest are valued again, so the list follows diminishing returns. "requires":
{"Other research": 10} holds a research back until the other one has that level; "lab_limit": 30 stops it there (the
level your research lab allows now). Research costs and times are not in the data: the order is by gain per level.
Leadership (Commanding Link) changes which ships fit, not a fight, so it is listed apart. The fleets stay as they are.
"""
import copy
from .data import DataError, read_json, fleet_weights
from .model import Evaluator

EPS = 1e-9


def candidates(doc):
    """The Research part's entries with a step: [{name, entry (in doc), stat, step, level, top, requires}]."""
    part = next((v for k, v in doc.items() if k.lower() == 'research'), None) or {}
    found = []
    def walk(d, where):
        for name, e in d.items():
            if name.startswith('_') or not isinstance(e, dict):
                continue
            if 'step' not in e:
                if all(isinstance(v, dict) for k, v in e.items() if not k.startswith('_')):
                    walk(e, where + ', ' + name)          # a group
                continue
            w = '%s, %s' % (where, name)
            stats = [k for k in e if not k.startswith('_') and k.lower() not in RESERVED]
            if len(stats) != 1:
                raise DataError('%s: "step" needs exactly one stat in the entry (it has %s)' % (w, ', '.join(stats) or 'none'))
            if not isinstance(e['step'], (int, float)) or e.get('level') is None or e.get('max_level') is None:
                raise DataError('%s: "step" (a number) needs a "level" and a "max_level"' % w)
            top = int(e['max_level'])
            if e.get('lab_limit') is not None:
                top = min(top, int(e['lab_limit']))
            found.append({'name': name, 'entry': e, 'stat': stats[0], 'step': float(e['step']), 'level': int(e['level']),
                          'top': top, 'max': int(e['max_level']), 'requires': e.get('requires') or {}, 'where': w})
    walk(part, 'research.json, Research')
    names = {c['name'] for c in found}
    for c in found:
        bad = [n for n in c['requires'] if n not in names]
        if bad:
            raise DataError('%s: "requires" names %s: not a Research entry with a step' % (c['where'], ', '.join(map(repr, bad))))
    return found


RESERVED = {'level', 'max_level', 'step', 'requires', 'lab_limit', 'applies_to', 'ships', 'in', 'enabled', 'target',
            'condition', 'per_level', 'by_level'}


def plan(d, st, steps=None, log=None):
    """The research levels in their best order. Returns (picks, now, apart): picks [{name, stat, frm, to, value_from,
    value_to, gains {fleet: share}, weighted}], one per level; now: each candidate's next level valued on today's
    research; apart: [(name, why)] for those not ranked."""
    doc = copy.deepcopy(read_json(d.research_path))
    cands = candidates(doc)
    W = fleet_weights(d.settings, sorted(d.admirals))
    wsum = sum(W.values())

    def values():
        d.set_research(doc)
        ev = Evaluator(d)
        return {f: ev.fleet_value(st, f) for f in W}

    base = {f: max(v, EPS) for f, v in values().items()}
    cur = dict(base)

    def trial(c):
        c['entry'][c['stat']] += c['step']; c['entry']['level'] += 1
        v = values()
        c['entry'][c['stat']] -= c['step']; c['entry']['level'] -= 1
        g = {f: (v[f] - cur[f]) / base[f] for f in W}
        return v, g, sum(W[f] * g[f] for f in W) / wsum

    apart = [(c['name'], 'leadership: it changes which ships fit, not a fight (run optimize after levelling it)')
             for c in cands if c['stat'].lower() == 'leadership']
    by_name = {c['name']: c for c in cands}                 # a research can require Commanding Link too
    cands = [c for c in cands if c['stat'].lower() != 'leadership']
    def open_(c):
        return c['entry']['level'] < c['top'] and all(
            by_name[n]['entry']['level'] >= int(lv) for n, lv in c['requires'].items())

    now = []
    for c in cands:
        if open_(c):
            _, g, w = trial(c)
            now.append({'name': c['name'], 'stat': c['stat'], 'step': c['step'], 'level': c['level'], 'gains': g, 'weighted': w})
    now.sort(key=lambda x: -x['weighted'])

    picks, cut = [], False
    while True:
        if steps is not None and len(picks) >= steps:
            cut = True                                  # --steps: the rest isn't "no gain"
            break
        best = None
        for c in cands:
            if open_(c):
                v, g, w = trial(c)
                if best is None or w > best[3]:
                    best = (c, v, g, w)
        if best is None or best[3] <= EPS:
            break
        c, v, g, w = best
        frm = c['entry'][c['stat']]
        c['entry'][c['stat']] = round(frm + c['step'], 6); c['entry']['level'] += 1
        cur = v
        picks.append({'name': c['name'], 'stat': c['stat'], 'frm': c['entry']['level'] - 1, 'to': c['entry']['level'],
                      'value_from': frm, 'value_to': c['entry'][c['stat']], 'gains': g, 'weighted': w,
                      'total': sum(W[f] * (cur[f] / base[f] - 1) for f in W) / wsum,
                      'fleet_total': {f: cur[f] / base[f] - 1 for f in W}})
        if log and len(picks) % 50 == 0:
            log('  %d levels...' % len(picks))
    for c in cands:
        lv = c['entry']['level']
        if lv >= c['max']:
            why = 'at its max level %d' % c['max'] if lv == c['level'] else None
        elif lv >= c['top']:
            why = 'stops at lab_limit %d' % c['top']
        elif cut:
            why = None
        elif not open_(c):
            why = 'needs ' + ', '.join('%s %s' % (n, l) for n, l in c['requires'].items())
        else:
            why = 'no gain for the fleets after level %d' % lv
        if why:
            apart.append((c['name'], why))
    d.set_research(read_json(d.research_path))
    return picks, now, apart


def merge(picks):
    """Levels of one research in a row as one line: [(first pick, last pick, count)]."""
    out = []
    for p in picks:
        if out and out[-1][1]['name'] == p['name'] and out[-1][1]['to'] == p['frm']:
            a, _, n = out[-1]
            out[-1] = (a, p, n + 1)
        else:
            out.append((p, p, 1))
    return out


def stat_text(stat, a, b=None):
    """'laser attack +7.5%' or, with b, 'laser attack +7.5% → +13.5%'; 'accuracy +240 → +400'."""
    pct = stat.rstrip().endswith('%')
    name = stat.rstrip(' %') if pct else stat
    f = lambda x: '%+g%s' % (round(x, 4), '%' if pct else '')
    return '%s %s' % (name, f(a)) if b is None else '%s %s → %s' % (name, f(a), f(b))
