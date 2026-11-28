#!/usr/bin/env python3
"""What you can scrap without ever missing it: spare items, and the spare hulls with what destroying each gives back.

A spare epic or rare is safe to scrap when no fit can want it: an item of its kind fitted in Fleets 1-5 is at least
as good in every stat at top level, it beats no fitted item (the test upgrades uses), and it comes after the best spares
of its kind kept for the benched hulls (as many as the --reserve-hulls benched hulls with most of that slot take, 2
unless you say). An item unlike every fitted one (another stat profile or gun) stays, as do wafers, reactors and
blueprint items. What you get back is the Fluid and Hyperfluid its levels took plus the item's own yield (costs.json
scrap). Spare legendaries are never on that list: each is tried in place of the fitted epics of its slot, levelled with
what scrapping the epic gives back, and the best swap is listed.

Spare hulls (ships.json with no fleet) get their Cube Fiber and Hypercube back, their computer or chip plus one per
enhancement, and with --places the most they add to the weighted score in their best place in any fleet.

    python scrap_report.py              items and hulls
    python scrap_report.py --places     also each spare hull's best place in a fleet now (about 5 minutes a hull)
    python scrap_report.py --no-hulls   items only
    python scrap_report.py --from-plan  for the fleets of out/plan.json (after optimize, before apply-plan)
    python scrap_report.py --reserve-hulls 3   keep spares enough for 3 benched hulls

Writes out/scrap_report.md and prints the same.
"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from nsalib.data import Data, item_label
from nsalib.state import State
from nsalib.model import Evaluator
from nsalib.search import Search, load_dump
from nsalib.upgrades import climb_cost, beats, _vec


def kind(t):
    """What an item does: gun type, engine, armor plate or resistance plate, or the unit's stat (rares keep theirs under fixed)."""
    if t.section == 'Weapons':
        return t.gun
    if t.section == 'Engine':
        return 'engine'
    p = dict(t.fixed, **t.per_level)
    if t.section == 'Armor':
        return 'armor' if 'armor' in p else 'wr'
    for k in ('shd', 'acu', 'evd'):
        if k in p:
            return k
    wr = p.get('wr')
    if isinstance(wr, list):
        return 'wr%d' % max(range(3), key=lambda i: wr[i])
    return 'wr'


def at_least(a, b):
    return all(p >= q for p, q in zip(a, b))


def ranker(st, its, top):
    """Sort key for items of one kind: what each gives now, then at its top level, every stat as a share of the best
    of the kind (damage and accuracy, or HP and armor, have other scales)."""
    now = {it.uid: _vec(it.type, st.ilvl[it.uid]) for it in its}
    mx = {it.uid: _vec(it.type, (it.type.max_level or top) if it.type.growth else st.ilvl[it.uid]) for it in its}
    hi = lambda v: [max(x[i] for x in v.values()) or 1 for i in range(len(next(iter(v.values()))))]
    hn, hm = hi(now), hi(mx)
    return lambda it: (sum(a / b for a, b in zip(now[it.uid], hn)), sum(a / b for a, b in zip(mx[it.uid], hm)), -it.uid)


def scrap_yield(d, t):
    """[Fluid, Hyperfluid] scrapping a level-1 item of this type gives (costs.json scrap)."""
    return d.costs.get('scrap', {}).get(t.rarity, {}).get(t.section, {}).get(t.size, [0, 0])


def item_part(d, st, reserve_hulls):
    """Spare epics and rares no fit needs. Each one: an item of its kind fitted in Fleets 1-5 is at least as good in
    every stat at top level (so levelling it gives nothing new), it beats no fitted item (upgrades' test), and it comes
    after the best spares of its kind kept for the benched hulls (as many as the reserve_hulls benched hulls with most of
    that slot take). An item unlike every fitted one (another stat profile or gun) stays: only the fight model can say
    whether it is worse. Legendaries stay too: see legendary_part."""
    top = d.settings['rules']['max_item_level']
    fitted = [it for it in d.items if it.uid not in d.virtual and st.loc[it.uid] in st.place]
    topv = lambda it: _vec(it.type, (it.type.max_level or top) if it.type.growth else st.ilvl[it.uid])
    bench = [d.ships[n] for n in st.bench() if d.ships[n].ready and not d.ships[n].industrial]
    groups = {}
    for it in d.items:
        if it.uid in d.virtual or st.loc[it.uid] != 'spare' or it.type.section == 'Wafer':
            continue
        groups.setdefault((it.type.section, it.type.size, kind(it.type)), []).append(it)
    out = []
    for (sec, z, k), its in groups.items():
        fits = lambda s: s.slots[sec][z] if sec != 'Weapons' or not s.weapon_types or k in s.weapon_types else 0
        keep = sum(sorted((fits(s) for s in bench), reverse=True)[:reserve_hulls])
        mine = [topv(y) for y in fitted if (y.type.section, y.type.size, kind(y.type)) == (sec, z, k)]
        its.sort(key=ranker(st, its, top), reverse=True)
        for i, it in enumerate(its):
            t, lv = it.type, st.ilvl[it.uid]
            if t.rarity in ('reactor', 'wafer', 'legendary') or t.blueprint or i < keep:
                continue
            if not any(at_least(v, topv(it)) for v in mine):
                continue
            if t.growth and any(beats(d, t, lv, y.type, st.ilvl[y.uid]) for y in fitted if y.type.growth and st.ilvl[y.uid]):
                continue
            c = climb_cost(d, t, 1, lv) if t.growth and lv else (0, 0)
            y = scrap_yield(d, t)
            out.append((it, (c[0] + y[0], c[1] + y[1]) if c else tuple(y), i, keep))
    return out


