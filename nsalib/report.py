"""Markdown reports and the data files of a plan."""
import os, re, time
from collections import OrderedDict
from .data import write_json, item_label, SECTIONS, pos_row, with_spare_hulls
from . import upgrades as U


def md_table(head, rows, right=()):
    """A markdown table with every column padded to its widest cell, so it reads as a grid in a text editor too;
    columns in `right` (their numbers) are right-aligned."""
    rows = [[str(c) for c in r] for r in rows]
    w = [max([len(head[i])] + [len(r[i]) for r in rows]) for i in range(len(head))]
    cell = lambda t, i: t.rjust(w[i]) if i in right else t.ljust(w[i])
    out = ['| ' + ' | '.join(cell(h, i) for i, h in enumerate(head)) + ' |',
           '| ' + ' | '.join('-' * (w[i] - 1) + ':' if i in right else '-' * w[i] for i in range(len(head))) + ' |']
    return out + ['| ' + ' | '.join(cell(t, i) for i, t in enumerate(r)) + ' |' for r in rows]


def _k(v):
    return '%.0fk' % (v / 1000) if v >= 100000 else '%.1fk' % (v / 1000) if v >= 1000 else '%.0f' % v


def items_text(state, ship):
    out = []
    for sec in SECTIONS:
        names = OrderedDict()
        for u in state.on[ship]:
            it = state.item(u)
            if it.type.section == sec:
                lb = it.type.name if state.ilvl[u] is None else '%s %d' % (it.type.name, state.ilvl[u])
                names[lb] = names.get(lb, 0) + 1
        if names:
            out.append('%s: %s' % (sec, ' · '.join(n + (' ×%d' % c if c > 1 else '') for n, c in names.items())))
    return '; '.join(out) or '(no items)'


def threat_line(ev):
    """The opponents' fire by type (duel.threat_of), for plan.md; None without the replays."""
    th = getattr(ev.replay, 'threat', None) if ev.replay else None
    if not th:
        return None
    return ('Opponents\' fire by type: kinetic %.0f%%, laser %.0f%%, missile %.0f%% (the %d reports with a loadout, each '
            'weighing the same; each of their fleets by the Strength Destroyed of ours the report credits it with (%d reports '
            'have it, the others by its replay damage), each ship by its damage in the replay, each gun by its damage per '
            'second). Toughness below: how much of that fire it takes to destroy the ship, through its shield, armor, '
            'resistance of each type, evasion and HP (the fight\'s rules)' % (
                th['mix']['kin'] * 100, th['mix']['beam'] * 100, th['mix']['mis'] * 100, th['reports'], th.get('real_kills', 0)))


def fleet_table(data, ev, state, f, ref=None):
    """The fleet's ships with their stats; with the replays also each one's toughness (duel.Planner.tough), and with
    ref (the fleets now) its change against ref."""
    v, det = ev.fleet_value(state, f, detail=True)
    name, sim, r = det[0]
    tough = ev.replay.tough if ev.replay and getattr(ev.replay, 'threat', None) else None
    rows = ['| Position | Ship | Lv | HP | Shield | Armor | Res. kin/laser/missile | Evasion |%s DPS (own screen) | Lives | Share of damage |'
            % (' Toughness%s |' % (' (vs now)' if ref else '') if tough else ''),
            '| --- | --- | --- | --- | --- | --- | --- | --- |%s --- | --- | --- |' % (' --- |' if tough else '')]
    order = sorted(range(len(sim.names)), key=lambda i: (['Flagship', 'Front', 'Main', 'Rear'].index(pos_row(sim.pos[i])), sim.pos[i]))
    for i in order:
        a, n = sim.asm[i], sim.names[i]
        tc = ''
        if tough:
            x = tough(state, n)
            y = tough(ref, n) if ref is not None else None
            tc = ' %s%s |' % (('%.1fM' % (x / 1e6) if x >= 1e6 else _k(x)) if x else '-',
                              ' (%+.0f%%)' % ((x / y - 1) * 100) if x and y else '')
        rows.append('| %s | %s | %d | %s | %s | %s | %s | %s |%s %s | %.0f s | %.1f%% |' % (
            sim.pos[i], n, state.level[n], _k(sim.hpmax[i]), _k(sim.shdmax[i]), _k(a.Armor),
            '/'.join('%.0f' % x for x in a.RES), _k(a.EVD), tc, _k(a.dps), r['life'][i],
            r['ship_damage'][i] / r['damage'] * 100 if r['damage'] else 0))
    return rows


