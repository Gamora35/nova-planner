#!/usr/bin/env python3
"""Hull computers and battle chips: which enhancements to unlock with the ones you hold, which spare hulls to destroy for
more, and which to turn into universal ones (data/computers.json). Valued by the planner: each fleet's damage in the
fight simulation, weighted as optimize weighs the fleets (settings.json fleet_first), against the line-up of data/ (or out/plan.json).

Greedy, best weighted gain first, among three kinds of step:
- an enhancement with the hull's own computer: one you hold, or one from destroying a spare copy of the hull (a ship of
  ships.json without a fleet; destroying gives back destroy_gives plus the computers of its enhancements);
- an enhancement with a universal one of its class and rarity: from stock, or made from `cost` computers of a Production
  option; what those computers would have done on their own hulls counts against it, so a conversion is chosen only
  when the universal does more;
- a spare hull is destroyed only when its computers are used (lowest level first, then fewest enhancements), and
  never the last of its kind: with none of a hull in a fleet, its best spare copy stays (computers.json
  keep_one_of_each, Dec 20: you keep one of each ship); a hull's own computers go to its fielded copies first and
  are converted only once those have every enhancement (own_first, Dec 20). Unlock order as in enhancement_pick.py (1st, 2nd, any of
  3rd-5th, then the 6th; a Promote after what it promotes).

Each enhancement is valued alone on its ship (with that ship's earlier picks); the total at the end is valued with all
of them. A hull on the bench is worth nothing until a plan fields it, so its enhancements don't get computers; a step
that gives its fleet less than --min (0.01%) isn't taken, so no hull is destroyed for next to nothing. Its fleet: the
highest-ranked one it changes by 0.01% or more. With fleet_first a step is worth its fleet's gain, weighted, and the
fleets' below it; the fleets above it moved less than 0.01% (the shared fight shifting) and count nothing: at Fleet
1's weight such a shift of -0.005% would cancel a Fleet 2 gain of +5%.

    python computer_plan.py              legendary and epic
    python computer_plan.py --from-plan  against the line-up of out/plan.json

Writes out/computer_plan.md (and .json) and prints the same; `python nsa.py apply-computers 1-2` writes steps you have
done into data/.
"""
import argparse, json, os, shutil, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from nsalib.data import Data, read_json, write_json, write_text, fleet_first, fleet_weights, weights_text, top_change, own_strength
from nsalib.state import State
from nsalib.model import Evaluator
from nsalib.search import load_dump
from nsalib import report
from enhancement_pick import available, modelled



class Valuer:
    """Weighted gain over the fleets now of a set of enhancements switched on ({ship: [names]}), cached."""

    def __init__(self, src, plan):
        self.src, self.plan = src, plan
        self.doc = read_json(os.path.join(src, 'ships.json'))
        self.tmp = tempfile.mkdtemp(prefix='nsa_comp_')
        self.folder = os.path.join(self.tmp, 'data')
        shutil.copytree(src, self.folder)
        self.cache = {}
        d, self.st, self.base = self._values(src)
        self.data = d
        self.first = fleet_first(d.settings)
        self.W = fleet_weights(d.settings, sorted(self.base))
        self.own = own_strength(d.settings)          # each fleet gains from its own ships' enhancements alone
        self.runs = {}

    def _values(self, folder):
        d = Data(folder)
        st = State(d)
        if self.plan:
            load_dump(st, self.plan)
        ev = Evaluator(d)
        return d, st, {f: ev.fleet_value(st, f) for f in sorted(d.admirals)}

    def gain(self, on):
        key = frozenset((s, k) for s, ks in on.items() for k in ks)
        if not key:
            return 0.0, {f: 0.0 for f in self.base}
        if key not in self.cache:
            if self.own:                                # a fleet's own strength: only its own ships' enhancements on
                g = {f: 0.0 for f in self.base}
                parts = {}
                for s, k in key:
                    if s in self.st.place:
                        parts.setdefault(self.st.place[s][0], set()).add((s, k))
                for f, part in parts.items():
                    g[f] = self._run(frozenset(part))[f] / self.base[f] - 1
            else:
                v = self._run(key)
                g = {f: v[f] / self.base[f] - 1 for f in self.base}
            self.cache[key] = (sum(self.W[f] * g[f] for f in g), g)
        return self.cache[key]

    def _run(self, key):
        """{fleet: value} with the enhancements of key switched on."""
        if key not in self.runs:
            doc = json.loads(json.dumps(self.doc))
            by = {r['name']: r for r in doc['ships']}
            for s, k in key:
                e = by[s]['enhancements'][k]
                e['enabled'] = True
                e.pop('since', None)
            with open(os.path.join(self.folder, 'ships.json'), 'w', encoding='utf-8') as f:
                json.dump(doc, f, ensure_ascii=False)
            self.runs[key] = self._values(self.folder)[2]
        return self.runs[key]

    def step(self, g0, g1):
        """(what a step from the gains g0 to g1 is worth, the highest-ranked fleet it changes by 0.01% or more): with
        fleet_first that fleet's gain and the lower fleets', weighted, the fleets above it left out (they moved less
        than 0.01%); otherwise the weighted gain of all."""
        top, _ = top_change({f: 1 + x for f, x in g0.items()}, {f: 1 + x for f, x in g1.items()}, {f: 1.0 for f in g0})
        if self.first and top is None:
            return 0.0, None
        return sum(self.W[f] * (g1[f] - g0[f]) for f in g0 if not self.first or f >= top), top

    def close(self):
        shutil.rmtree(self.tmp, ignore_errors=True)


