#!/usr/bin/env python3
"""Which enhancement to take with a hull computer: every enhancement you can unlock next on the hulls of one class,
valued by the planner (each fleet's damage in the fight simulation, weighted as optimize weighs the fleets: Fleet 1
first with settings.json fleet_first, else fleet_weights; relative to the fleets now).

Unlock order, from the order of the hull's enhancements in ships.json: the 1st, then the 2nd, then any of the 3rd to
5th, the 6th once all of the 3rd to 5th are on; a "Promote X" enhancement also needs X on.

    python enhancement_pick.py DD                    destroyers (FF, DD, CL, BB, DN)
    python enhancement_pick.py DD --rarity legendary  only legendary hulls (a legendary computer)
    python enhancement_pick.py BB --from-plan        the line-up of out/plan.json

Writes out/enhancement_pick.md and prints the same. A hull on the bench is valued where it is: nothing, until a plan
puts it in a fleet.
"""
import argparse, json, os, shutil, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from nsalib.data import Data, read_json, write_text, fleet_weights, weights_text, own_strength
from nsalib.state import State
from nsalib.model import Evaluator
from nsalib.search import load_dump
from nsalib import report


def available(enh):
    """Names of the enhancements that can be unlocked next, by the tier rule (notes and entries that aren't
    enhancements left out, as data.py leaves them out: they would shift the tiers)."""
    names = [k for k, v in enh.items() if not k.startswith('_') and isinstance(v, dict)]
    on = [bool(enh[k].get('enabled')) for k in names]
    out = []
    for i, k in enumerate(names):
        if on[i]:
            continue
        if i == 1 and not on[0] or 2 <= i <= 4 and not on[1] or i >= 5 and not all(on[2:5]):
            continue
        p = enh[k].get('promotes')
        if p and not enh.get(p, {}).get('enabled'):
            continue
        out.append(k)
    return out


def modelled(e):
    return any(not k.startswith('_') and k not in ('enabled', 'since') for k in e)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('cls', help='hull class: FF, DD, CL, BB or DN')
    ap.add_argument('--rarity', help='only hulls of this rarity (legendary, epic)')
    ap.add_argument('--from-plan', action='store_true', help='value the line-up of out/plan.json instead of data/')
    args = ap.parse_args()
    src = os.path.join(HERE, 'data')
    doc = read_json(os.path.join(src, 'ships.json'))
    plan = read_json(os.path.join(HERE, 'out', 'plan.json')) if args.from_plan else None

    def values(folder):
        d = Data(folder)
        st = State(d)
        if plan:
            load_dump(st, plan)
        ev = Evaluator(d)
        return d, st, {f: ev.fleet_value(st, f) for f in sorted(d.admirals)}

    d, st, base = values(src)
    fl = sorted(base)
    W = fleet_weights(d.settings, fl)
    pct = lambda x: ('%+.2f%%' if abs(x) >= 1e-4 or x == 0 else '%+.4f%%') % (x * 100)
    where = lambda n: 'Fleet %d %s' % st.place[n] if n in st.place else 'bench'

    hulls = [r for r in doc['ships'] if r['class'] == args.cls.upper() and (not args.rarity or r['rarity'] == args.rarity)
             and r['name'] in d.ships]
    rows, skipped = [], []
    tmp = tempfile.mkdtemp(prefix='nsa_enh_')
    try:
        folder = os.path.join(tmp, 'data')
        shutil.copytree(src, folder)
        for r in hulls:
            for k in available(r['enhancements']):
                if not modelled(r['enhancements'][k]):
                    skipped.append('%s: %s (only a _note, not modelled)' % (r['name'], k)); continue
                doc2 = json.loads(json.dumps(doc))
                e = next(x for x in doc2['ships'] if x['name'] == r['name'])['enhancements'][k]
                e['enabled'] = True
                e.pop('since', None)
                with open(os.path.join(folder, 'ships.json'), 'w', encoding='utf-8') as f:
                    json.dump(doc2, f, ensure_ascii=False)
                v = values(folder)[2]
                g = {f: v[f] / base[f] - 1 for f in fl}
                if own_strength(d.settings):            # it counts for its own ship's fleet alone (a fleet's own strength)
                    g = {f: g[f] if st.place.get(r['name'], (None,))[0] == f else 0.0 for f in fl}
                rows.append((sum(W[f] * g[f] for f in fl), r['name'], r['rarity'], k, g))
                print('  %-26s %-40s %s' % (r['name'], k, pct(rows[-1][0])), flush=True)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    rows.sort(key=lambda x: -x[0])

    L = ['# Enhancement pick: %s%s' % (args.cls.upper(), ' (%s)' % args.rarity if args.rarity else ''), '',
         'The line-up of %s. Every enhancement you can unlock next (1st, then 2nd, then any of 3rd-5th, then the 6th), '
         'one at a time; Weighted is the gain by %s, the score optimize uses, the fleet '
         'columns each fleet\'s damage before it falls. A hull on the bench gives nothing until a plan fields it.' % (
             'out/plan.json' if plan else 'data/', weights_text(d.settings, fl)), '']
    L += report.md_table(['#', 'Hull', 'Rarity', 'Where', 'Enhancement', 'Weighted'] + ['F%d' % f for f in fl],
                         [[i, x[1], x[2], where(x[1]), x[3], pct(x[0])] + [pct(x[4][f]) for f in fl]
                          for i, x in enumerate(rows, 1)], right=[0] + list(range(5, 6 + len(fl))))
    done = [r['name'] for r in hulls if not available(r['enhancements'])]
    if done:
        L += ['', 'Nothing left to unlock: ' + ', '.join(done) + '.']
    if skipped:
        L += ['', 'Not valued: ' + '; '.join(skipped) + '.']
    if not rows:
        L += ['', 'No %s hull has an enhancement to unlock.' % args.cls.upper()]
    os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
    md = os.path.join(HERE, 'out', 'enhancement_pick.md')
    write_text(md, '\n'.join(L) + '\n')
    print('\n'.join(L))
    print('\nWrote %s.' % md)


if __name__ == '__main__':
    main()