def rare_reasons(search, state):
    out = []
    for ship in sorted(state.place, key=lambda n: state.place[n]):
        for u in state.on[ship]:
            it = state.item(u)
            if not it.rare:
                continue
            same = [v for loc, uids in state.on.items() if search.spare_like(state, loc) for v in uids
                    if state.item(v).key == it.key and not state.item(v).rare and state.item(v).type.rarity != 'reactor']
            why = 'no spare epic or legendary of that size' if not same else 'energy short, even with a spare reactor'
            out.append('Fleet %d %s: %s (%s)' % (state.place[ship][0], ship, it.label(), why))
    return out


def open_slots(data, state):
    out = []
    for ship in sorted(state.place, key=lambda n: state.place[n]):
        fs = state.free_slots(ship)
        if fs:
            c = OrderedDict()
            for k in fs:
                c[tuple(k)] = c.get(tuple(k), 0) + 1
            out.append('%s: %s empty (energy left %d)' % (ship, ', '.join('%d %s %s' % (n, z, s) for (s, z), n in c.items()),
                                                         state.energy(ship)))
    for f in sorted(data.admirals):
        taken = {p for _, p in state.fleet(f)}
        empty = [p for p in data.positions(f) if p not in taken]
        if empty:
            room = data.admirals[f]['leadership_cap'] - state.leadership(f)
            fit = [b for b in state.bench() if data.ships[b].ready and data.ships[b].leadership <= room]
            n = {}
            for b in fit:                                    # copies of one hull named once (Dec 20: Nebula Lv1 x7)
                n.setdefault(data.ships[b].hull, []).append(b)
            fit = [v[0] if len(v) == 1 else '%s x%d' % (h, len(v)) for h, v in n.items()]
            out.append('Fleet %d: %s open, %d leadership free%s' % (f, ', '.join(empty), room,
                       '; benched hulls that fit: ' + ', '.join(fit) if fit else ''))
    return out


def made_items(start, end):
    """{blueprint item name: copies to make} for a plan: the copies it fits beyond those you hold (fitted or spare)."""
    real, fitted = {}, {}
    for u in end.loc:
        t = end.item(u).type
        if t.blueprint:
            real[t.name] = real.get(t.name, 0) + (u not in end.data.virtual)
            fitted[t.name] = fitted.get(t.name, 0) + (end.loc[u] != 'spare')
    return {n: k - real[n] for n, k in sorted(fitted.items()) if k > real[n]}


def diff(start, end):
    """Items that change place ({ship: [(label, from)]} in, {ship: [(label, to)]} out) and hulls that move. Blueprint
    items you have to make come from 'make' (the outs go to the spares first, so a copy taken off one ship is used again)."""
    ins, outs = {}, {}
    make = made_items(start, end)
    order = sorted(end.loc, key=lambda u: (u not in end.data.virtual, u))        # copies to make: the extra ones first
    for u in order:
        a, b = start.loc[u], end.loc[u]
        if a == b:
            continue
        it = end.item(u)
        lb = it.label()
        if a == 'spare' and make.get(it.type.name, 0) > 0:
            make[it.type.name] -= 1
            a = 'make'
        ins.setdefault(b, []).append((lb, a))
        outs.setdefault(a, []).append((lb, b))
    for n in list(outs):                    # two copies of one item at one level traded between the same two places: no move
        for lb, b in list(outs[n]):
            if (lb, b) in outs[n] and (lb, b) in ins.get(n, []) and (lb, n) in outs.get(b, []) and (lb, n) in ins.get(b, []):
                outs[n].remove((lb, b)); ins[n].remove((lb, b)); outs[b].remove((lb, n)); ins[b].remove((lb, n))
    ins = {k: v for k, v in ins.items() if v}
    outs = {k: v for k, v in outs.items() if v}
    hull = []
    for n in end.data.ships:
        a, b = start.place.get(n), end.place.get(n)
        if a != b:
            hull.append((n, a, b))
    return ins, outs, hull


