#!/usr/bin/env python3
"""Wafers: where each spare wafer does most, and which overload (the wafer's negative trait) costs most, so you know
which to Reconstruct first. Values are the planner's: each fleet's damage in the fight simulation, weighted by
settings.json fleet_weights (the weighted gain is the score optimize uses, relative to the fleets now).

    python wafer_report.py              the current fleets (data/)
    python wafer_report.py --from-plan  the fleets of out/plan.json

Writes out/wafer_report.md and prints the same.
"""
import argparse, copy, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from nsalib.data import Data
from nsalib.state import State
from nsalib.model import Evaluator
from nsalib.search import load_dump
from nsalib import report


def values(d, st):
    """{fleet: value}, with a fresh evaluator: its caches go by item names, and the overload tests change a type."""
    ev = Evaluator(d)
    return {f: ev.fleet_value(st, f) for f in sorted(d.admirals)}


def gains(d, base, v):
    """Weighted gain and {fleet: change} of values v against base."""
    W = {f: float(d.settings['fleet_weights'][str(f)]) for f in base}
    g = {f: v[f] / base[f] - 1 for f in base}
    return sum(W[f] * g[f] for f in base), g


def pct(x):
    return ('%+.2f%%' if abs(x) >= 1e-4 or x == 0 else '%+.4f%%') % (x * 100)


def traits(t):
    return ', '.join('%s %+g' % (k, v) for k, v in sorted(t.items())) or '-'


def wafers_on(d, st, loc):
    return [u for u in st.on.get(loc, []) if d.items[u].type.section == 'Wafer']


def placements(d, st, base):
    """Every spare wafer (one of each kind) on every legendary hull in a fleet: into the empty slot or in place of the
    wafer there (that one goes to the spares)."""
    rows, seen = [], set()
    for v in wafers_on(d, st, 'spare'):
        name = d.items[v].type.name
        if name in seen:
            continue
        seen.add(name)
        for ship, (f, p) in sorted(st.place.items(), key=lambda x: x[1]):
            if d.ships[ship].slots['Wafer']['W'] < 1:
                continue
            x = st.copy()
            old = wafers_on(d, x, ship)
            if old:
                x.swap_items(old[0], v)
            else:
                x.move_item(v, ship)
            wg, g = gains(d, base, values(d, x))
            rows.append((wg, name, ship, f, p, d.items[old[0]].type.name if old else None, g))
    return sorted(rows, key=lambda r: -r[0])


def overload_costs(d, st, base):
    """For each fitted wafer, what the fleets gain with its overload gone."""
    rows = []
    for ship, (f, p) in sorted(st.place.items(), key=lambda x: x[1]):
        for u in wafers_on(d, st, ship):
            it = d.items[u]
            t = it.type
            if not t.overload:
                continue
            t2 = copy.copy(t)
            t2.overload = {}
            if hasattr(t2, '_cache'):
                t2._cache = {}
            it.type = t2
            try:
                wg, g = gains(d, base, values(d, st))
            finally:
                it.type = t
            rows.append((wg, t.name, ship, f, p, t.overload, g))
    return sorted(rows, key=lambda r: -r[0])


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--from-plan', action='store_true', help='value the fleets of out/plan.json instead of data/')
    args = ap.parse_args()
    d = Data(os.path.join(HERE, 'data'))
    st = State(d)
    if args.from_plan:
        load_dump(st, json.load(open(os.path.join(HERE, 'out', 'plan.json'))))
    fl = sorted(d.admirals)
    base = values(d, st)
    print('Valuing spare wafers on every legendary hull, then each fitted overload...', flush=True)

    L = ['# Wafers', '', 'The fleets of %s. Weighted: the gain by settings.json fleet_weights (%s), the score optimize uses; '
         'the fleet columns are each fleet\'s damage before it falls.' % (
             'out/plan.json' if args.from_plan else 'data/', ', '.join('F%d %g' % (f, float(d.settings['fleet_weights'][str(f)])) for f in fl)), '']
    pl = placements(d, st, base)
    L += ['## Where to mount the spare wafers', '',
          'Best 12 spots for each spare wafer; "in place of" sends the wafer there to the spares.', '']
    for name in dict.fromkeys(r[1] for r in pl):
        L += ['### ' + name, '']
        L += report.md_table(['Ship', 'Position', 'In place of', 'Weighted'] + ['F%d' % f for f in fl],
                             [[r[2], 'Fleet %d %s' % (r[3], r[4]), r[5] or 'empty slot', pct(r[0])] + [pct(r[6][f]) for f in fl]
                              for r in [r for r in pl if r[1] == name][:12]], right=range(3, 4 + len(fl)))
        L += ['']
    if not pl:
        L += ['No spare wafers.', '']

    oc = overload_costs(d, st, base)
    L += ['## Overloads to remove first', '',
          'Each fitted wafer\'s overload, by what the fleets gain without it: Reconstruct from the top. An overload '
          'that works outside fights only (maintenance, FTL) is not here: it costs nothing in a fight. +0.00% on a '
          'missile or kinetic overload: the ship carries none of those guns, so it costs only once you fit some.', '']
    L += report.md_table(['#', 'Wafer', 'Ship', 'Overload', 'Weighted'] + ['F%d' % f for f in fl],
                         [[i, r[1], '%s (Fleet %d %s)' % (r[2], r[3], r[4]), traits(r[5]), pct(r[0])] + [pct(r[6][f]) for f in fl]
                          for i, r in enumerate(oc, 1)], right=[0] + list(range(4, 5 + len(fl))))
    free = [(ship, d.items[u].type.name) for ship in st.place for u in wafers_on(d, st, ship) if not d.items[u].type.overload]
    if free:
        L += ['', 'No overload in fights: ' + '; '.join('%s (%s)' % (n, s) for s, n in sorted(free)) + '.']

    os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
    md = os.path.join(HERE, 'out', 'wafer_report.md')
    open(md, 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    print('\n'.join(L))
    print('\nWrote %s.' % md)


if __name__ == '__main__':
    main()