def legendary_part(d, st):
    """Each spare legendary in place of the fitted epic of its section and size (Fleets 1-5) where it does most: levelled
    as far as the epic's refund goes (its levels' Fluid and Hyperfluid plus its scrap yield), the gain weighted as
    optimize scores it. One epic per legendary, the best pairs first."""
    ev = Evaluator(d)
    W = {f: float(d.settings['fleet_weights'][str(f)]) for f in d.admirals}
    base = {f: ev.fleet_value(st, f) for f in d.admirals}
    gain = lambda x: sum(W[f] * (ev.fleet_value(x, f) / base[f] - 1) for f in base)
    fgain = lambda x, f: ev.fleet_value(x, f) / base[f] - 1
    spares = [it for it in d.items if st.loc[it.uid] == 'spare' and it.uid not in d.virtual
              and it.type.rarity == 'legendary' and it.type.growth]
    epics = [it for it in d.items if st.loc[it.uid] in st.place and it.type.rarity == 'epic' and it.type.growth
             and st.ilvl[it.uid]]
    pairs, seen = [], {}
    for x in spares:
        sig = (x.type.name, st.ilvl[x.uid])
        for y in epics:
            ship = st.loc[y.uid]
            if (y.type.section, y.type.size) != (x.type.section, x.type.size) or not d.gun_ok(ship, x.type):
                continue
            if st.energy(ship) - y.type.energy + x.type.energy < 0:
                continue
            ref = climb_cost(d, y.type, 1, st.ilvl[y.uid]) or (0, 0)
            sy = scrap_yield(d, y.type)
            money = (ref[0] + sy[0], ref[1] + sy[1])
            L = st.ilvl[x.uid]
            while L < (x.type.max_level or 30):
                c = climb_cost(d, x.type, st.ilvl[x.uid], L + 1)
                if c is None or c[0] > money[0] or c[1] > money[1]:
                    break
                L += 1
            key = (sig, y.type.name, st.ilvl[y.uid], ship, L)
            if key not in seen:
                z = st.copy(); z.ilvl[x.uid] = L
                z.move_item(y.uid, 'spare'); z.move_item(x.uid, ship)
                seen[key] = gain(z)
            pairs.append((seen[key], x, y, ship, L, money))
    pairs.sort(key=lambda p: -p[0])
    used, out = set(), []
    for g, x, y, ship, L, money in pairs:
        if x.uid in used or y.uid in used:
            continue
        used |= {x.uid, y.uid}
        z = st.copy(); z.move_item(y.uid, 'spare'); z.move_item(x.uid, ship); z.ilvl[x.uid] = L
        f = st.place[ship][0]
        at = fgain(z, f)
        z.ilvl[x.uid] = x.type.max_level or 30
        out.append((g, x, y, ship, L, at, gain(z), fgain(z, f)))
    alone = [x for x in spares if x.uid not in used]
    return out, alone