def plan_moves(start, end):
    """The plan's moves as apply-plan replays them on the data: hulls [{ship, from, to}] (a fleet position, None for
    the bench), items [{item, from, to}] (a ship, 'spare', or 'make' for a blueprint copy you make), outs first."""
    ins, outs, hull = diff(start, end)
    items = [{'item': lb, 'from': a, 'to': b} for a in sorted(outs, key=lambda n: (n == 'make', n)) for lb, b in outs[a]]
    return {'hulls': [{'ship': n, 'from': list(a) if a else None, 'to': list(b) if b else None} for n, a, b in hull],
            'items': items}


def _where(x):
    return 'the spares' if x == 'spare' else 'its blueprint (make it)' if x == 'make' else x


def plan_markdown(data, ev, search, start, end, title='Fleet plan', extra=None):
    ins, outs, hull = diff(start, end)
    against = ('Scored by replays against %s (data/duel.json fitted %s)' % (', '.join(ev.replay.names), ev.replay.fitted)
               if ev.replay else 'Calibration: %s' % (data.calibration['fitted'] if data.calibration else 'none (settings.json only)'))
    L = ['# %s' % title, '', 'Made %s. %s.' % (time.strftime('%Y-%m-%d %H:%M'), against), '']
    L += ['| Fleet | Now | With this plan | Change |', '| --- | --- | --- | --- |']
    for f in search.fleets:
        a, b = ev.fleet_value(start, f), ev.fleet_value(end, f)
        L.append('| %d | %s | %s | %+.2f%% |' % (f, _k(a), _k(b), (b / a - 1) * 100 if a else 0))
    L += ['', ('The values are each fleet\'s damage in the replays against those opponents, ship against ship (in a fight won, '
               'sooner counts more, in one lost more damage), each fight as a share of what the fleet does there now so every '
               'opponent counts the same, averaged over them and the scenarios in settings.json, times its mean damage now; '
               if ev.replay else
               'The values are damage dealt before the fleet is wiped out, averaged over the opponent scenarios in settings.json; ')
              + 'only the change between columns means much.', '']
    if hull:
        L += ['## Hull moves', '']
        for n, a, b in hull:
            fa = 'Fleet %d %s' % a if a else 'the bench'
            fb = 'Fleet %d %s' % b if b else 'the bench'
            L.append('- %s: %s → %s' % (n, fa, fb))
        L.append('')
    ships = [n for n in sorted(end.place, key=lambda n: end.place[n]) if n in ins or n in outs]
    if ships:
        L += ['## Item moves', '', 'Do the outs first, so the slots are free.', '']
        for n in ships:
            parts = []
            if n in outs:
                parts.append('out: ' + '; '.join('%s to %s' % (lb, _where(b)) for lb, b in outs[n]))
            if n in ins:
                parts.append('in: ' + '; '.join('%s from %s' % (lb, _where(a)) for lb, a in ins[n]))
            L.append('- **Fleet %d %s** %s' % (end.place[n][0], n, ' — '.join(parts)))
        others = [n for n in outs if n not in end.place and n not in ('spare', 'make')]
        for n in others:
            L.append('- **%s (bench)** out: %s' % (n, '; '.join('%s to %s' % (lb, _where(b)) for lb, b in outs[n])))
        L.append('')
    if not hull and not ships:
        L += ['No change found that passes the thresholds.', '']
    mk = made_items(start, end)
    if mk:
        L += ['## Blueprint items to make', '', 'Make these first; the item moves fit them.', '']
        for n, k in mk.items():
            full = all(end.loc[u] != 'spare' for u in end.loc if end.item(u).type.name == n)
            L.append('- %s ×%d%s' % (n, k, ' (the planner used all %d copies it had: raise blueprint_copies in settings.json '
                                             'and run optimize again, it may want more)' % data.blueprint_copies[n] if full else ''))
        L.append('')
    rr = rare_reasons(search, end)
    if rr:
        L += ['## Rare items still fitted', ''] + ['- ' + x for x in rr] + ['']
    os_ = open_slots(data, end)
    if os_:
        L += ['## Open slots and positions', ''] + ['- ' + x for x in os_] + ['']
    pr = end.problems()
    if pr:
        L += ['## Problems in the data', ''] + ['- ' + x for x in pr] + ['']
    if extra:
        L += extra
    tl = threat_line(ev)
    L += ['## Fleets with this plan', '', 'Lives and share of damage are from the standard scenario.' +
          (' ' + tl + '; "vs now": against the same ship as data/ has it now.' if tl else ''), '']
    for f in search.fleets:
        adm = data.admirals[f]
        L += ['### Fleet %d · %s · %d/%d leadership' % (f, adm['admiral'], end.leadership(f), adm['leadership_cap']), '']
        L += fleet_table(data, ev, end, f, ref=start) + ['']
        for n, p in sorted(end.fleet(f), key=lambda x: x[1]):
            L.append('- %s: %s' % (n, items_text(end, n)))
        L.append('')
    return '\n'.join(L)