def plan_rarity(rar, cfg, doc, val, fielded, least):
    """Greedy picks for one rarity. Returns (picks, conversions, destroyed, held_left, spares_left, univ_left)."""
    per = int(cfg.get('per_enhancement', 1))
    gives = int(cfg.get('destroy_gives', 1))
    held = {h: int(n) for h, n in cfg['held'].get(rar, {}).items()}
    univ = {c: int(n) for c, n in cfg['universal'].get(rar, {}).items()}
    conv = {c: o for c, o in cfg['conversion'].get(rar, {}).items() if not c.startswith('_')}
    keep = {h: int(n) for h, n in cfg.get('keep_for_own', {}).get(rar, {}).items()}   # never converted
    ships = [r for r in doc['ships'] if r['rarity'] == rar and not r.get('industrial')]   # industrial hulls: other costs
    hull_of = {r['name']: r['hull'] for r in ships}
    cls_of = {r['name']: r['class'] for r in ships}
    enh = {r['name']: {k: dict(v) for k, v in (r.get('enhancements') or {}).items() if not k.startswith('_') and isinstance(v, dict)}
           for r in ships}
    n_on = lambda n: sum(1 for e in enh[n].values() if e.get('enabled'))
    spare = {}                                       # hull -> spare ships to destroy, cheapest first
    for r in sorted(ships, key=lambda r: (r['level'], n_on(r['name']))):
        if r['name'] not in fielded and not r.get('destroyed'):
            spare.setdefault(r['hull'], []).append(r['name'])
    if cfg.get('keep_one_of_each', True):            # one of each hull stays: with none in a fleet, the best spare copy
        for h, lst in spare.items():
            if not any(r['hull'] == h and r['name'] in fielded for r in ships):
                lst.pop()
    back = lambda n: gives + per * n_on(n)          # what destroying n gives
    own_first = cfg.get('own_first', True)
    on = {r['name']: [] for r in ships}

    def reserve(cs):
        """own_first: a hull's own computers go to its fielded copies first (Dec 20, the user: "first the Nebulas
        already in the fleets"; by fleet order alone 7 Nebula computers had become one universal for Fleet 3 while
        Nebula Lv30 in Fleet 5 stayed at 2 of 6). {hull: computers held back from conversions}: what its fielded
        copies still lack, while one of them has a step worth taking now (cs); one whose next step is worth too
        little holds nothing back, or its computers would sit unused."""
        if not own_first:
            return {}
        busy = {hull_of[s] for _, _, s, _ in cs if s in fielded}
        out = {}
        for s in fielded:
            if s in enh and hull_of[s] in busy:
                out[hull_of[s]] = out.get(hull_of[s], 0) + per * sum(
                    1 for e in enh[s].values() if not e.get('enabled') and modelled(e))
        return out
    picks, conversions, destroyed = [], [], []
    single = {}

    def value(s, k):
        """(weighted gain of k on s after its earlier picks, the least it must reach: least in the weight of the
        highest-ranked fleet it changes)"""
        key = (s, tuple(on[s]), k)
        if key not in single:
            if s not in fielded or not modelled(enh[s][k]):
                single[key] = (0.0, least)
            else:
                v, top = val.step(val.gain({s: on[s]})[1], val.gain({s: on[s] + [k]})[1])
                single[key] = (v, least * (val.W[top] if val.first and top else 1.0))
        return single[key]

    def cands():
        return [value(s, k) + (s, k) for s in on for k in available(enh[s])]

    def supply(h):
        return held.get(h, 0) + sum(back(n) for n in spare.get(h, []))

    def take(h, n):
        """n computers of hull h: held first, then from destroying spare copies."""
        for _ in range(n):
            if held.get(h, 0) <= 0:
                s = spare[h].pop(0)
                destroyed.append(s)
                held[h] = held.get(h, 0) + back(s)
                on.pop(s, None)
            held[h] -= 1

    def enable(s, k, how, v):
        enh[s][k]['enabled'] = True
        on[s].append(k)
        picks.append((v, s, k, how, {}))

    def opp_list(h, cs, held_back=None):
        """What each computer of hull h would still do on its own hulls, cheapest first: 0 for the ones beyond what its
        hulls still need, else the use it would no longer cover (a locked later step counts 0: its value isn't known).
        held_back: reserve(cs), the computers own_first keeps from conversions."""
        n = max(0, supply(h) - keep.get(h, 0) - (held_back or {}).get(h, 0))
        steps = sum(sum(1 for e in enh[s].values() if not e.get('enabled')) for s in on if hull_of[s] == h) * per
        uses = sorted([v for v, _, s, k in cs if hull_of[s] == h] + [0.0] * steps, reverse=True)[:steps]
        return [0.0] * max(0, n - steps) + sorted(uses[:min(n, steps)])

    while True:
        cs = [c for c in cands() if c[0] >= c[1]]
        held_back = reserve(cs)
        best = None                                    # (net value, value, s, k, kind, detail)

        def consider(x):
            nonlocal best
            if best is None or x[0] > best[0]:
                best = x
        for v, lim, s, k in cs:
            h, c = hull_of[s], cls_of[s]
            if supply(h) >= per:
                consider((v, v, s, k, 'own', 'own computer' if held.get(h, 0) >= per else 'own computer (destroy %s)' % spare[h][0]))
            if univ.get(c, 0) >= per:
                consider((v, v, s, k, 'univ', None))
            for o in conv.get(c, []):
                pool = sorted(((x, hh) for hh in o['hulls'] for x in opp_list(hh, cs, held_back)),
                              key=lambda t: (t[0], held.get(t[1], 0) == 0))
                need = o['cost'] * per
                if len(pool) < need:
                    continue
                net = v - sum(x for x, _ in pool[:need])
                if net >= lim:
                    mix = {}
                    for _, hh in pool[:need]:
                        mix[hh] = mix.get(hh, 0) + 1
                    consider((net, v, s, k, 'conv', (o['cost'], mix)))
        if best is None:
            break
        net, v, s, k, kind, detail = best
        h, c = hull_of[s], cls_of[s]
        was = (dict(held), dict(univ), len(destroyed))
        if kind == 'own':
            take(h, per)
            keep[h] = max(0, keep.get(h, 0) - per)
            enable(s, k, detail, v)
        elif kind == 'univ':
            univ[c] -= per
            enable(s, k, 'universal %s %s from stock' % (rar, c), v)
        else:
            cost, mix = detail
            for hh, n in mix.items():
                take(hh, n)
            univ[c] = univ.get(c, 0) + 1
            conversions.append((c, cost, mix))
            univ[c] -= per
            enable(s, k, 'universal %s %s made from %s' % (rar, c, ', '.join('%d %s' % (n, hh) for hh, n in sorted(mix.items()))), v)
        delta = lambda new, old: {x: new.get(x, 0) - old.get(x, 0) for x in set(new) | set(old) if new.get(x, 0) != old.get(x, 0)}
        picks[-1][4].update(held=delta(held, was[0]), universal=delta(univ, was[1]), destroy=destroyed[was[2]:])
    return picks, conversions, destroyed, held, spare, univ


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--from-plan', action='store_true', help='value against the line-up of out/plan.json instead of data/')
    ap.add_argument('--min', type=float, default=0.01, help='least gain in %% a step gives its fleet (default 0.01)')
    ap.add_argument('--data', default=os.path.join(HERE, 'data'), help='data folder (default: data)')
    ap.add_argument('--out', default=os.path.join(HERE, 'out'), help='output folder (default: out)')
    args = ap.parse_args()
    src, outd = args.data, args.out
    cfg = read_json(os.path.join(src, 'computers.json'))
    plan = read_json(os.path.join(outd, 'plan.json')) if args.from_plan else None
    val = Valuer(src, plan)
    try:
        doc = val.doc
        fielded = set(val.st.place)
        pct = lambda x: ('%+.2f%%' if abs(x) >= 1e-4 or x == 0 else '%+.4f%%') % (x * 100)
        where = lambda n: 'Fleet %d %s' % val.st.place[n] if n in val.st.place else 'bench'
        fl = sorted(val.base)

        def alone(earlier, s, k):
            """What step k on s adds by fleet, after that ship's earlier picks: 'F2 +1.60%'."""
            had = [k2 for _, s2, k2, _, _ in earlier if s2 == s]
            g0, g1 = val.gain({s: had})[1], val.gain({s: had + [k]})[1]
            return ', '.join('F%d %s' % (f, pct(g1[f] - g0[f])) for f in fl if abs(g1[f] - g0[f]) >= 1e-4) or pct(0)
        L = ['# Computer plan', '',
             'Against the line-up of %s. Weighted: the gain by %s, the score optimize uses. '
             'Steps that give their fleet (the highest-ranked one they change) less than %g%% are left out (--min). From data/computers.json: %d per enhancement, %d per destroyed hull. '
             'Industrial hulls (Apollo-Indus) take other costs and are left out.' % (
                 'out/plan.json' if plan else 'data/', weights_text(val.data.settings, fl), args.min,
                 int(cfg.get('per_enhancement', 1)), int(cfg.get('destroy_gives', 1))), '']
        allon = {}
        lines = []
        for rar in ('legendary', 'epic'):
            print('%s...' % rar, flush=True)
            picks, conv, destroyed, held, spare, univ = plan_rarity(rar, cfg, doc, val, fielded, args.min / 100)
            word = 'computers' if rar == 'legendary' else 'chips'
            L += ['## %s %s' % (rar.capitalize(), word), '']
            L += ['**Destroy** (spare hulls, then `python nsa.py destroy "<name>"`): ' + (', '.join(destroyed) or 'none') + '.', '']
            if conv:
                L += ['**Convert** (Production):', '']
                L += ['- 1 universal %s %s from %s' % (c, word[:-1], ', '.join('%d %s' % (n, h) for h, n in sorted(mix.items())))
                      for c, cost, mix in conv] + ['']
            L += report.md_table(['#', 'Ship', 'Where', 'Enhancement', 'With', 'Alone'],
                                 [[len(lines) + i, s, where(s), k, how, alone(picks[:i - 1], s, k)]
                                  for i, (v, s, k, how, _) in enumerate(picks, 1)], right=[0])
            left = {h: n for h, n in held.items() if n > 0}
            ul = {c: n for c, n in univ.items() if n > 0}
            L += ['', 'Left over: ' + (', '.join('%d %s' % (n, h) for h, n in sorted(left.items())) or 'none') +
                  ('; universal: ' + ', '.join('%d %s' % (n, c) for c, n in sorted(ul.items())) if ul else '') + '.', '']
            for v, s, k, how, use in picks:
                allon.setdefault(s, []).append(k)
                lines.append(dict(n=len(lines) + 1, rarity=rar, ship=s, enhancement=k, how=how, gain=round(v, 9), **use))
        tot, g = val.gain(allon)
        L += ['## All of it together', '', 'Weighted %s; %s.' % (pct(tot), ', '.join('F%d %s' % (f, pct(g[f])) for f in fl))]
    finally:
        val.close()
    os.makedirs(outd, exist_ok=True)
    md = os.path.join(outd, 'computer_plan.md')
    if lines:
        L += ['', 'Once you have done some in the game, `python nsa.py apply-computers 1-2` (their numbers) or `all` writes '
              'them into data/ships.json and data/computers.json, and destroys the hulls they take.']
    write_text(md, '\n'.join(L) + '\n')
    write_json(os.path.join(outd, 'computer_plan.json'),
               {'_note': 'The steps of computer_plan.md, for "python nsa.py apply-computers": held and universal are what '
                         'each takes from data/computers.json (a destroyed hull\'s computers counted in), destroy the spare '
                         'hulls it destroys; applied marks the ones written into data/.',
                'made': time.strftime('%Y-%m-%d %H:%M'), 'plan': bool(plan), 'lines': lines})
    print('\n'.join(L))
    print('\nWrote %s and computer_plan.json.' % md)


if __name__ == '__main__':
    main()