def hull_part(d, st, places):
    ev = Evaluator(d); s = Search(d, ev, st)
    W = {f: float(d.settings['fleet_weights'][str(f)]) for f in d.admirals}
    base = {f: ev.fleet_value(st, f) for f in d.admirals}
    fielded = {n for f in d.admirals for n, _ in st.fleet(f)}
    rows = []
    for sh in d.ships.values():
        if not sh.ready or sh.name in fielded or sh.industrial:
            continue
        lvl = st.level[sh.name]
        tab = d.costs['hull'][sh.rarity][sh.cls]
        cube = sum(tab.get(str(n), [0, 0])[0] for n in range(1, lvl))
        hyper = sum(tab.get(str(n), [0, 0])[1] for n in range(1, lvl))
        comp = 1 + sum(1 for e in (sh.raw.get('enhancements') or {}).values() if isinstance(e, dict) and e.get('enabled'))
        best = (None, '')
        for f in sorted(d.admirals) if places else ():
            for p in d.positions(f):
                y = st.copy()
                if s._hull_apply(y, ('hin', sh.name, f, p)) is None:
                    continue
                g = sum(W[x] * (ev.fleet_value(y, x) / base[x] - 1) for x in base)
                if best[0] is None or g > best[0]:
                    occ = [n for n, q in st.fleet(f) if q == p]
                    best = (g, 'Fleet %d %s for %s' % (f, p, occ[0] if occ else 'empty'))
        twin = sorted(n for n in fielded if d.ships[n].hull == sh.hull)
        rows.append((sh, lvl, cube, hyper, comp, best, twin))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--no-hulls', action='store_true')
    ap.add_argument('--from-plan', nargs='?', const=os.path.join(HERE, 'out', 'plan.json'), metavar='PLAN',
                    help='the fleets of out/plan.json (or of PLAN) instead of data/')
    ap.add_argument('--places', action='store_true', help='also each spare hull\'s best place in a fleet (slow)')
    ap.add_argument('--reserve-hulls', type=int, default=2, help='benched hulls to keep a full set of spares for (default 2)')
    a = ap.parse_args()
    d = Data(os.path.join(HERE, 'data'))
    st = State(d)
    if a.from_plan:
        load_dump(st, json.load(open(a.from_plan)))
    L = ['# What to scrap', '']
    items = item_part(d, st, a.reserve_hulls)
    L += ['## Spare items safe to scrap', '',
          'For each, an item of its kind fitted in Fleets 1-5 is at least as good in every stat at top level, it beats no '
          'fitted item, and it comes after the best spares of its kind kept for the benched hulls (enough for the %d with '
          'most of that slot). Items unlike every fitted one stay, and legendaries are in the next table. Back: the Fluid and Hyperfluid of its levels and the '
          "item's own yield (costs.json scrap)." % a.reserve_hulls, '']
    tot = [0, 0]
    for rar in ('epic', 'rare'):
        sel = [r for r in items if r[0].type.rarity == rar]
        if not sel:
            continue
        L += ['### %s (%d)' % (rar.capitalize(), len(sel)), '', '| Item | Back: Fluid / Hyperfluid | Better spares of its kind / kept for the bench |', '|---|---|---|']
        grp = {}
        for it, c, n, need in sel:
            g = grp.setdefault((it.type.section, it.type.name, st.ilvl[it.uid]), [0, c, n, need])
            g[2] = min(g[2], n)
            g[0] += 1
        for (sec, nm, lv), (cnt, c, n, need) in sorted(grp.items(), key=lambda kv: (-kv[1][1][0], kv[0])):
            L.append('| %s | %s | %d / %d |' % (item_label(nm, lv, cnt), '%s / %s' % (format(c[0] * cnt, ','), format(c[1] * cnt, ','))
                                                if c[0] else '-', n, need))
            tot[0] += c[0] * cnt; tot[1] += c[1] * cnt
        L.append('')
    L += ['Back in all: **%s Fluid, %s Hyperfluid**.' % (format(tot[0], ','), format(tot[1], ',')), '']
    leg, alone = legendary_part(d, st)
    if leg or alone:
        L += ['## Spare legendaries: fit them in place of an epic', '',
              'Each in place of the fitted epic where it does most, levelled with what scrapping that epic gives back '
              '(its levels and its yield); the gain is weighted, as optimize scores it. Below zero: it needs more levels '
              'than the refund buys before it is worth the swap, or it suits none of the slots.', '',
              '| Legendary | Ship | In place of | Level the refund reaches | Weighted (its fleet) | At top level: weighted (its fleet) |',
              '|---|---|---|---|---|---|']
        for g, x, y, ship, lv, fg, g30, f30 in leg:
            L.append('| %s | %s (Fleet %d) | %s | %d | %+.3f%% (%+.2f%%) | %+.3f%% (%+.2f%%) |' % (
                x.label(), ship, st.place[ship][0], item_label(y.type.name, st.ilvl[y.uid]), lv, g * 100, fg * 100,
                g30 * 100, f30 * 100))
        if alone:
            grp = {}
            for x in alone:
                grp[x.label()] = grp.get(x.label(), 0) + 1
            L += ['', 'No fitted epic of their slot in Fleets 1-5 (or none their energy allows): %s. Keep them for a '
                  'hull that gets that slot, or scrap them for their alloy.' % ', '.join(
                      k + (' ×%d' % n if n > 1 else '') for k, n in sorted(grp.items()))]
        L.append('')
    if not a.no_hulls:
        L += ['## Spare hulls', '',
              'What destroying each gives back, and the most it adds in its best place in any fleet now (weighted, '
              "optimize's score; the empty slots filled from the spares). Near zero or below: it waits on the bench for nothing.", '',
              '| Hull | Level | Cube Fiber / Hypercube back | Computers back | Best place | Weighted | Same hull fielded |', '|---|---|---|---|---|---|---|']
        for sh, lvl, cube, hyper, comp, best, twin in sorted(hull_part(d, st, a.places), key=lambda r: (r[5][0] or 0, -r[2])):
            L.append('| %s (%s %s) | %d | %s / %s | %d | %s | %s | %s |' % (
                sh.name, sh.rarity, sh.cls, lvl, format(cube, ','), format(hyper, ','), comp, best[1] or '-',
                '%+.3f%%' % (best[0] * 100) if best[0] is not None else '-', ', '.join(twin) or '-'))
        L.append('')
    txt = '\n'.join(L)
    with open(os.path.join(HERE, 'out', 'scrap_report.md'), 'w') as f:
        f.write(txt)
    print(txt)


if __name__ == '__main__':
    main()