def write_state_files(data, state, out_dir, prefix):
    """The plan in the data folder's own format: <prefix>items.json and <prefix>ships.json can replace data/items.json
    and data/ships.json. Blueprint items: the ones fitted (made or not), and in the spares only those you hold beyond
    what the plan fits."""
    from collections import Counter
    cnt = Counter()
    real, fitted = Counter(), Counter()
    for u, loc in state.loc.items():
        it = state.item(u)
        if it.type.blueprint:
            real[it.type.name] += u not in data.virtual
            fitted[it.type.name] += loc != 'spare'
            if loc == 'spare':
                continue
        cnt[(loc, it.type.section, it.type.name, state.ilvl[u])] += 1
    for n, k in real.items():
        if k > fitted[n]:
            t = data.catalog[n]
            cnt[('spare', t.section, n, None)] += k - fitted[n]
    sec = {s: i for i, s in enumerate(SECTIONS)}
    by_loc = {}
    for (loc, s, n, lv), c in sorted(cnt.items(), key=lambda x: (sec[x[0][1]], x[0][2], -(x[0][3] or 0))):
        by_loc.setdefault(loc, []).append(item_label(n, lv, c))
    ships = OrderedDict((n, by_loc[n]) for n in data.ships if by_loc.get(n))
    rows = []
    for n, s in data.ships.items():
        r = OrderedDict(s.raw)
        p = state.place.get(n)
        r['fleet'] = p[0] if p else None
        r['position'] = p[1] if p else None
        r['level'] = state.level[n]
        rows.append(r)
    write_json(os.path.join(out_dir, prefix + 'items.json'), with_spare_hulls(
               {'_note': 'Items of this plan, in the format of data/items.json.', 'ships': ships, 'spare': by_loc.get('spare', [])},
               {'ships': rows}))
    write_json(os.path.join(out_dir, prefix + 'ships.json'),
               {'_note': 'Ships of this plan, in the format of data/ships.json (fleet, position and level as planned).', 'ships': rows})


def _upgrade_text(p, tot, fl):
    """A line of upgrades.md without its number; adds p to the running totals tot and fl."""
    for r, v in p['cost'].items():
        tot[r] = tot.get(r, 0) + v
    fl[p['fleet']] = (1 + fl.get(p['fleet'], 0.0)) * (1 + p['gain']) - 1
    for h, g in (p.get('others') or {}).items():          # a hull move: the other fleet it changes
        fl[int(h)] = (1 + fl.get(int(h), 0.0)) * (1 + g) - 1
    return '%s. Running total %s; %s.' % (U.line(p), U.amounts(tot) or 'nothing spent',
                                          ', '.join('Fleet %d %+.1f%%' % (f, g * 100) for f, g in sorted(fl.items())))


def still_listed(data, md, lines):
    """[(number in upgrades.json, text)] of the lines of upgrades.json (`lines`) that the text of upgrades.md still
    lists: you may have deleted the ones you've done, and an editor may have numbered the rest again."""
    key = lambda text: re.sub(r'[+-][\d.]+%', '', text)   # without the gains: upgrades.json rounds them
    tot, fl, want = {}, {}, {}
    for L in lines:
        p = dict(L, score=data.catalog[L['item']].score if L['kind'] == 'item' else None)
        want.setdefault(key(_upgrade_text(p, tot, fl)), []).append(L['n'])
    out = []
    for row in md.splitlines():
        m = re.match(r'\s*\d+\.\s+(.*\S)\s*$', row)
        if m and want.get(key(m.group(1))):
            # lines that read the same (Dec 13: Athena and Puck handing two items back and forth, lines 9-12) take
            # their numbers in order; one number for all of them listed 9 and 10 as 11 and 12
            out.append((want[key(m.group(1))].pop(0), m.group(1)))
    return out


def _numbers(ns):
    """[3, 9, 10, 11] -> '3, 9-11'"""
    out, ns = [], sorted(ns)
    for n in ns:
        if out and n == out[-1][1] + 1:
            out[-1][1] = n
        else:
            out.append([n, n])
    return ', '.join(str(a) if a == b else '%d-%d' % (a, b) for a, b in out)


def trace_lines(data, lines, done=()):
    """Every item followed through `lines` [(number, line)] (upgrades.json lines or picks, in buying order) from data/
    as it is, the lines of `done` made first (done in the game, not written into data/ yet). Returns
    (start, end, used): start and end {'loc', 'lvl', 'name', 'place', 'level'} (item uid -> ship or 'spare', its level,
    its item name; ship -> (fleet, position), its level); used {uid or ('hull', ship): [line numbers, cost]}; 'rep' in
    end: {(uid, ship): the uid it replaced there the last time it came onto that ship, or None}. Raises KeyError if a
    line doesn't match (the data changed since the list was made)."""
    from .state import State
    st = State(data)
    loc, lvl, place, level = dict(st.loc), dict(st.ilvl), dict(st.place), dict(st.level)
    name = {u: data.items[u].type.name for u in loc}
    on = {}
    for u in sorted(loc):
        on.setdefault(loc[u], []).append(u)
    def find(where, n, v):                    # a copy there since the start before one moved there by the list
        for u in on.get(where, []):
            if name[u] == n and lvl[u] == v:
                return u
        raise KeyError('%s: no %s' % (where, item_label(n, v)))

    def mv(u, where):
        on[loc[u]].remove(u)
        on.setdefault(where, []).append(u)
        loc[u] = where

    used, rep = {}, {}

    def note(key, n, cost):
        r = used.setdefault(key, [[], {}])
        if n is not None and n not in r[0]:
            r[0].append(n)
        for k, v in (cost or {}).items():
            r[1][k] = r[1].get(k, 0) + v

    def run(n, p):
        k, ship = p['kind'], p['ship']
        if k in ('item', 'convert'):
            u = find(ship, p['item'], p['from'])
            lvl[u] = p['to']
            if k == 'convert':
                name[u] = p['into']
            note(u, n, p['cost'])
        elif k in ('fit', 'move'):
            src = (p.get('src') or 'spare') if k == 'move' else 'spare'
            u = find(src, p['item'], p['from'])
            o = find(ship, p['out'], p['out_level']) if p.get('out') else None
            if o is not None:
                mv(o, src)
                note(o, n, None)
            mv(u, ship)
            lvl[u] = p['to']
            rep[(u, ship)] = o
            note(u, n, p['cost'])
        elif k == 'hull':
            level[ship] = p['to']
            note(('hull', ship), n, p['cost'])
        elif k == 'ship':
            for s, v in p['places'].items():
                if v is None:
                    place.pop(s, None)
                    for u in list(on.get(s, [])):
                        mv(u, 'spare')
                        note(u, n, None)
                else:
                    place[s] = tuple(v)
                note(('hull', s), n, p['cost'] if s == ship else None)
            level[ship] = p['to']
            for nm, v in p.get('filled', []):
                u = find('spare', nm, v)
                mv(u, ship)
                rep[(u, ship)] = None
                note(u, n, None)

    for n, p in done:
        run(None, p)
    used.clear(); rep.clear()
    start = {'loc': dict(loc), 'lvl': dict(lvl), 'name': dict(name), 'place': dict(place), 'level': dict(level)}
    for n, p in lines:
        run(n, p)
    end = {'loc': loc, 'lvl': lvl, 'name': name, 'place': place, 'level': level, 'rep': rep}
    return start, end, used


def upgrades_summary(data, lines, done=()):
    """Per ship, what the whole list `lines` [(number, line)] changes against data/ as it is (with the lines of `done`
    made first): each component that stays, from its level now to its last level; each that comes in, from where it is
    now (not where an earlier line of the list puts it on the way), with what it replaces and where that ends up; each
    that leaves an empty slot; the hull's level and place. The same row several times on one ship becomes one row with
    ×N. If a line doesn't match data/ (changed since the list was made), the summary goes by the lines alone."""
    try:
        start, end, used = trace_lines(data, lines, done)
    except KeyError:
        return _summary_by_line(data, lines)
    where = lambda l: 'the spares' if l == 'spare' else l
    spot = lambda v: 'Fleet %d %s' % tuple(v) if v else 'the bench'
    s0, s1 = start['loc'], end['loc']
    # Copies of one item at one level are the same in the game: when a copy ends where another of the same name and
    # level was at the start (and that one left), the two are read the other way round, so the ship keeps its own copy
    # and climbs it, and the other copy goes from where the first one was (Dec 24: Kaunuzoth showed "Ognebog PL 1 → 10
    # from Musca Borealis Lv30, for Ognebog PL 1, which goes to the spares").
    twins = {}
    for u in s1:
        if s0[u] != s1[u]:
            twins.setdefault((start['name'][u], start['lvl'][u]), []).append(u)
    for grp in twins.values():
        for u in grp:
            o = next((o for o in grp if o != u and s0[o] == s1[u] and s0[o] != s1[o]), None)
            if o is not None and s0[u] != s1[u]:
                s0[u], s0[o] = s0[o], s0[u]
    changed = [u for u in s1 if s0[u] != s1[u] or start['lvl'][u] != end['lvl'][u] or start['name'][u] != end['name'][u]]
    ships = {l for u in changed for l in (s0[u], s1[u]) if l != 'spare'}
    ships |= {s for (h, s) in (k for k in used if isinstance(k, tuple))}
    first_line = {}                           # ship -> the first line that touches it (the order of the ships)
    for k, (ns, _) in used.items():
        for s in ((k[1],) if isinstance(k, tuple) else (s0[k], s1[k])):
            if ns:
                first_line[s] = min(first_line.get(s, 10 ** 9), min(ns))
    first = lambda s: first_line.get(s, 10 ** 9)
    rows = OrderedDict()
    fleet = lambda s: (end['place'].get(s) or start['place'].get(s) or (99,))[0]
    for s in sorted(ships, key=lambda s: (fleet(s), first(s), s)):
        by_sec = OrderedDict()
        add = lambda sec, what, ns, cost: _row(by_sec, sec, what, ns, cost)
        S = [u for u in changed if s0[u] == s or s1[u] == s]
        stay = [u for u in S if s0[u] == s and s1[u] == s]
        come = [u for u in S if s0[u] != s and s1[u] == s]
        go = [u for u in S if s0[u] == s and s1[u] != s]
        lab0 = lambda u: item_label(start['name'][u], start['lvl'][u])
        def climb(u):
            a, b, n0, n1 = start['lvl'][u], end['lvl'][u], start['name'][u], end['name'][u]
            if n0 != n1:
                return '%s → %s (convert)' % (item_label(n0, a), item_label(n1, b))
            return item_label(n0, a) if a == b else '%s %d → %d' % (n0, a, b)
        sec_of = lambda u: data.catalog[start['name'][u]].section
        for u in stay:
            add(sec_of(u), climb(u), used.get(u, [[], {}])[0], used.get(u, [[], {}])[1])
        left = list(go)
        for u in come:                        # paired with what it replaced (through items that came and went)
            o, seen = end['rep'].get((u, s)), set()
            while o is not None and o not in left and o not in seen:
                seen.add(o)
                o = end['rep'].get((o, s))
            if o not in left:
                o = next((x for x in left if data.items[x].key == data.items[u].key), None)
            if o is not None:
                left.remove(o)
                out = 'for %s, which goes to %s' % (lab0(o), where(s1[o]))
            else:
                out = 'for an empty slot'
            ns = used.get(u, [[], {}])[0] + (used.get(o, [[], {}])[0] if o is not None else [])
            if o is not None and start['name'][o] == start['name'][u]:     # another copy of the same item
                what = '%s goes to %s, and another copy from %s takes its slot: %s' % (
                    lab0(o), where(s1[o]), where(s0[u]), climb(u))
            else:
                what = '%s (from %s, %s)' % (climb(u), where(s0[u]), out)
            add(sec_of(u), what, ns, used.get(u, [[], {}])[1])
        benched = s not in end['place']
        for o in left:
            add(sec_of(o), '%s goes to %s%s' % (lab0(o), where(s1[o]), '' if benched else ', the slot left empty'),
                used.get(o, [[], {}])[0], {})
        h = used.get(('hull', s))
        if h:
            a, b = start['level'].get(s), end['level'].get(s)
            p0, p1 = start['place'].get(s), end['place'].get(s)
            what = []
            if a != b:
                what.append('Hull %d → %d' % (a, b))
            if p0 != p1:
                what.append('%s → %s' % (spot(p0), spot(p1)))
            if what:
                add('Hull', ', '.join(what), h[0], h[1])
        if by_sec:
            rows[(fleet(s), s)] = by_sec
    L = ['## Summary', '', 'Per ship, what the whole list changes against data/ now: each component from its level now to '
         'its last level; one that comes in says where it is now (not where an earlier line puts it on the way), what it '
         'replaces and where that one ends up. The cost is for all its lines (given after it).', '']
    for (f, ship), by_sec in rows.items():
        L.append('**%s · %s**' % ('Fleet %d' % f if f != 99 else 'Bench', ship))
        for sec in [x for x in SECTIONS + ('Hull',) if x in by_sec]:
            L.append('- %s' % sec)
            for w, (k, cost, ns) in sorted(by_sec[sec].items()):
                L.append('  - %s%s: %s%s' % (w, ' ×%d' % k if k > 1 else '', U.amounts(cost) or 'free',
                                             ' (line%s %s)' % ('s' if len(set(ns)) > 1 else '', _numbers(set(ns))) if ns else ''))
        L.append('')
    return L


def _row(by_sec, sec, what, ns, cost):
    r = by_sec.setdefault(sec, OrderedDict()).setdefault(what, [0, {}, []])
    r[0] += 1
    r[2] += list(ns)
    for k, v in (cost or {}).items():
        r[1][k] = r[1].get(k, 0) + v


def _summary_by_line(data, lines):
    """Each component (and hull) from its first to its last level over `lines` [(number, line)], per ship and
    section, the steps between left out: a level-up continues the component at the level it starts from, a conversion turns it into the new item.
    The same climb of several copies on one ship becomes one row with ×N."""
    tracks, order = {}, []                    # (ship, current name) -> open tracks
    for n, p in lines:
        cur = p['into'] if p['kind'] == 'convert' else p['item']
        key = (p['ship'], p['item'])
        t = None if p['kind'] in ('fit', 'move', 'ship') else next((t for t in tracks.get(key, []) if t['to'] == p['from']), None)
        if t is None:
            t = {'ship': p['ship'], 'fleet': p['fleet'], 'item': p['item'], 'from': p['from'], 'into': None,
                 'cost': {}, 'lines': [], 'move': U.ship_text(p) if p['kind'] == 'ship' else None,
                 'fit': (p.get('src') or 'spare', item_label(p['out'], p['out_level'])) if p['kind'] == 'fit' else
                        (p.get('src') or 'spare', U.move_out(p)) if p['kind'] == 'move' else None}
            order.append(t)
        else:
            tracks[key].remove(t)
        if p['kind'] == 'convert':
            t['into'] = p['into']
        t['to'] = p['to']
        t['lines'].append(n)
        for r, v in p['cost'].items():
            t['cost'][r] = t['cost'].get(r, 0) + v
        if p['kind'] != 'ship':                 # a hull level-up after it is a row of its own
            tracks.setdefault((p['ship'], cur), []).append(t)
    rows = OrderedDict()                       # (fleet, ship) -> {section: {what: [count, cost, lines]}}
    for t in sorted(order, key=lambda t: (t['fleet'], min(x['lines'][0] for x in order if x['ship'] == t['ship']))):
        sec = 'Hull' if t['item'] is None else data.catalog[t['item']].section
        if t['move']:
            what = t['move']
        elif t['item'] is None:
            what = 'Hull %d → %d' % (t['from'], t['to'])
        elif t['into']:
            what = '%s %d → %s %d (convert)' % (t['item'], t['from'], t['into'], t['to'])
        elif t['from'] == t['to']:
            what = item_label(t['item'], t['from'])
        else:
            what = '%s %d → %d' % (t['item'], t['from'], t['to'])
        if t['fit']:
            what += ' (from %s, for %s)' % t['fit']
        r = rows.setdefault((t['fleet'], t['ship']), {}).setdefault(sec, OrderedDict()).setdefault(what, [0, {}, []])
        r[0] += 1
        r[2] += t['lines']
        for k, v in t['cost'].items():
            r[1][k] = r[1].get(k, 0) + v
    L = ['## Summary', '', 'Each component from its level now to the level the list takes it to, the steps between left '
         'out; the cost is for all its lines (given after it).', '']
    for (f, ship), by_sec in rows.items():
        L.append('**Fleet %d · %s**' % (f, ship))
        for sec in [x for x in SECTIONS + ('Hull',) if x in by_sec]:
            L.append('- %s' % sec)
            for w, (k, cost, ns) in sorted(by_sec[sec].items()):
                L.append('  - %s%s: %s (line%s %s)' % (w, ' ×%d' % k if k > 1 else '', U.amounts(cost) or 'free',
                                                      's' if len(ns) > 1 else '', _numbers(ns)))
        L.append('')
    return L


def upgrades_markdown(data, picks, budget, weights=None, before=(), shown=(), redo=None):
    """before: the lines of out/upgrades.json kept ahead of these picks (they count in the running totals); shown:
    [(number, text)] of those still to list; redo: the number of the first new line."""
    L = ['# Upgrades', '', 'Made %s.' % time.strftime('%Y-%m-%d %H:%M') +
         (' Lines %d on planned again (lines before it kept as they were).' % redo if redo else '')]
    if budget:
        L.append('Budget: ' + U.amounts({r: v for r, v in budget.items() if v > 0}) + '.')
    merged = U.merge(picks)
    listed = {n for n, _ in shown}
    todo = [(L_['n'], L_) for L_ in before if L_['n'] in listed] + list(enumerate(merged, len(before) + 1))
    used = sorted({p['ship'] for _, p in todo if p['kind'] == 'hull'}, key=lambda n: -weights[n]) if weights else []
    if used:
        L.append('Hull level-ups (not those bundled with items) favour the hulls that stand high in out/ship_ranks.json '
                 '(gain counted x%s); item level-ups and fits go by the fleet gain alone, and the gains shown are the real '
                 'ones.' % ', x'.join('%.2f %s' % (weights[n], n) for n in used))
    L += ['', 'In buying order. Each line: what it adds to its own fleet, its cost, then the running totals. Once you have done '
          'some in the game, `python nsa.py apply-upgrades 1-5` (their numbers) writes them into the data.', '']
    tot = {}; fl = {}
    for p in before:
        for r, v in p['cost'].items():
            tot[r] = tot.get(r, 0) + v
        fl[p['fleet']] = (1 + fl.get(p['fleet'], 0.0)) * (1 + p['gain']) - 1
    L += ['%d. %s' % x for x in shown]
    for k, p in enumerate(merged, len(before) + 1):
        L.append('%d. %s' % (k, _upgrade_text(p, tot, fl)))
    if not picks:
        L.append('Nothing affordable that helps.')
    if todo:
        done = [(L_['n'], L_) for L_ in before if L_['n'] not in listed and not L_.get('applied')]   # deleted: done
        L += [''] + upgrades_summary(data, [(n, p) for n, p in todo if not p.get('applied')], done)
    return '\n'.join(L).rstrip() + '\n'
