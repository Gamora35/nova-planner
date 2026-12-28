#!/usr/bin/env python3
"""Nova Space Armada fleet planner. Run 'python nsa.py --help'; README.md explains the data files."""
import argparse, json, multiprocessing as mp, os, queue, re, shutil, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from nsalib.data import Data, DataError, read_json, write_json, write_text, item_label, RESEARCH_STATS, Research, weights_text
from nsalib.state import State
from nsalib.model import our_strength, Evaluator
from nsalib.search import Search, explore_worker, load_dump, dump, FillJudge, tank_breaks
from nsalib import report, upgrades, calibrate, admirals as admiral_plan, research_order
from nsalib import readouts as RO
from nsalib import names, vcs, duel

DATA = os.path.join(HERE, 'data')
OUT = os.path.join(HERE, 'out')


def load(args):
    try:
        return Data(args.data)
    except DataError as e:
        sys.exit('Data error: %s' % e)


def confirm(args, what='these changes'):
    """True once you say yes (or gave --yes). Without a terminal to ask in, nothing is written."""
    if getattr(args, 'yes', False):
        return True
    if not sys.stdin.isatty():
        print('Nothing written: run it again with --yes to write without asking.')
        return False
    try:
        a = input('Write %s? [y/N] ' % what).strip().lower()
    except EOFError:
        a = ''
    if a in ('y', 'yes', 'j', 'ja'):
        return True
    print('Nothing written.')
    return False


def step_words():
    """The command line, for the step's git commit: "apply-upgrades 1-5"."""
    return ' '.join(a if ' ' not in a else '"%s"' % a for a in sys.argv[1:] if a not in ('-y', '--yes', '--no-commit'))


def stamp_before(d):
    """Before a command changes what fight reports and readouts don't keep themselves (line-ups, enhancements, admiral
    levels): the reports without a setup and the new readouts get the data as it is now, as they were fought and read."""
    calibrate.stamp_setups(d, State(d))
    RO.stamp(d)


WORDS = {'armor_pct': 'armor', 'shd_pct': 'shield', 'res_pct': 'resistance', 'hp_pct': 'HP', 'acu': 'accuracy', 'evd': 'evasion',
         'dmg_taken': 'damage taken', 'dmg_taken_hp': 'HP damage taken', 'dmg_taken_shd': 'shield damage taken',
         'attack.beam': 'beam attack', 'attack.kin': 'kinetic attack', 'attack.mis': 'missile attack',
         'damage.beam': 'beam damage', 'damage.kin': 'kinetic damage', 'damage.mis': 'missile damage'}


GAME_WORDS = {stat: name.rstrip(' %') for name, (stat, _) in RESEARCH_STATS.items()}
PLAIN = {stat for stat, f in RESEARCH_STATS.values() if f == 1}           # numbers, not percentages


def effect_words(e):
    """'armor +6% (has:CL)' for an effect row."""
    w = WORDS.get(e.stat, e.stat.replace('_', ' '))
    v = '%+g%%' % float('%.4g' % (e.value * 100)) if abs(e.value) < 5 else '%+g' % float('%.6g' % e.value)
    c = ['has:' + c[1] if c[0] == 'has' else ('ships' if c[1] == '*' else 'count:' + c[1]) + c[2] + str(c[3]) if c[0] == 'count'
         else 'shield up' for c in e.conds]
    t = '' if e.target in ('fleet', 'all') else ' to ' + e.target
    return '%s %s%s%s' % (w, v, t, ' (%s)' % ', '.join(c) if c else '')


def admiral_lines(d):
    """One line per fleet: its admiral's fleet bonus and skills as the model uses them."""
    out = []
    for f in sorted(d.admirals):
        name = d.admirals[f].get('admiral', '')
        parts = {}
        for e in d.effects:
            if e.owner_kind == 'fleet' and e.owner == f:
                nm = e.note[len(name) + 1:] if name and e.note.startswith(name + ' ') else e.note
                nm, more, _ = nm.partition(' (with ')
                parts.setdefault(nm, []).append(('another ' if more else '') + effect_words(e))
        out.append('Fleet %d %s: %s' % (f, name, '; '.join('%s: %s' % (k, ', '.join(v)) for k, v in parts.items()) or 'none'))
    return out


def cmd_check(args):
    d = load(args)
    if RO.to_stamp(d):                         # new readouts: keep what they were read with, as calibrate keeps setups
        step = vcs.Step(args, step_words(), [os.path.join(args.data, 'readouts.json')])
        RO.stamp(d)
        step.done()
    st = State(d)
    pr = st.problems()
    print('Data in %s: %d ships, %d items (%d spare), %d blueprint items you can make, %d effects, %d fight reports, '
          'calibration: %s' % (args.data, len(d.ships), len(d.items) - len(d.virtual),
                               sum(1 for u in st.on['spare'] if u not in d.virtual), len(d.blueprint_copies), len(d.effects),
                               len(d.fights), d.calibration['fitted'] if d.calibration else 'none'))
    for s in d.ships.values():
        if s.check:
            print('  check %s: %s' % (s.name, s.check))
    for n in st.bench():
        if st.on[n]:
            print('  note %s: on the bench with %d items; in the game a benched ship holds none, so they are in the spares '
                  '(the next apply-plan, apply-upgrades or set-level moves them there)' % (n, len(st.on[n])))
    print('Problems:' if pr else 'No problems found.')
    for p in pr:
        print('  ' + p)
    print('\nAdmirals (fleet bonus and skills at their levels; has:CL = the fleet starts with a cruiser):')
    for x in admiral_lines(d):
        print('  ' + x)
    if not d.readouts:
        return
    print('\nModel against readouts.json (model/shown, and how far outside the shown value):')
    n_ok = n_close = n_cmp = 0
    undated = []
    for r in d.readouts:
        n = r['ship']
        if n not in d.ships:
            print('  readouts.json: unknown ship %s' % n); continue
        if d.ships[n].destroyed:
            continue
        if not d.ships[n].ready:
            print('  %-26s not ready' % n); continue
        if not r.get('date') and not args.undated:
            undated.append(n); continue
        n_cmp += 1
        v, t, diff, a = RO.compare(d, r)
        mine = sorted(st.items_sig(n))
        theirs = sorted((ty.name, lv) for ty, lv in RO.items_of(d, r))
        note = '' if mine == theirs else '  (the readout was taken with other items than items.json has)'
        if not diff:
            n_ok += 1
        elif max(x[3] for x in diff) <= args.close:
            n_close += 1
        if (diff and (args.all or max(x[3] for x in diff) > args.close)) or note:
            print('  %-26s %s%s' % (n, '  '.join('%s %s/%s %.2f%%' % (k, m, w, g * 100) for k, m, w, g in diff) or 'matches', note))
    if n_cmp:
        print('  %d of %d readouts match exactly, %d more within %.1f%% (one display step or so)%s.' % (
            n_ok, n_cmp, n_close, args.close * 100, '' if args.all else '; --all lists those too'))
    if undated:
        print('  %d readouts without a "date", not compared: they don\'t keep the research, enhancements and admiral '
              'rows they were read with, which have changed since (--undated compares them with today\'s anyway). '
              'Retake them, with the day: %s.' % (len(undated), ', '.join(dict.fromkeys(undated))))


def pct(k, v):
    """'HP +5.4%' / 'accuracy +240' for one stat, by its research.json name ('laser attack +7.5%')."""
    w = GAME_WORDS.get(k) or WORDS.get(k, k.replace('_', ' ').replace('.', ' '))
    if k in PLAIN or (k not in GAME_WORDS and abs(v) >= 5):
        return '%s %+g' % (w, round(v, 1))
    return '%s %+g%%' % (w, float('%.4g' % (v * 100)))


def cmd_bonuses(args):
    """Research, talents, manuals and the admirals' leadership, with their levels and totals."""
    d = load(args)
    st = State(d)
    if d.research:
        title = {kind: t for t, kind in Research.SECTIONS.values()}
        width = max(len(e['name']) for e in d.research.entries) + 2
        last = None
        for e in d.research.entries:
            t = title[e['kind']]
            grp = t if e['group'] == t else t + ' / ' + e['group']
            if grp != last:
                print('\n%s' % grp); last = grp
            lv = '' if e['level'] is None else 'lv %d%s' % (int(e['level']), '/%d' % int(e['max']) if e['max'] else '')
            to = e['applies_to'] if len(e['applies_to']) <= 4 else e['applies_to'][:3] + ['... %d hulls' % len(e['applies_to'])]
            to = '' if e['applies_to'] in (['all'], ['admirals']) else ' (%s)' % ', '.join(to)
            where = ' in fight' if e['in'] == 'fight' else ''
            vals = ', '.join(pct(k, v) for k, v in e['given'].items()) or 'nothing'
            off = ' (off: not counted)' if e['off'] else ''
            print('  %-*s%-9s%s%s%s%s' % (width, e['name'], lv, vals, to, where, off))
        tot = d.research.screen('', '')
        if tot:
            print('\nEvery ship, ship screen: ' + ', '.join(pct(k, v) for k, v in sorted(tot.items())))
    else:
        print('No data/research.json yet: python3 archive/migrate_research.py makes it from settings.json and effects.json.')
    print('\nAdmirals (leadership)')
    tc = tu = 0
    for f in sorted(d.admirals):
        adm = d.admirals[f]; cap = adm['leadership_cap']; used = st.leadership(f)
        parts = d.leadership_parts.get(f)
        how = ' = ' + ' + '.join('%g %s' % (v, k) for k, v in parts) if parts else ' (leadership_cap as given)'
        print('  Fleet %d %-10s lv %-3s cap %4d%s; in use %d, free %d' % (
            f, adm.get('admiral', ''), adm.get('level', '?'), cap, how, used, cap - used))
        tc += cap; tu += used
    print('  Total: cap %d, in use %d, free %d' % (tc, tu, tc - tu))


def cmd_admirals_upgrade(args):
    """Best skill and formation upgrades per admiral for the Memory Expansion Packs given: Jane=500 Elena=200 ..."""
    d = load(args)
    st = State(d)
    if args.from_plan:
        p = os.path.join(args.out, 'plan.json')
        if not os.path.exists(p):
            sys.exit('No %s yet: run optimize first, or leave out --from-plan.' % p)
        load_dump(st, read_json(p))
    by_name = {}
    for f, adm in d.admirals.items():
        by_name[adm['admiral'].lower()] = f
    budgets = {}
    for spec in args.budget or []:
        name, _, n = spec.partition('=')
        f = by_name.get(name.strip().lower())
        if f is None:
            reserve = d.admirals_doc.get('reserve', {})
            if name.strip().lower() in (k.lower() for k in reserve):
                print('%s leads no fleet: her upgrades help no fleet now, skipped.' % name); continue
            sys.exit('No admiral %r: use %s' % (name, ', '.join(a['admiral'] for a in d.admirals.values())))
        try:
            budgets[f] = int(float(n)) if n else int(d.admirals[f].get('memory', 0))
        except ValueError:
            sys.exit('%s: give a number of Memory Expansion Packs, as Jane=500' % spec)
    if not budgets:
        budgets = {f: int(a.get('memory', 0)) for f, a in d.admirals.items()}
        print('No budgets given: using the memory packs in admirals.json (' +
              ', '.join('%s %d' % (d.admirals[f]['admiral'], v) for f, v in sorted(budgets.items())) + ').')
    shared = {k: getattr(args, k) for k in admiral_plan.SHARED if getattr(args, k) is not None}
    ev = Evaluator(d)
    print('Planning admiral upgrades...')
    plans = admiral_plan.plan(d, ev, st, budgets, shared, log=print)
    L = ['# Admiral upgrades', '', 'Made %s. Each line: what it adds to the admiral\'s own fleet in the fight simulation, '
         'its cost, the memory packs left. In buying order per admiral: the best gain per memory pack first. Once you have '
         'done some in the game, `python nsa.py apply-admirals 1-3` (their numbers) writes them into data/admirals.json.'
         % time.strftime('%Y-%m-%d %H:%M'), '']
    tot = {}
    lines = []
    for f in sorted(plans):
        adm = d.admirals[f]
        rows = admiral_plan.merge(plans[f])
        g = 1.0
        for p in plans[f]:
            g *= 1 + p['gain']
        L.append('## Fleet %d · %s (lv %d, %d memory packs) · fleet %+.2f%%' % (f, adm['admiral'], adm['level'], budgets[f], (g - 1) * 100))
        L.append('')
        if not rows:
            L.append('Nothing affordable that helps this fleet.')
        for p in rows:
            lines.append(dict(n=len(lines) + 1, fleet=f, admiral=adm['admiral'], **p))
            what = '%s %s %d → %d' % (p['name'], 'skill' if p['kind'] == 'skill' else 'formation row', p['from'], p['to'])
            cost = ', '.join('%s %s' % (format(round(v), ','), admiral_plan.LABEL[c]) for c, v in p['cost'].items() if v)
            L.append('%d. %s: fleet %+.2f%% (%s); %d memory packs left.' % (len(lines), what, p['gain'] * 100, cost,
                                                                           p['memory_left']))
            for c, v in p['cost'].items():
                if c != 'memory':
                    tot[c] = tot.get(c, 0) + v
        L.append('')
    if tot:
        L.append('Shared resources for all of it: ' + ', '.join('%s %s' % (format(round(v), ','), admiral_plan.LABEL[c]) for c, v in tot.items()) + '.')
    os.makedirs(args.out, exist_ok=True)
    path = os.path.join(args.out, 'admiral_upgrades.md')
    old = os.path.join(args.out, 'admiral_upgrades.json')
    if os.path.exists(old):                 # a list nobody applied: keep it, its lines may be done in the game already
        prev = read_json(old)
        open_lines = [str(x['n']) for x in prev.get('lines', []) if not x.get('applied')]
        if open_lines:
            for ext in ('md', 'json'):
                src = os.path.join(args.out, 'admiral_upgrades.' + ext)
                if os.path.exists(src):
                    shutil.copy(src, os.path.join(args.out, 'admiral_upgrades.prev.' + ext))
            print('The previous list (%s) has lines not applied: %s. Kept as admiral_upgrades.prev.md; if you did them in '
                  'the game, apply them with "python nsa.py apply-admirals <numbers> --prev" and run this again.'
                  % (prev.get('made', '?'), ', '.join(open_lines)))
    write_text(path, '\n'.join(L) + '\n')
    for x in lines:
        x['gain'] = round(x['gain'], 9)
    write_json(os.path.join(args.out, 'admiral_upgrades.json'),
               {'_note': 'The list in admiral_upgrades.md, for "python nsa.py apply-admirals": applied marks the lines '
                         'already written into data/admirals.json.',
                'made': time.strftime('%Y-%m-%d %H:%M'), 'budgets': {str(f): v for f, v in budgets.items()}, 'lines': lines})
    print('Wrote %s and admiral_upgrades.json' % path)


def cmd_apply_admirals(args):
    """Write lines of out/admiral_upgrades.json that you've done in the game into data/admirals.json: the skill or row
    level, and the admiral's memory packs left after it."""
    from nsalib.edit import parse_lines
    path = os.path.join(args.out, 'admiral_upgrades.prev.json' if args.prev else 'admiral_upgrades.json')
    if not os.path.exists(path):
        sys.exit('No %s: run "python nsa.py admirals-upgrade ..." first (the same packs give the same list again).' % path)
    doc = read_json(path)
    lines = doc['lines']
    def show(L):
        what = '%s: %s %s %d → %d' % (L['admiral'], L['name'], 'skill' if L['kind'] == 'skill' else 'formation row',
                                      L['from'], L['to'])
        return '%3d. %-52s %s' % (L['n'], what, ('applied ' + L['applied']) if L.get('applied') else '')
    if not args.lines:
        print('The list from %s:' % doc.get('made', '?'))
        for L in lines:
            print(show(L))
        print('Nothing written: give the numbers you have done, as python nsa.py apply-admirals 1-3   (or "all").')
        return
    try:
        want = parse_lines(args.lines, len(lines))
    except ValueError as e:
        sys.exit(str(e))
    ap = os.path.join(args.data, 'admirals.json')
    adoc = read_json(ap)
    done, failed = [], []
    for k in want:
        L = lines[k - 1]
        if L.get('applied') and not args.again:
            print('%3d. already applied on %s (--again to apply it once more)' % (k, L['applied'])); continue
        adm = adoc['fleets'].get(str(L['fleet']))
        if adm is None or adm.get('admiral') != L['admiral']:
            print('%3d. fleet %s has no admiral %s now  -> not applied' % (k, L['fleet'], L['admiral'])); failed.append(k); continue
        if L['kind'] == 'skill':
            e = (adm.get('skills') or {}).get(L['name'])
            now = e.get('level') if isinstance(e, dict) else None
        else:
            e, now = adm.get('row_levels', {}), adm.get('row_levels', {}).get(L['name'])
        if now is None:
            print('%3d. %s has no %s  -> not applied' % (k, L['admiral'], L['name'])); failed.append(k); continue
        if now >= L['to']:
            print('%3d. %s %s already at %d' % (k, L['admiral'], L['name'], now))
        elif now < L['from']:
            print('%3d. %s %s is at %d, the line starts at %d: check it  -> not applied' % (k, L['admiral'], L['name'], now, L['from']))
            failed.append(k); continue
        else:
            if L['kind'] == 'skill':
                e['level'] = L['to']
            else:
                e[L['name']] = L['to']
            print('%3d. %s %s %d → %d' % (k, L['admiral'], L['name'], now, L['to']))
        adm['memory'] = L['memory_left']
        done.append(L)
    if failed:
        print('Not applied: %s.' % ', '.join(map(str, failed)))
    if done and confirm(args, 'these into data/admirals.json'):
        step = vcs.Step(args, step_words())
        stamp_before(load(args))
        write_json(ap, adoc)
        stamp = time.strftime('%Y-%m-%d %H:%M')
        for L in done:
            L['applied'] = stamp
        write_json(path, doc)
        left = {L['admiral']: L['memory_left'] for L in done}
        print('data/admirals.json updated; memory packs left: %s.' % ', '.join('%s %d' % kv for kv in left.items()))
        step.done()


def cmd_apply_computers(args):
    """Write steps of out/computer_plan.json that you've done in the game into data/: the enhancement switched on in
    ships.json (and out/plan_ships.json), the computers it took off computers.json, the spare hulls it destroyed."""
    from nsalib.edit import parse_lines
    path = os.path.join(args.out, 'computer_plan.json')
    if not os.path.exists(path):
        sys.exit('No %s: run "python computer_plan.py" first.' % path)
    doc = read_json(path)
    lines = doc['lines']
    def show(L):
        return '%3d. %-55s %s' % (L['n'], '%s: %s (%s)' % (L['ship'], L['enhancement'], L['how']),
                                  ('applied ' + L['applied']) if L.get('applied') else '')
    if not args.lines:
        print('The list from %s:' % doc.get('made', '?'))
        for L in lines:
            print(show(L))
        print('Nothing written: give the numbers you have done, as python nsa.py apply-computers 1-2   (or "all").')
        return
    try:
        want = parse_lines(args.lines, len(lines))
    except ValueError as e:
        sys.exit(str(e))
    sp, cp, ip = (os.path.join(args.data, f) for f in ('ships.json', 'computers.json', 'items.json'))
    sdoc, cdoc = read_json(sp), read_json(cp)
    by = {r['name']: r for r in sdoc['ships']}
    psp = os.path.join(args.out, 'plan_ships.json')
    pdoc = read_json(psp) if os.path.exists(psp) else None
    today = time.strftime('%Y-%m-%d')
    done, failed, gone = [], [], set()
    for k in want:
        L = lines[k - 1]
        if L.get('applied') and not args.again:
            print('%3d. already applied on %s (--again to apply it once more)' % (k, L['applied'])); continue
        e = (by.get(L['ship']) or {}).get('enhancements', {}).get(L['enhancement'])
        if e is None:
            print('%3d. %s has no %s now  -> not applied' % (k, L['ship'], L['enhancement'])); failed.append(k); continue
        if e.get('enabled'):
            print('%3d. %s %s is on already: computers left as they are' % (k, L['ship'], L['enhancement']))
        else:
            e['enabled'] = True; e['since'] = today
            for kind in ('held', 'universal'):
                pool = cdoc[kind].setdefault(L['rarity'], {})
                for x, n in L.get(kind, {}).items():
                    pool[x] = pool.get(x, 0) + n
                    if pool[x] < 0:
                        print('     %s %s %s goes below 0 (%d): check data/computers.json' % (kind, L['rarity'], x, pool[x]))
                    if pool[x] == 0:
                        del pool[x]
            gone.update(L.get('destroy', []))
            print('%3d. %s: %s on%s' % (k, L['ship'], L['enhancement'],
                                       '; destroyed ' + ', '.join(L['destroy']) if L.get('destroy') else ''))
        if pdoc:
            for r in pdoc['ships']:
                pe = r['name'] == L['ship'] and r.get('enhancements', {}).get(L['enhancement'])
                if pe and not pe.get('enabled'):
                    pe['enabled'] = True; pe['since'] = today
        done.append(L)
    if failed:
        print('Not applied: %s.' % ', '.join(map(str, failed)))
    if done and confirm(args, 'these into data/ships.json and computers.json'):
        step = vcs.Step(args, step_words())
        d = load(args)
        stamp_before(d)
        items = read_json(ip)
        if gone:
            dismantle(d, sdoc, items, gone, destroy=True)
            if pdoc:
                for r in pdoc['ships']:
                    if r['name'] in gone:
                        r['destroyed'] = True; r['fleet'] = r['position'] = None
        write_json(sp, sdoc); write_json(cp, cdoc)
        if gone:
            write_json(ip, items)
        if pdoc:
            write_json(psp, pdoc)
        stamp = time.strftime('%Y-%m-%d %H:%M')
        for L in done:
            L['applied'] = stamp
        write_json(path, doc)
        print('data/ships.json and computers.json updated.')
        step.done()


def cmd_research_order(args):
    """The research levels in their best order for the fleets (research.json "step" per level): out/research_order.md."""
    d = load(args)
    st = State(d)
    if args.from_plan:
        p = os.path.join(args.out, 'plan.json')
        if not os.path.exists(p):
            sys.exit('No %s yet: run optimize first, or leave out --from-plan.' % p)
        load_dump(st, read_json(p))
    print('Ordering research levels...')
    try:
        picks, now, apart = research_order.plan(d, st, args.steps, log=print)
    except DataError as e:
        sys.exit('Data error: %s' % e)
    fl = sorted(d.admirals)
    pc = lambda x: '%+.2f%%' % (x * 100)
    txt = research_order.stat_text
    L = ['# Research order', '',
         'Made %s for the fleets of %s. Each research level is valued by what it adds to the fleets in the fight '
         'simulation, weighted %s; after each level the others are valued again. '
         'Research costs, times, lab limits and unlock rules are not in the data: the order is by gain per level. '
         'A level you can\'t do yet (lab level, another research first) doesn\'t change much for the lines after it: '
         'take the next one. `"lab_limit"` and `"requires"` in research.json hold one back for good (README).' % (
             time.strftime('%Y-%m-%d %H:%M'), 'out/plan.json' if args.from_plan else 'data/',
             weights_text(d.settings, fl)), '',
         '## Next level of each research', '', 'What one more level gives now, best first.', '']
    L += report.md_table(['Research', 'Level', 'Next level'] + ['F%d' % f for f in fl] + ['Weighted'],
                         [[x['name'], '%d → %d' % (x['level'], x['level'] + 1), txt(x['stat'], x['step'])] +
                          [pc(x['gains'][f]) for f in fl] + [pc(x['weighted'])] for x in now],
                         right=range(3, 4 + len(fl)))
    L += ['', '## Order', '', 'Levels of one research in a row are one line; the fleet columns are what those levels add, '
          'the last column the weighted gain of everything up to there.', '']
    rows = []
    for n, (a, b, k) in enumerate(research_order.merge(picks), 1):
        g = {f: sum(p['gains'][f] for p in picks[picks.index(a):picks.index(b) + 1]) for f in fl}
        rows.append([n, a['name'], '%d → %d' % (a['frm'], b['to']), txt(a['stat'], a['value_from'], b['value_to'])] +
                    [pc(g[f]) for f in fl] + [pc(b['total'])])
    L += report.md_table(['#', 'Research', 'Levels', 'Gives'] + ['F%d' % f for f in fl] + ['Total so far'], rows,
                         right=[0] + list(range(4, 5 + len(fl))))
    if picks:
        L += ['', 'All %d levels: %s; weighted %s.' % (len(picks), ', '.join('F%d %s' % (f, pc(picks[-1]['fleet_total'][f])) for f in fl),
                                                       pc(picks[-1]['total']))]
    if apart:
        L += ['', '## Not in the order', ''] + ['- %s: %s' % x for x in apart]
    os.makedirs(args.out, exist_ok=True)
    md = os.path.join(args.out, 'research_order.md')
    write_text(md, '\n'.join(L) + '\n')
    for a, b, k in research_order.merge(picks)[:10]:
        print('  %s %d → %d (%s), weighted total %s' % (a['name'], a['frm'], b['to'], txt(a['stat'], a['value_from'], b['value_to']), pc(b['total'])))
    print('Wrote %s (%d levels).' % (md, len(picks)))


def cmd_simulate(args):
    d = load(args)
    st = State(d)
    ev = Evaluator(d)
    for k, sc in enumerate(ev.scen):
        fl = ev.fleets_in(k)
        who = 'all fleets' if len(fl) == len(d.admirals) else 'Fleets ' + ', '.join(map(str, fl))
        if ev.replay:
            print('%s (weight %.2g): %s against each of %s, ship against ship (as many of its strongest fleets): each '
                  'fleet\'s damage, in a win times max(1, %g x the fight\'s length now / its length), as a share of the same now: '
                  'every opponent counts the same.' % (sc['name'], ev.wts[k], who, ', '.join(ev.replay.names), ev.replay.win))
            continue
        print('%s (weight %.2g): %s against one opponent of %.2fM strength (%.2g x yours), its fire not wearing down: '
              'each fleet\'s damage before it falls.' % (
                  sc['name'], ev.wts[k], who, ev.foes[k]['strength'] / 1e6, ev.foes[k]['strength'] / our_strength(d)))
    for f in sorted(d.admirals):
        if args.fleet and f != args.fleet:
            continue
        v, det = ev.fleet_value(st, f, detail=True)
        print('\nFleet %d (%s): %s' % (f, d.admirals[f]['admiral'], ', '.join('%s %.3gM damage, %s' % (
            nm, r['damage'] / 1e6, 'still there at the end (%.0f s)' % max(r['life']) if r.get('alive', any(sim.alive))
            else 'wiped at %.0f s' % max(r['life']))
            for nm, sim, r in det)))
        for line in report.fleet_table(d, ev, st, f):
            print(line)


def cmd_calibrate(args):
    d = load(args)
    step = vcs.Step(args, step_words(), fit_files(args)) if not args.holdout else None
    cal = calibrate.run(d, args.out, log=lambda m: None if m.strip().startswith('step') else print(m),
                        holdout=args.holdout, model=args.model, workers=args.workers)
    if step and cal:
        step.done('loss %s, %d reports' % (cal['loss'], len(cal['reports'])))


def cmd_predict(args):
    """The fight reports the calibration hasn't seen yet, as it expects them: the prediction check without fitting."""
    d = load(args)
    step = vcs.Step(args, step_words(), fit_files(args))
    calibrate.predict_new(d, args.out)
    step.done()


def cmd_replay(args):
    """The fight reports with the opponent's loadout fought again ship against ship (nsalib/duel.py), against what
    happened; --fit first fits the rules the reports can't show to them (data/duel.json)."""
    d = load(args)
    reps = duel.with_loadout(d)
    if not reps:
        sys.exit('No fight report has a loadout (data/fights/loadouts/<report>.json): see README.md, "fights/loadouts".')
    step = None
    if args.fit:
        step = vcs.Step(args, step_words(), [duel.rules_path(d)])
        print('Fitting the rules to %d reports (%s), a few minutes...' % (len(reps), ', '.join(r['name'] for r in reps)))
        rules, L = duel.fit(d, log=lambda m: print(m) if args.verbose else None, workers=args.workers)
        write_json(duel.rules_path(d), {
            '_note': 'nsa.py replay --fit: the rules of the ship-against-ship replays (nsalib/duel.py) fitted to the reports '
                     'with a loadout. k_ours, k_theirs: each side\'s fire against what its ships show (the opponent\'s '
                     'research and admirals against ours); front, main, rear: the split of a fleet\'s incoming fire by row '
                     '(the flagship the rest); armor_k, res_hull_k: the constants of armor/(k + armor) and '
                     'resistance/(k + resistance) against hull damage; hit_base: the hit chance at accuracy = evasion; true_dmg: '
                     'true damage every ship has (0: it comes from talents and items, ours in research.json); true_theirs: '
                     'the opponents\' true damage share.',
            'fitted': time.strftime('%Y-%m-%d %H:%M'), 'reports': [r['name'] for r in reps], 'loss': round(L, 4),
            'rules': {k: round(v, 4) for k, v in rules.items()}})
        print('Loss %.3f; kept in data/duel.json.' % L)
    r = duel.rules_of(d)
    fitted = os.path.exists(duel.rules_path(d))
    L = ['# Fight replays, ship against ship', '',
         'Each report with the opponent\'s loadout fought again: our fleets as fought (its setup), the opponent\'s ships '
         'rebuilt from its loadout (bare screen values times its hull\'s research, ours standing in for theirs, the '
         'breakthrough of its level and its enhancements by its stars). Each fleet\'s fire spreads evenly over the other '
         'side\'s living fleets, the expected value of the game\'s random pick each round. "Real" is the report, '
         '"model" the replay; damage is each fleet\'s total, life when its last ship fell (+: still there at the end).', '',
         'Rules: %s%s.' % (', '.join('%s %.3g' % (k, v) for k, v in sorted(r.items())),
                           ' (data/duel.json, fitted to these same reports: in-sample)' if fitted else
                           ' (the game mechanics tab, not fitted: `python nsa.py replay --fit`)'), '']
    for rep in reps:
        x = duel.Replay(d, rep)
        res = x.run(r)
        T = rep['duration_s']
        head = '| | Result | End | Their strength destroyed | ' + ' | '.join('Fleet %d' % f for f in sorted(res['ours'])) + ' |'
        fl = lambda dmg, life, alive: '%.2fM, %.0f s%s' % (dmg / 1e6, life, '+' if alive else '')
        real = '| Real | %s | %d s | %.0f%% | ' % (rep['result'], T, rep['opponent_lost'] / rep['opponent_strength'] * 100) + \
            ' | '.join(fl(rep['fleets'][str(f)]['damage'], rep['fleets'][str(f)]['life'], rep['fleets'][str(f)].get('alive'))
                       for f in sorted(res['ours'])) + ' |'
        model = '| Model | %s | %.0f s | %.0f%% | ' % ('victory' if res['won'] else 'defeat' if res['lost'] else 'time out (defeat)',
                                                    res['end'], res['their_lost'] * 100) + \
            ' | '.join('%s (%+.0f%%)' % (fl(m['damage'], m['life'], m['alive']), (m['damage'] / rep['fleets'][str(f)]['damage'] - 1) * 100)
                       for f, m in sorted(res['ours'].items())) + ' |'
        L += ['## %s' % rep['name'], '', head, '|' + ' :- |' * (4 + len(res['ours'])), real, model]
        if args.mc:
            runs = [x.run(r, mc=True, seed=k) for k in range(args.mc)]
            f1 = sorted(m['ours'][1]['damage'] for m in runs)
            L += ['', '%d model runs with a random target fleet each round, as the game picks: won %d, Fleet 1 damage '
                  '%.2fM-%.2fM (the middle 80%%).' % (args.mc, sum(m['won'] for m in runs), f1[len(f1) // 10] / 1e6,
                                                        f1[len(f1) - 1 - len(f1) // 10] / 1e6)]
        L += ['', 'Loss %.3f.' % x.loss(res), '']
        print('%s: real %s at %d s, %.0f%% destroyed | model %s at %.0f s, %.0f%% | Fleet 1 damage real %.2fM, model %.2fM' % (
            rep['name'], rep['result'], T, rep['opponent_lost'] / rep['opponent_strength'] * 100,
            'victory' if res['won'] else 'defeat' if res['lost'] else 'time out', res['end'], res['their_lost'] * 100,
            rep['fleets']['1']['damage'] / 1e6, res['ours'][1]['damage'] / 1e6))
    os.makedirs(args.out, exist_ok=True)
    write_text(os.path.join(args.out, 'replays.md'), '\n'.join(L) + '\n')
    print('Wrote %s.' % os.path.join(args.out, 'replays.md'))
    if step:
        step.done()


LOADOUT_NOTE = (
    'The opponent\'s fleets as its fleet screens showed them (%s, read by nsa.py import-fight on %s): each ship\'s own '
    'screen: the bare ship, its hull at its level plus its items, without research, enhancements, breakthrough or admiral '
    '(in a fight they have about 2.7x the HP + shield and 3x the DPS). The ships are sorted into the report\'s fleets by '
    'its Smart Analysis lists (opponent_detail), rows from there (copies of one hull in one fleet may be swapped). '
    'components: the item levels by section (engine, weapons, armor, units), left to right, null for an empty slot; '
    'items: the item in each slot, the same way: its catalog name, told by its icon (data/icons.json), "legendary L2" '
    'for a legendary without a name yet (icon_sheets/LegendaryItems names them), else its rarity (epic, blue, common). '
    'weapons: each weapon\'s size and type; hidden_weapons: weapons hidden behind the skill panel (a 7th slot), '
    'counted as copies of the last one. stars: its enhancement stars, counted off the badges in the header.')


def fight_date(files):
    """The day the screens were taken: a capture folder's name (capture-2026-11-30-0000), else its video's or the
    oldest screenshot's date."""
    for f in files:
        m = re.search(r'capture-(\d{4}-\d{2}-\d{2})', f)
        if m:
            return m.group(1)
    vids = [os.path.join(os.path.dirname(f), 'video.mov') for f in files if os.path.exists(os.path.join(os.path.dirname(f), 'video.mov'))]
    return time.strftime('%Y-%m-%d', time.localtime(min(os.path.getmtime(f) for f in (vids or files))))


def import_report(args, d, player, rs, short):
    """A fight report from the report screens among the readings `rs` (nsalib/fightreport.py), written to
    data/fights/ (out/import/ where data/fights/ has it already and no --replace): (report, its problems, where), or
    (None, [], None) without report screens."""
    from nsalib import fightreport, screens
    if not any(fightreport.kind(r) for r in rs.values()):
        return None, [], None
    folders = sorted(set(os.path.dirname(f) for f in rs))
    doc, rounds, probs = fightreport.report(rs, d, fight_date(sorted(rs)), ', '.join(short(f) for f in folders))
    lib = screens.Portraits(args.data)          # the battle screen's portraits: the opponent's admirals
    adm, aprobs, tiles = screens.opponent_admirals(rs, lib, doc['name'])
    if adm:
        doc['opponent_admirals'] = adm
        probs = probs + aprobs
    if tiles:
        lib.save()
        sheet = os.path.join(HERE, 'icon_sheets', 'new_admirals_%s.png' % doc['name'])
        try:
            screens.draw_sheet(tiles, sheet)
            probs.append((None, 'admiral portraits not known yet, on %s: each one\'s name goes into data/portraits.json, '
                                'as the "admiral" of its id (%s); the report keeps "?P1" until then' % (
                                    short(sheet), ', '.join(t['caption'][1:] for t in tiles))))
        except RuntimeError as e:
            probs.append((None, 'the admirals\' sheet: %s' % e))
    path = os.path.join(args.data, 'fights', doc['name'] + '.json')
    rpath = os.path.join(args.data, 'fights', 'rounds', doc['name'] + '.txt')
    where = short(path)
    if os.path.exists(path) and not args.replace:
        path = os.path.join(args.out, 'import', doc['name'] + '.json')
        rpath = os.path.join(args.out, 'import', doc['name'] + '.rounds.txt')
        where = '%s (%s is there already: --replace writes over it)' % (short(path), where)
    if os.path.exists(path):                    # read again (--replace): it keeps the line-up stamped when first read
        old = read_json(path)
        if old.get('setup'):
            doc['setup'] = old['setup']
    os.makedirs(os.path.dirname(path), exist_ok=True)
    os.makedirs(os.path.dirname(rpath), exist_ok=True)
    write_json(path, doc)
    if rounds:
        logs = sorted(os.path.splitext(os.path.basename(f))[0] for f in rs if fightreport.kind(rs[f]) == 'log')
        write_text(rpath, fightreport.rounds_text(doc['name'], rounds, '%s-%s' % (logs[0], logs[-1]) if logs else 'its screens'))
    return doc, probs, where


def cmd_import_fight(args):
    """Fight screens read into data/fights/ (nsalib/screens.py, nsalib/fightreport.py): the fight report from its
    result screen, Smart Analysis and round log, and the opponent's loadout from its fleet screens and ship screens,
    sorted into the fleets of the report. What the reading couldn't settle is listed in out/import.md, to check on
    the images. --learn: the icons of loadouts checked by hand go into data/icons.json."""
    from nsalib import screens
    d = load(args)
    files = screens.image_files(args.images)
    if not files:
        sys.exit('No screenshots (.png, .jpg) in %s.' % ', '.join(args.images))
    try:
        readings = screens.read(files, workers=args.workers)
    except RuntimeError as e:
        sys.exit(str(e))
    lib, tm = screens.Icons(args.data), duel.templates(d)
    folder = os.path.join(args.data, 'fights', 'loadouts')
    groups = screens.by_player(readings)
    plans = []
    for player, rs in groups:
        rep = next((r for r in d.fights if r.get('name') == args.report), None) if args.report else screens.report_for(d, player)
        if args.report and rep is None:
            sys.exit('No fight report %s in data/fights/.' % args.report)
        plans.append((player, rs, rep))
    if args.learn:
        step = vcs.Step(args, step_words(), [lib.path])
        n = 0
        for player, rs, rep in plans:
            lo = d.loadouts.get(rep['name']) if rep else None
            if lo is None:
                print('%s: no loadout in data/fights/loadouts/ to learn from.' % (player or 'screenshots without a fleet screen'))
                continue
            k = screens.learn(lib, rs, lo, tm, d.catalog)
            print('%s: %d new icons from data/fights/loadouts/%s.json.' % (player, k, rep['name']))
            n += k
        if n:
            lib.save()
            print('data/icons.json: %d icons.' % len(lib.icons))
        step.done()
        return
    if not lib.icons:
        print('data/icons.json has no icons yet: every item comes out as its rarity (run --learn on screenshots of a '
              'loadout checked by hand first).')
    written, L = [], ['# Screenshots imported', '',
                      'By `python nsa.py %s`. Each problem names the screenshot to look at; fix the loadout file by hand, '
                      'then `python nsa.py import-fight <the same screenshots> --learn` keeps its item icons for next time.'
                      % step_words(), '']
    step = vcs.Step(args, step_words(), [os.path.join(args.data, 'fights'), os.path.join(args.out, 'import'),
                                         os.path.join(args.out, 'import.md'), lib.path,
                                         os.path.join(args.data, 'portraits.json')])
    n_icons = len(lib.icons)
    today = time.strftime('%Y-%m-%d')
    short = lambda p: os.path.relpath(p) if not os.path.relpath(p).startswith('..') else p
    new_reports = False
    for player, rs, rep in plans:
        made, rprobs, rwhere = import_report(args, d, player, rs, short)
        if made is not None:
            rep = made
            new_reports = new_reports or rwhere.startswith('data')
            print('%s: the fight report (%s, %s s, Fleet 1 %.2fM damage), %d to check -> %s' % (
                made['opponent'], made['result'], made['duration_s'], ((made['fleets'].get('1') or {}).get('damage') or 0) / 1e6,
                len(rprobs), rwhere))
            L += ['## The fight report against %s' % made['opponent'], '', 'Written to %s.' % rwhere, '']
            L += (['To check:', ''] + ['- %s%s' % ('%s: ' % img if img else '', what) for img, what in rprobs]) if rprobs else ['Nothing to check.']
            L += ['']
        doc, probs = screens.loadout(rs, d, lib, rep, tm)
        tiles = doc.pop('_icons', [])
        imgs = sorted(os.path.splitext(os.path.basename(f))[0] for f in rs)
        span = imgs[0] + ('-' + imgs[-1] if len(imgs) > 1 else '')
        nships = sum(len(v) for v in doc['fleets'].values())
        if not nships:
            L += ['## %s (%s)' % (player or '?', span), '', 'No ship screens: nothing written.', '']
            continue
        doc = {'_note': LOADOUT_NOTE % (span, today), 'player': doc['player'], 'seen': fight_date(sorted(rs)), 'fleets': doc['fleets']}
        if rep is None:
            path = os.path.join(args.out, 'import', 'loadout_%s.json' % re.sub(r'\W+', '_', screens.plain(player) or 'unknown'))
            where = 'no fight report against %s in data/fights/: kept in %s until there is one' % (player, short(path))
        else:
            path = os.path.join(folder, rep['name'] + '.json')
            where = short(path)
            if os.path.exists(path) and not args.replace:
                path = os.path.join(args.out, 'import', rep['name'] + '.loadout.json')   # the report's copy is <name>.json
                where = '%s (%s is there already: --replace writes over it)' % (short(path), where)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        write_json(path, doc)
        written.append(path)
        fl = ', '.join('fleet %s %d' % (f, len(v)) for f, v in doc['fleets'].items())
        print('%s (%s): %d ships (%s), %d to check -> %s' % (player, span, nships, fl, len(probs), where))
        L += ['## %s (%s)' % (player or '?', span), '', '%d ships: %s. Written to %s.' % (nships, fl, where), '']
        if tiles:
            sheet = os.path.join(HERE, 'icon_sheets', 'new_%s.png' % (rep['name'] if rep else re.sub(r'\W+', '_', screens.plain(player) or 'x')))
            try:
                screens.draw_sheet(tiles, sheet)
                nums = ', '.join('L%d' % t['number'] for t in tiles)
                print('  %d legendary icons without a name (%s): %s. Name them in icon_sheets/LegendaryItems ("L123 = Russolo GC"), '
                      'then python3 nsa.py name-icons.' % (len(tiles), nums, short(sheet)))
                L += ['Legendary icons without a name: %s, on %s. Name them in icon_sheets/LegendaryItems ("L123 = Russolo GC"), '
                      'then `python3 nsa.py name-icons` writes the names into the loadouts and data/icons.json.' % (nums, short(sheet)), '']
            except RuntimeError as e:
                print('  (the icon sheet: %s)' % e)
        if probs:
            L += ['To check on the images:', ''] + ['- %s%s' % ('%s: ' % img if img else '', what) for img, what in probs]
        else:
            L += ['Nothing to check.']
        L += ['']
    if len(lib.icons) > n_icons:                # the new unnamed icons: the next import knows them by their number
        lib.save()
    if new_reports:                             # the new reports keep the line-up as it is now: fought with it
        stamp_before(load(args))
    os.makedirs(args.out, exist_ok=True)
    write_text(os.path.join(args.out, 'import.md'), '\n'.join(L) + '\n')
    print('Wrote %s.' % os.path.join(args.out, 'import.md'))
    step.done()


def cmd_name_icons(args):
    """The legendary icons named in icon_sheets/LegendaryItems ("L123 = Russolo GC") written in: data/icons.json's
    "legendary L123" icons and every loadout's items of that number; an imported loadout's weapon gets the item's
    type too. A name not in item_catalog.json, or whose section or size doesn't fit the icon, is left out and said."""
    from nsalib import screens
    from nsalib.data import to_json
    d = load(args)
    lib = screens.Icons(args.data)
    named, bad = {}, []
    for no, nm in sorted(lib.names.items(), key=lambda kv: int(kv[0][1:]) if kv[0][1:].isdigit() else 0):
        cn = screens.catalog_name(nm, d.catalog)
        t = d.catalog.get(cn)
        if t is None:
            bad.append('%s = %s: not in item_catalog.json' % (no, nm))
        elif t.rarity != 'legendary':
            bad.append('%s = %s: the catalog has it as %s, not legendary' % (no, nm, t.rarity))
        else:
            named['legendary ' + no] = (cn, t)
    fits = lambda t, sec, size: t.section.lower() == sec and (not size or not t.size or t.size == size)
    icons = []
    for i in lib.icons:
        if i['item'] in named:
            cn, t = named[i['item']]
            if fits(t, i['section'], i.get('size')):
                icons.append((i, cn, t))
            else:
                bad.append('%s = %s: a %s %s, the icon is in %s%s' % (i['item'][10:], cn, t.size, t.section, i['section'],
                                                                      ' (%s)' % i['size'] if i.get('size') else ''))
    folder = os.path.join(args.data, 'fights', 'loadouts')
    files = {}
    for fn in sorted(os.listdir(folder)):
        if not fn.endswith('.json'):
            continue
        path = os.path.join(folder, fn)
        text = open(path, encoding='utf-8').read()
        doc = json.loads(text)
        same = to_json(doc) + '\n' == text             # written by import-fight: written again in full
        n = 0
        for ships in doc['fleets'].values():
            for sh in ships:
                for sec, items in sh.get('items', {}).items():
                    for k, it in enumerate(items):
                        if it in named and fits(named[it][1], sec, None):
                            cn, t = named[it]
                            items[k] = cn
                            n += 1
                            if sec == 'weapons' and same and t.gun and k < len(sh.get('weapons') or []):
                                sh['weapons'][k] = '%s %s' % (sh['weapons'][k].split()[0], t.gun)
        if n:
            files[path] = (doc, same, n, text)
    for b in bad:
        print('Left out: ' + b)
    if not icons and not files:
        print('Nothing to name: no "legendary L..." in data/icons.json or the loadouts has a name in icon_sheets/LegendaryItems yet.')
        return
    print('data/icons.json: %d icons get their names (%s).' % (len(icons), ', '.join(sorted(set('%s = %s' % (i['item'][10:], cn) for i, cn, _ in icons)))))
    for path, (doc, same, n, _) in files.items():
        print('%s: %d items named%s.' % (os.path.relpath(path), n, '' if same else ' (made by hand: its items only, the weapons\' types as they are)'))
    if not confirm(args, 'the names'):
        return
    step = vcs.Step(args, step_words(), [lib.path, folder])
    for i, cn, t in icons:
        i['item'] = cn
        if i['section'] == 'weapons' and t.gun:
            i['gun'] = t.gun
    if icons:
        lib.save()
    for path, (doc, same, n, text) in files.items():
        if same:
            write_json(path, doc)
        else:                                   # only the names, so the file's own layout stays
            for it, (cn, t) in named.items():
                text = text.replace(json.dumps(it), json.dumps(cn, ensure_ascii=False))
            write_text(path, text)
    print('Written.')
    step.done('%d icons, %d loadouts' % (len(icons), len(files)))


def cmd_capture(args):
    """The game window recorded as you go through a fight, then the frames worth reading taken from the video, for
    import-fight (nsalib/screens.py, record and frames). The video stays: `frames` takes them again."""
    record_screens(args, 'capture', 'Go through what to keep: the fight report (its result screen with every fleet '
                   'opened, Smart Analysis and View More, the round log to its end), then the opponent\'s fleet screens and '
                   'each ship (its stats list at the top).', 'python3 nsa.py import-fight %s')


def cmd_capture_spares(args):
    """The game window recorded as you go through your spare items (the ones on no ship), then the frames worth
    reading taken from the video, for import-spares."""
    record_screens(args, 'spares', 'Open the item list with Not Installed ticked and go through each tab (Engine, '
                   'Weapons, Armor, Units, Wafer): scroll slowly so every tile shows in full a moment. Tap each wafer and '
                   'scroll its text down to the end, and tap an item the planner doesn\'t know yet so its details show.',
                   'python3 nsa.py import-spares %s')


def cmd_import_spares(args):
    """Read a recording of your spare items (capture-spares) into data/items.json's spare list. Items and wafers the
    catalog doesn't have yet are added to data/item_catalog.json from their detail panels."""
    from nsalib import screens, spares
    from nsalib.data import parse_item
    from collections import Counter
    files = screens.image_files([args.folder])
    if not files:
        sys.exit('No screenshots in %s.' % args.folder)
    d = load(args)
    cat_path, items_path = os.path.join(args.data, 'item_catalog.json'), os.path.join(args.data, 'items.json')
    catalog, inv = read_json(cat_path), read_json(items_path)
    try:
        rd = screens.read(files)
    except RuntimeError as e:
        sys.exit(str(e))
    src = '%s, %s' % (os.path.relpath(args.folder), time.strftime('%b %-d'))
    got = spares.read_spares([(f, rd[f]) for f in files], catalog, d.settings['stats']['item_growth_per_level'], src)
    if not got['items'] and not got['wafers']:
        sys.exit('No item tiles read in %s: record the item list with Not Installed ticked (capture-spares).' % args.folder)
    new_list, kept = spares.merge(inv.get('spare', []), got, catalog, parse_item, item_label)

    def count(lst):
        c = Counter()
        for t in lst:
            n, lv, k = parse_item(t)
            c[(n, lv)] += k
        return c
    old, now = count(inv.get('spare', [])), count(new_list)
    print('Read %d spare items (%s), against %d in data/items.json:' % (
        sum(now.values()), ', '.join(s for s in spares.ORDER if s in got['seen']), sum(old.values())))
    changes = 0
    for k in sorted(set(old) | set(now), key=lambda k: new_list.index(next(t for t in new_list if count([t]).get(k)))
                    if now[k] else len(new_list)):
        if old[k] != now[k]:
            changes += 1
            lab = item_label(k[0], k[1])
            print('  %s %s' % ('+' if not old[k] else '-' if not now[k] else ' ',
                                lab + (' ×%d' % now[k] if not old[k] and now[k] > 1 else '') if not old[k] or not now[k] and old[k] == 1
                                else '%s: %d → %d' % (lab, old[k], now[k])))
    if not changes:
        print('  no changes')
    # a benched ship holds nothing in the game (you take everything off a ship you bench): what the data has on one is
    # in the recording already, so it goes
    benched = {n: lst for n, lst in inv.get('ships', {}).items() if lst and n in d.ships and not d.ships[n].start_fleet}
    for n, lst in sorted(benched.items()):
        print('Benched %s emptied (its items are in the recording): %s' % (n, ', '.join(lst)))
    for k, v in got['new'].items():
        print('New in item_catalog.json: %s — %s' % (k, v.get('_note', '')))
    for n in got['notes'] + kept:
        print('Note: ' + n)
    for n in got['skipped']:
        print('Skipped: ' + n)
    if not changes and not got['new'] and not benched:
        return
    cat2 = spares.add_to_catalog(catalog, got['new'])
    inv2 = dict(inv)
    inv2['spare'] = new_list
    if benched:
        inv2['ships'] = {n: lst for n, lst in inv.get('ships', {}).items() if n not in benched}
    import tempfile
    tmp = tempfile.mkdtemp(prefix='nsa_spares_')
    try:
        shutil.copytree(args.data, os.path.join(tmp, 'data'))
        write_json(os.path.join(tmp, 'data', 'items.json'), inv2)
        write_json(os.path.join(tmp, 'data', 'item_catalog.json'), cat2)
        Data(os.path.join(tmp, 'data'))
    except DataError as e:
        sys.exit('Nothing written: the data would then have a problem: %s' % e)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    if not confirm(args, 'the spare list into data/items.json%s' % (' and %d new item(s) into data/item_catalog.json'
                                                                    % len(got['new']) if got['new'] else '')):
        return
    step = vcs.Step(args, step_words(), [items_path, cat_path])
    write_json(items_path, inv2)
    if got['new']:
        write_json(cat_path, cat2)
    print('data/items.json holds the spare list read (%d items)%s.' % (
        sum(now.values()), '; data/item_catalog.json the new ones' if got['new'] else ''))
    step.done('%d changes to the spare list%s%s' % (changes, ', %d new in the catalog' % len(got['new']) if got['new'] else '',
                                                    ', benched %s emptied' % ', '.join(sorted(benched)) if benched else ''))


def record_screens(args, prefix, what, after):
    """Record the game window into photos/<prefix>-<date and time>/ (or args.folder) until Ctrl+C or args.minutes, then
    take the frames worth reading from the video. It only looks: you tap and scroll (no input is sent to the game)."""
    from nsalib import screens
    folder = args.folder or os.path.join(HERE, 'photos', time.strftime(prefix + '-%Y-%m-%d-%H%M'))
    short = os.path.relpath(folder) if not os.path.relpath(folder).startswith('..') else folder
    video = os.path.join(folder, screens.VIDEO)
    vshort = os.path.join(short, screens.VIDEO)
    print('Recording the game window into %s.\n%s Pause a moment on each screen. It only looks: you tap and scroll.'
          % (vshort, what))
    try:
        ok = screens.record(video, minutes=args.minutes or 0)
    except RuntimeError as e:
        sys.exit(str(e))
    if ok is None:
        sys.exit('macOS doesn\'t let this app record the screen yet. System Settings > Privacy & Security > Screen & System '
                 'Audio Recording: switch on the app you run nsa.py from (Visual Studio Code, or Terminal), quit and '
                 'reopen it, then run this again.')
    if not ok:
        sys.exit('The game\'s window isn\'t on the screen: open Nova Space Armada (not minimised), then run this again.')
    print('Taking the frames from the video...')
    got = screens.frames(video, folder, per_second=args.per_second)
    print('%d screens saved in %s (the video stays there: python3 nsa.py frames %s takes them again).' % (len(got), short, vshort))
    if got:
        print('Next: ' + after % short)


def cmd_frames(args):
    """The frames worth reading taken (again) from a recording of the game window."""
    from nsalib import screens
    folder = args.folder or os.path.join(os.path.dirname(os.path.abspath(args.video)), time.strftime('frames-%H%M%S'))
    short = os.path.relpath(folder) if not os.path.relpath(folder).startswith('..') else folder
    try:
        got = screens.frames(args.video, folder, per_second=args.per_second)
    except RuntimeError as e:
        sys.exit(str(e))
    print('%d screens saved in %s.' % (len(got), short))
    if got:
        print('Next: python3 nsa.py import-fight %s' % short)


def fit_files(args):
    """What calibrate and predict write: the calibration, the predictions and the fight reports' setups."""
    return [os.path.join(args.data, f) for f in ('calibration.json', 'predictions.json', 'fights')] + \
           [os.path.join(args.out, f) for f in ('calibration.md', 'predictions.md')]


def cmd_undo(args):
    """Take back the last step a command made: a new commit that reverses it (git keeps both)."""
    top = vcs.root(args.data)
    if not top:
        sys.exit('%s is not in a git repository: nothing to undo.' % args.data)
    last = vcs.last_step(top, [r for r in (vcs.rel(top, p) for p in (args.data, args.out)) if r])
    if not last:
        sys.exit('The last change to data/ and out/ is not a step of nsa.py, or it was undone already. "git log '
                 '--oneline" lists the commits; "git revert <hash>" takes back any one of them.')
    h, msg = last
    title = msg.splitlines()[0]
    st = vcs.git(top, 'show', '--stat', '--format=%h %ad%n%B', '--date=format:%Y-%m-%d %H:%M', h)
    print(st.stdout.rstrip())
    if not confirm(args, 'the undo of "%s"' % title):
        return
    r = vcs.git(top, 'revert', '--no-commit', h)
    if r.returncode != 0:
        vcs.git(top, 'revert', '--abort')
        sys.exit('git could not take it back:\n%s\nCommit or undo your own changes in data/ and out/ first (git status).'
                 % (r.stderr or r.stdout).strip())
    vcs.git(top, 'commit', '-q', '-m', vcs.UNDO + title)
    print('Taken back: "%s". data/ and out/ are as they were before it.' % title)


def cmd_status(args):
    """What is waiting: lists with lines not applied, a plan not applied, fight reports the calibration hasn't seen,
    changes git doesn't have yet."""
    from nsalib.report import _numbers
    d = load(args)
    pr = State(d).problems()
    print('Data: %d ships, %d fight reports; %s.' % (len(d.ships), len(d.fights),
                                                    '%d problems (python nsa.py check lists them)' % len(pr) if pr else 'no problems'))
    cal = d.calibration
    used = [r['name'] for r in d.fights if r.get('use_for_calibration')]
    if cal:
        new = [n for n in used if n not in cal.get('reports', {})]
        print('Calibration: %s (%s opponent, %d reports)%s' % (cal['fitted'], cal['enemy'].get('model', 'pool'),
                                                               len(cal.get('reports', {})),
              '; not in it yet: %s (python nsa.py predict shows what it expects of them, calibrate fits them).' % ', '.join(new)
              if new else '.'))
    else:
        print('Calibration: none (python nsa.py calibrate).')
    pp = os.path.join(d.folder, 'predictions.json')
    if os.path.exists(pp):
        rows = read_json(pp).get('predictions', [])
        if rows:
            print('Predictions: %d, the result right in %d (out/predictions.md).' % (
                len(rows), sum(1 for r in rows if r['won'][0] == r['won'][1])))
    waiting = []
    mp_ = os.path.join(args.out, 'plan_moves.json')
    if os.path.exists(mp_):
        pl = read_json(mp_)
        n = len(pl.get('hulls', [])) + len(pl.get('items', []))
        if n and not pl.get('applied'):
            waiting.append('out/plan.md (made %s): %d hull moves and %d item moves, not applied: once you\'ve made them, '
                           'python nsa.py apply-plan' % (pl.get('made', '?'), len(pl['hulls']), len(pl['items'])))
    for f, cmd in (('upgrades.json', 'apply-upgrades'), ('admiral_upgrades.json', 'apply-admirals'),
                   ('admiral_upgrades.prev.json', 'apply-admirals --prev'), ('computer_plan.json', 'apply-computers')):
        p = os.path.join(args.out, f)
        if not os.path.exists(p):
            continue
        doc = read_json(p)
        open_ = [L['n'] for L in doc.get('lines', []) if not L.get('applied')]
        if open_:
            waiting.append('out/%s (made %s): lines %s not applied: the ones you\'ve done, python nsa.py %s <numbers>' % (
                f.replace('.json', '.md'), doc.get('made', '?'), _numbers(open_), cmd))
    undated = [r['ship'] for r in d.readouts if not r.get('date') and r.get('ship') in d.ships and not d.ships[r['ship']].destroyed]
    if undated:
        waiting.append('data/readouts.json: %d readouts without a date, which check leaves out: retake them, with the day '
                       '(README, "readouts.json")' % len(undated))
    print('Waiting:' if waiting else 'Waiting: nothing; every list in out/ is applied.')
    for w in waiting:
        print('  ' + w)
    top = vcs.root(args.data)
    if not top:
        print('git: %s is not in a repository.' % args.data); return
    rel = [vcs.rel(top, p) for p in (args.data, args.out)]
    ch = vcs.pending(top, [r for r in rel if r])
    data_ch = [c for c in ch if c.startswith(rel[0] + '/')]
    out_ch = [c for c in ch if not c.startswith(rel[0] + '/')]
    if data_ch:
        print('git: changed in data/ since the last commit (by hand?): %s. "git diff data" shows them; the next command '
              'that writes keeps them as their own commit.' % ', '.join(c[len(rel[0]) + 1:] for c in data_ch))
    if out_ch:
        print('git: %d files in out/ changed since the last commit (new reports).' % len(out_ch))
    r = vcs.git(top, 'rev-list', '--count', '@{u}..HEAD')
    if r and r.returncode == 0 and r.stdout.strip() != '0':
        print('git: %s commits not pushed yet: git push.' % r.stdout.strip())
    last = vcs.git(top, 'log', '-1', '--format=%h %ad %s', '--date=format:%Y-%m-%d %H:%M')
    if last and last.returncode == 0:
        print('git: last commit %s' % last.stdout.strip())


def load_ranks(out):
    """Hull standings from out/ship_ranks.json (python rank_ships.py), or None."""
    p = os.path.join(out, 'ship_ranks.json')
    return read_json(p)['hulls'] if os.path.exists(p) else None


def write_plan(d, ev, start, best, out, title='Fleet plan', filled=False):
    s = Search(d, ev, start)
    best.clear_bench()                          # a benched ship holds nothing in the game: its items go to the spares
    s.prune(best)
    s.better_copies(best)                       # Fleet 1's better copies back, the spares' better copies in (no fight)
    os.makedirs(out, exist_ok=True)
    md = report.plan_markdown(d, ev, s, start, best, title)
    write_text(os.path.join(out, 'plan.md'), md)
    report.write_state_files(d, best, out, 'plan_')
    save_resume(start, best, out, md=True, filled=filled)
    write_json(os.path.join(out, 'plan_moves.json'),
               dict({'_note': 'The moves of plan.md, for "python nsa.py apply-plan": it makes them on the data as it is then. '
                              'applied: when apply-plan wrote them.', 'made': time.strftime('%Y-%m-%d %H:%M')},
                    **report.plan_moves(start, best)))
    return s.objective(best)


def save_resume(start, best, out, md=False, filled=False):
    """out/plan.json alone, in a moment: the fleets the next optimize goes on from. start: what it checks before going
    on from them; md: plan.md shows these fleets (write_plan), else it is from an earlier find; filled: the pool fill
    has run on them (the next run doesn't fill again)."""
    os.makedirs(out, exist_ok=True)
    write_text(os.path.join(out, 'plan.json'), json.dumps(dict(dump(best), start=dump(start), md=md, filled=filled)))


def data_mtime(folder):
    m = 0
    for root, _, files in os.walk(folder):
        for f in files:
            if f != 'calibration.json':
                m = max(m, os.path.getmtime(os.path.join(root, f)))
    return m


def resume_plan(d, start, out):
    """The fleets of out/plan.json to go on from, if it was made from the fleets the data has now; else (None, why)."""
    p = os.path.join(out, 'plan.json')
    if not os.path.exists(p):
        return None, None
    try:
        doc = read_json(p)
        if 'start' in doc:
            if doc['start'] != json.loads(json.dumps(dump(start))):
                return None, 'out/plan.json was made from other fleets or items than data/ has now (applied, or edited since)'
        elif set(doc['loc']) != set(str(k) for k in start.loc) or set(doc['level']) != set(start.level):
            return None, 'out/plan.json was made from other items or ships than data/ has now'
        st = start.copy()
        load_dump(st, doc)
    except (DataError, KeyError, TypeError, ValueError) as e:
        return None, 'out/plan.json can\'t be read (%s)' % e
    if st.problems():
        return None, 'out/plan.json doesn\'t fit the data now (%s)' % st.problems()[0]
    short = tank_breaks(d, start, st)
    if short:
        return None, 'out/plan.json takes defence off tanks (%s; tanks_keep_defence)' % short[0]
    st.md = doc.get('md', True)                 # plan.md shows these fleets (False: optimize was stopped before writing it)
    st.filled = doc.get('filled', False)        # the pool fill has run on them
    return st, None


def cmd_optimize(args):
    while True:
        d = load(args)
        start = State(d)
        pr = start.problems()
        if pr:
            print('Fix these first (python nsa.py check):'); [print('  ' + p) for p in pr]; return
        ev = Evaluator(d)
        s0 = Search(d, ev, start)
        t0 = time.time(); mt = data_mtime(args.data)
        best_sc, best = s0.score(start), None
        base_sc = ref = best_sc                 # ref: what the next plan is compared with (Search.recount)

        unwritten = [False]                     # best is in out/plan.json, but plan.md is from an earlier find
        filled = [False]                        # the pool fill has run on best

        def flog(m, verbose=False):
            if args.verbose or not verbose:
                print(m, flush=True)

        def take(obj, dmp, what='better plan', full=True, md=False):
            """A better plan: into out/plan.json at once, then (full) plan.md and the rest (write_plan: trimming the
            moves that gain little takes minutes, one fight per changed item). md: plan.md shows it already."""
            nonlocal best, best_sc, ref
            best_sc, ref = obj, s0.recount(ref, obj)
            best = start.copy(); load_dump(best, dmp)
            save_resume(start, best, args.out, md=md, filled=filled[0])
            unwritten[0] = not md
            gains = ', '.join('F%d %+.2f%%' % (f, (obj[f] / s0.base[f] - 1) * 100) for f in s0.fleets)
            print('[%5.0f s] %s: %s (weighted %+.3f)' % (time.time() - t0, what, gains, s0.weighted(best_sc) - s0.weighted(base_sc)), flush=True)
            if full and not md:
                write_plan(d, ev, start, best, args.out, filled=filled[0])
                unwritten[0] = False

        if not args.fresh:                      # go on from the plan found so far (stopped with Ctrl+C before)
            plan, why = resume_plan(d, start, args.out)
            if plan is not None and s0.f1_repair(plan):     # made before f1_down: its better copies back into Fleet 1
                plan.md = False
            short = s0.f1_short(plan) if plan is not None else []
            if short:
                plan, why = None, 'out/plan.json leaves %s less tough (%+.1f%%) with items gone from Fleet 1 ' \
                    '(fleet1_keeps_defence)' % (short[0][0], (short[0][1] / short[0][2] - 1) * 100)
            if plan is not None:
                sc = s0.score(plan)
                if s0.better(ref, sc):
                    filled[0] = plan.filled
                    take(sc, dump(plan), 'going on from out/plan.json', full=False, md=plan.md)   # plan.md: at the next find
                else:
                    print('out/plan.json is no better than the current fleets (by the scoring now): starting from them.')
            elif why:
                print(why + ': starting from the current fleets.')
        stopped = False
        if not args.no_fill and not filled[0]:
            cur = best.copy() if best is not None else start.copy()
            print('Pool fill: Fleet 1 picks first from all the items, then Fleet 2 from what is left, and so on to Fleet %d '
                  '(%d workers, a few minutes a pass; Ctrl+C stops it and keeps what it has)...' % (max(s0.fleets), args.workers), flush=True)
            judge = None
            try:
                judge = FillJudge(args.data, args.workers)
                s0.pool_fill(cur, evaluate=judge, log=flog)
                filled[0] = True
            except KeyboardInterrupt:
                cur = getattr(s0, 'fill_safe', cur); stopped = True
                print('\nStopped: keeping the moves the fill has made so far.', flush=True)
            finally:
                if judge:
                    judge.close()
            sc = s0.score(cur)
            if s0.better(ref, sc):
                take(sc, dump(cur), 'pool fill' + (', stopped' if stopped else ''), full=False)
            else:
                print('The pool fill found nothing better than %s.' % ('out/plan.json' if best is not None else 'the current fleets'))
                if best is not None:
                    save_resume(start, best, args.out, md=not unwritten[0], filled=filled[0])
        procs = []; changed = False
        if not stopped:
            print('Searching with %d worker%s%s. Ctrl+C stops; the best plan so far is always in %s%s.' % (
                args.workers, 's' if args.workers > 1 else '', ' for %g minutes' % args.minutes if args.minutes else '',
                os.path.join(args.out, 'plan.md'), ', and the next run goes on from it (--fresh: from the current fleets)'))
            ctx = mp.get_context('spawn')
            q = ctx.Queue()
            from_dump = dump(best) if best is not None else None
            procs = [ctx.Process(target=explore_worker, daemon=True,
                                 args=(args.data, 1000 + i, from_dump, args.minutes, q, (i, args.workers) if args.workers > 1 else None))
                     for i in range(args.workers)]
            for p in procs:
                p.start()
            last_tick = 0
            try:
                if unwritten[0] and filled[0]:          # the fill's plan, while the workers search from it
                    print('Writing %s for the fill (the search goes on meanwhile)...' % os.path.join(args.out, 'plan.md'), flush=True)
                    write_plan(d, ev, start, best, args.out, filled=True)
                    unwritten[0] = False
                while any(p.is_alive() for p in procs) or not q.empty():
                    try:
                        kind, seed, obj, dmp = q.get(timeout=2)
                    except queue.Empty:
                        kind = None
                    if kind == 'best' and s0.better(ref, obj):
                        take(obj, dmp)
                    if time.time() - last_tick > 60:
                        last_tick = time.time()
                        print('[%5.0f s] searching...' % (time.time() - t0), flush=True)
                    if args.watch and time.time() - t0 > 5 and data_mtime(args.data) != mt:
                        print('Data changed: restarting with the new data.'); changed = True
                        break
            except KeyboardInterrupt:
                # the workers got the Ctrl+C too: each sends the fleets after the last move it kept (Ctrl+C again: don't
                # wait). Only out/plan.json is written meanwhile; plan.md once, below.
                print('\nStopped: taking what the workers found since their last report (up to 30 s)...', flush=True)
                try:
                    stop = time.time() + 30
                    while time.time() < stop and (any(p.is_alive() for p in procs) or not q.empty()):
                        try:
                            kind, seed, obj, dmp = q.get(timeout=0.5)
                        except queue.Empty:
                            continue
                        if kind == 'best' and s0.better(ref, obj):
                            take(obj, dmp, 'found before the stop', full=False)
                except KeyboardInterrupt:
                    pass
            finally:
                for p in procs:
                    p.terminate()
        if unwritten[0]:
            md = os.path.join(args.out, 'plan.md')
            print('Writing %s: trimming the moves that gain little, a few minutes (Ctrl+C skips it: out/plan.json has '
                  'the plan, and the next run goes on from it and writes plan.md)...' % md, flush=True)
            try:
                write_plan(d, ev, start, best, args.out, filled=filled[0])
            except KeyboardInterrupt:
                print('\nSkipped: %s is from an earlier find; out/plan.json has the newest.' % md)
                return
        if best is None:
            write_plan(d, ev, start, start.copy(), args.out, filled=filled[0])
            print('No better plan found; %s lists the current fleets.' % os.path.join(args.out, 'plan.md'))
        else:
            print('Best plan: %s (moves to make at the top, then the fleets).' % os.path.join(args.out, 'plan.md'))
        if not changed:
            return


def parse_fleets(text, d):
    """'2-5' or '2,3,5' -> [2, 3, 4, 5] (fleets data/admirals.json has)."""
    out = set()
    for part in text.split(','):
        a, _, b = part.strip().partition('-')
        out |= set(range(int(a), int(b or a) + 1))
    bad = sorted(out - set(d.admirals))
    if bad:
        sys.exit('No fleet %s in data/admirals.json.' % ', '.join(map(str, bad)))
    return sorted(out)


def cmd_upgrades(args):
    d = load(args)
    st = State(d)
    before, shown, old = [], [], None
    if args.redo_from:
        jp = os.path.join(args.out, 'upgrades.json')
        if not os.path.exists(jp):
            sys.exit('No %s to plan again from.' % jp)
        old = read_json(jp)
        before = [L for L in old['lines'] if L['n'] < args.redo_from]
        if len(before) != args.redo_from - 1 or args.redo_from > len(old['lines']) + 1:
            sys.exit('upgrades.json has lines 1-%d: --redo-from takes 2-%d.' % (len(old['lines']), len(old['lines']) + 1))
        args.from_plan = old.get('from_plan')
    if args.from_plan:
        p = os.path.join(args.out, 'plan.json')
        if not os.path.exists(p):
            sys.exit('No %s yet: run optimize first, or leave out --from-plan.' % p)
        load_dump(st, read_json(p))
    ev = Evaluator(d)
    budget = {r: getattr(args, r) for r in upgrades.RES if getattr(args, r) is not None}
    if old and not budget:
        budget = dict(old['budget'])
    if budget:
        for r in upgrades.RES:
            budget.setdefault(r, 0)
    which = {'items': 'item', 'hulls': 'hull'}.get(args.only, 'both')
    if not budget and which == 'both':
        sys.exit('Give your budget (--fluid, --hyperfluid, --cube, --hypercube, and Molten Alloy with --alloy-weapons, '
                 '--alloy-engine, --alloy-units, --alloy-armor, --alloy-common), or --only items / --only hulls for a ranking.')
    rp = os.path.join(args.out, 'ship_ranks.json')
    ranks = load_ranks(args.out) if not args.no_ranks else None
    if ranks:
        print('Hull level-ups favour hulls by their ship ranking (%s, rank_favor %s in settings.json).' % (rp, d.settings['upgrades'].get('rank_favor', 0)))
    md = os.path.join(args.out, 'upgrades.md')
    base = None
    if before:                                # the kept lines you haven't applied yet: as if done, for the plan
        base = {f: max(ev.fleet_value(st, f), 1e-9) for f in d.admirals}
        for L in before:
            if not L.get('applied') and not upgrades.replay(d, st, L):
                sys.exit('Line %d: %s has no %s %d now: apply-upgrades the lines you have done, or plan again '
                         'without --redo-from.' % (L['n'], L['ship'], L['item'], L['from']))
        if os.path.exists(md):
            with open(md, encoding='utf-8') as f:
                shown = report.still_listed(d, f.read(), before)
        print('Keeping lines 1-%d (%d still listed in upgrades.md), planning again from %d...' % (
            len(before), len(shown), args.redo_from))
    else:
        print('Planning upgrades...')
    steps = args.steps or (100000 if budget else 200)   # with a budget: until it runs out
    fleets = parse_fleets(args.fleets, d) if args.fleets else None
    if args.optimize:
        print('With optimize\'s item moves (each with the levels it may buy)%s%s: this takes hours.' % (
            '' if args.no_hull_moves else ' and hull moves (bench hulls also levelled)',
            ' for Fleets %s' % ', '.join(map(str, fleets)) if fleets else ''))
    workers = args.workers if args.workers is not None else max(1, (os.cpu_count() or 2) - 1)
    lazy = args.lazy if args.lazy is not None else (18 if args.optimize else 0)
    if workers > 1:
        print('Valuing on %d processes%s.' % (workers, ', lazily (the %d best out-of-date candidates again after each pick, '
              'all every %d picks)' % (lazy, args.full_every) if lazy else ''))
    picks = upgrades.plan(d, ev, st, budget or None, steps, which, log=print, ranks=ranks,
                          spent=[L['cost'] for L in before], base=base, fleets=fleets, optimize=args.optimize,
                          workers=workers, lazy=lazy, full_every=args.full_every, hulls=not args.no_hull_moves)
    os.makedirs(args.out, exist_ok=True)
    write_text(md, report.upgrades_markdown(d, picks, budget, upgrades.hull_weights(d, ranks) if ranks else None,
                                            before, shown, args.redo_from))
    lines = [dict({'n': k, 'kind': p['kind'], 'ship': p['ship'], 'item': p['item'], 'from': p['from'], 'to': p['to'],
                   'cost': {r: v for r, v in p['cost'].items() if v}, 'fleet': p['fleet'], 'gain': round(p['gain'], 9)},
                  **({'into': p['into']} if p['kind'] == 'convert' else
                     dict({'out': p['out'], 'out_level': p['out_level']}, **({'src': p['src']} if p.get('src') else {}))
                     if p['kind'] in ('fit', 'move') else
                     {k: p[k] for k in ('move', 'places', 'was', 'filled', 'benched', 'others')} if p['kind'] == 'ship' else {}),
                  **({'package': p['package']} if p.get('package') else {}))
             for k, p in enumerate(upgrades.merge(picks), len(before) + 1)]
    lines = before + lines
    write_json(os.path.join(args.out, 'upgrades.json'),
               {'_note': 'The list in upgrades.md, for "python nsa.py apply-upgrades": applied marks the lines already written into the data.',
                'made': time.strftime('%Y-%m-%d %H:%M'), 'from_plan': bool(args.from_plan), 'budget': budget, 'lines': lines})
    print('Wrote %s and upgrades.json' % os.path.join(args.out, 'upgrades.md'))


def cmd_apply_upgrades(args):
    """Write lines of out/upgrades.json that you've done in the game into data/items.json and data/ships.json."""
    from nsalib.edit import Edits, parse_lines
    path = os.path.join(args.out, 'upgrades.json')
    if not os.path.exists(path):
        sys.exit('No %s: run "python nsa.py upgrades ..." first (the same budget gives the same list again).' % path)
    doc = read_json(path)
    lines = doc['lines']
    def show(L):
        what = '%s %s %d → %d' % (L['ship'], L['item'], L['from'], L['to']) if L['kind'] == 'item' else \
               '%s %s %d → %s %d' % (L['ship'], L['item'], L['from'], L['into'], L['to']) if L['kind'] == 'convert' else \
               '%s %s %s from %s for %s' % (L['ship'], L['item'], L['from'] if L['from'] == L['to'] else
                                            '%d → %d' % (L['from'], L['to']), L.get('src') or 'spare',
                                            item_label(L['out'], L['out_level'])) \
               if L['kind'] == 'fit' else \
               '%s %s from %s, for %s (move)' % (L['ship'], item_label(L['item'], L['from']) if L['from'] == L['to'] else
                                                '%s → %d' % (item_label(L['item'], L['from']), L['to']),
                                                L.get('src') or 'spare', upgrades.move_out(L)) \
               if L['kind'] == 'move' else upgrades.ship_text(L) + ' (hull move)' if L['kind'] == 'ship' else \
               '%s hull %d → %d' % (L['ship'], L['from'], L['to'])
        return '%3d. %-52s %s' % (L['n'], what, ('applied ' + L['applied']) if L.get('applied') else '')
    if not args.lines:
        print('The list from %s%s:' % (doc.get('made', '?'), ' (made from out/plan.json)' if doc.get('from_plan') else ''))
        for L in lines:
            print(show(L))
        print('Give the numbers you have done: python nsa.py apply-upgrades 1-5,8   (or "all").')
        return
    try:
        want = parse_lines(args.lines, len(lines))
    except ValueError as e:
        sys.exit(str(e))
    d = load(args)
    ed = Edits(d)
    spent = {}; done = []; failed = []
    for k in want:
        L = lines[k - 1]
        if L.get('applied') and not args.again:
            print('%3d. already applied on %s (--again to apply it once more)' % (k, L['applied'])); continue
        if L['kind'] == 'item':
            ok, msg = ed.item(L['ship'], L['item'], L['from'], L['to'])
        elif L['kind'] == 'convert':
            ok, msg = ed.convert(L['ship'], L['item'], L['from'], L['into'], L['to'])
        elif L['kind'] == 'fit':
            ok, msg = ed.fit(L['ship'], L['item'], L['from'], L['to'], L['out'], L['out_level'])
        elif L['kind'] == 'move':
            ok, msg = ed.move_line(L['ship'], L['item'], L['from'], L['to'], L.get('out'), L.get('out_level'), L.get('src'))
        elif L['kind'] == 'ship':
            ok, msg = ed.ship_line(L)
        else:
            ok, msg = ed.hull(L['ship'], L['from'], L['to'])
        print('%3d. %s%s' % (k, msg, '' if ok else '  -> not applied'))
        if ok:
            done.append(L)
            for r, v in L['cost'].items():
                spent[r] = spent.get(r, 0) + v
        else:
            failed.append(k)
    files = ed.changed_files()
    if failed:
        print('Not applied: %s. Fix the data or use set-level for what you actually did.' % ', '.join(map(str, failed)))
    if not done or not confirm(args, 'these into %s' % (files or 'out/upgrades.json (marked applied)')):
        return
    step = vcs.Step(args, step_words())
    stamp = time.strftime('%Y-%m-%d %H:%M')
    if ed.save():
        print('%s updated. These lines cost %s.' % (files, upgrades.amounts(spent) or 'nothing'))
        names.sync(args.data, args.out)
    else:
        print('Nothing to change in the data; the lines are marked applied.')
    for L in done:
        L['applied'] = stamp
    write_json(path, doc)
    step.done('cost: %s' % (upgrades.amounts(spent) or 'nothing'))


def cmd_set_level(args):
    """One level change done in the game: an item ("Gemini GRG 12", or "Capricornus GRG 14 ×3" for three copies) or a hull."""
    from nsalib.edit import Edits
    from nsalib.data import parse_item
    d = load(args)
    ed = Edits(d)
    if args.item:
        n, lv, k = parse_item(args.item)
        if lv is None:
            sys.exit('Give the item with its current level, as items.json writes it: "Gemini GRG 12".')
        ok, msg = ed.item(args.ship, n, lv, args.to, k)
    else:
        ok, msg = ed.hull(args.ship, None, args.to)
    print(msg)
    if not ok:
        sys.exit(1)
    files = ed.changed_files()
    if files and confirm(args, 'this into %s' % files):
        step = vcs.Step(args, step_words())
        ed.save()
        print('%s updated.' % files)
        names.sync(args.data, args.out)
        step.done()


def cmd_fit(args):
    """Set base evd/acu and, where the Hulls tab doesn't give it, the hull's resistance from the readouts."""
    d = load(args)
    if not d.readouts:
        sys.exit('No readouts in data/readouts.json: see README.md, "New hulls and readouts".')
    path = os.path.join(args.data, 'ships.json')
    doc = read_json(path)
    rows = {r['name']: r for r in doc['ships']}
    n_fit = 0
    undated = []
    for r in d.readouts:
        n = r['ship']
        if args.ship and n not in args.ship:
            continue
        if n not in d.ships:
            print('readouts.json: unknown ship %s' % n); continue
        if not r.get('date'):                    # fitted to today's research and enhancements, it would be fitted wrong
            undated.append(n); continue
        s = d.ships[n]
        if s.hull_lv1[0] <= 0:
            print('%s: no hull_lv1 in ships.json, skipped' % n); continue
        row = rows[n]
        for _ in range(3):                       # base evd/acu and resistance feed each other's in-fleet values
            o = RO.fit(d, r)
            b = row.setdefault('base', {})
            for k in ('evd', 'acu'):
                if k in o:
                    b[k] = o[k]
            if 'wr' in o:
                row['hull_lv1']['wr'] = round(o['wr'], 4)
            d.ships[n] = type(s)(row, d.stats); s = d.ships[n]
        v, t, diff, a = RO.compare(d, r)
        n_fit += 1
        msg = '  '.join('%s %s/%s' % x[:3] for x in diff)
        if 'wr' in o and not o.get('wr_ok'):
            msg += '  (no hull resistance gives all three shown values%s)' % (
                ' inside the Hulls tab value' if s.raw.get('hull_wr_shown') else '')
        print('fitted %-26s %s' % (n, msg or 'all shown values match'))
    if undated:
        print('Not fitted, their readouts have no "date" (so not what they were read with; retake them, or give one the '
              'day it was read if research, enhancements and admiral rows are as they were then): %s.'
              % ', '.join(dict.fromkeys(undated)))
    if n_fit and confirm(args, 'these %d ships into data/ships.json' % n_fit):
        step = vcs.Step(args, step_words())
        RO.stamp(d)
        write_json(path, doc)
        print('Updated %d ships in ships.json.' % n_fit)
        step.done()


def dismantle(d, ships_doc, items, names, destroy=False):
    """Take the ships `names` apart in the ships.json doc and move their items in the items.json doc to spare: the hull
    leaves its fleet and stays as a spare hull the planner can place again. destroy: the hull is gone too, marked
    destroyed (it stays in ships.json for old fight reports, never placed). Returns the items moved."""
    from collections import Counter
    from nsalib.data import parse_item, item_label, SECTIONS
    cnt, moved = Counter(), []
    for txt in items.get('spare', []):
        n, lv, k = parse_item(txt)
        cnt[(n, lv)] += k
    for r in ships_doc['ships']:
        if r['name'] not in names:
            continue
        if destroy:
            r['destroyed'] = True
        r['fleet'] = r['position'] = None
        for txt in items.get('ships', {}).pop(r['name'], []):
            n, lv, k = parse_item(txt)
            cnt[(n, lv)] += k
            moved.append(txt)
    def order(k):
        t = d.catalog[k[0]]
        return SECTIONS.index(t.section), t.rarity == 'reactor', k[0], -(k[1] or 0)
    items['spare'] = [item_label(n, lv, c) for (n, lv), c in sorted(cnt.items(), key=lambda x: order(x[0]))]
    return moved


def cmd_dismantle(args):
    """Ships you dismantled in the game: their items go to spare, the hull stays as a spare hull. As the destroy
    command: hulls you destroyed, which the planner no longer uses."""
    d = load(args)
    bad = [n for n in args.ships if n not in d.ships]
    if bad:
        sys.exit('No ship %s in ships.json' % ', '.join(repr(n) for n in bad))
    sp, ip = os.path.join(args.data, 'ships.json'), os.path.join(args.data, 'items.json')
    doc, items = read_json(sp), read_json(ip)
    placed = [r['name'] for r in doc['ships'] if r['name'] in args.ships and r.get('fleet')]
    destroy = args.cmd == 'destroy'
    last = sorted({d.ships[n].hull for n in args.ships} - {s.hull for n, s in d.ships.items()
                                                           if n not in args.ships and not s.destroyed}) if destroy else []
    if last:                                 # computers.json keep_one_of_each (Dec 20): you keep one of each ship
        print('That destroys your last %s: you keep one of each ship (computers.json keep_one_of_each).' % ', '.join(last))
        if not confirm(args, 'it anyway (destroying the last %s)' % ', '.join(last)):
            return
    moved = dismantle(d, doc, items, set(args.ships), destroy)
    print('%s %s; to spare: %s.' % ('Destroying' if destroy else 'Dismantling', ', '.join(args.ships), ', '.join(moved) or 'no items'))
    if not confirm(args, 'this into data/items.json and data/ships.json'):
        return
    step = vcs.Step(args, step_words())
    stamp_before(d)                          # the fight reports without a setup keep the line-up they were fought with
    write_json(ip, items); write_json(sp, doc)
    step.done()
    if placed:
        print('%s left %s fleet: run optimize again.' % (', '.join(placed), 'its' if len(placed) == 1 else 'their'))


def cmd_apply(args):
    """Make out/plan_moves.json's moves on the data, once you've made them in the game: each hull to its planned
    position, each item from its ship to the next (the copy that was levelled since, if it was), hulls the plan takes out
    of a fleet dismantled. What you changed since optimize ran (levels, new items) stays."""
    from nsalib.edit import Edits
    from nsalib.data import parse_item
    from collections import Counter
    mp = os.path.join(args.out, 'plan_moves.json')
    if not os.path.exists(mp):
        sys.exit('No %s: run optimize first (plans made before Nov 28 2026 don\'t list their moves; run it again).' % mp)
    plan = read_json(mp)
    if plan.get('applied') and not args.again:
        sys.exit('This plan (made %s) was applied on %s. --again applies it once more.' % (plan.get('made', '?'), plan['applied']))
    d = load(args)
    keep = set(args.keep_items or [])
    bad = [n for n in keep if n not in d.ships]
    if bad:
        sys.exit('--keep-items: no ship %s in ships.json' % ', '.join(repr(n) for n in bad))
    ed = Edits(d)
    failed, hull_bad, item_bad = [], 0, 0
    print('The plan made %s: %d hull moves, %d item moves.' % (plan.get('made', '?'), len(plan['hulls']), len(plan['items'])))
    for h in plan['hulls']:
        r = ed.rows.get(h['ship'])
        now = [r.get('fleet'), r.get('position')] if r and r.get('fleet') else None
        ok, msg = ed.place(h['ship'], h['to'])
        if ok and now != h['from']:
            msg += ' (it was at %s, the plan has it at %s)' % ('Fleet %d %s' % tuple(now) if now else 'the bench',
                                                              'Fleet %d %s' % tuple(h['from']) if h['from'] else 'the bench')
        print('  hull  %s%s' % (msg, '' if ok else '  -> not made'))
        if not ok:
            failed.append(msg); hull_bad += 1
    skipped = 0
    for m in plan['items']:
        if m['from'] in keep or m['to'] in keep:
            skipped += 1; continue
        name, lv, _ = parse_item(m['item'])
        ok, msg = ed.move(name, lv, m['from'], m['to'])
        if not ok or '(now level' in msg:
            print('  item  %s%s' % (msg, '' if ok else '  -> not made'))
        if not ok:
            failed.append(msg); item_bad += 1
    if skipped:
        print('  %d item moves to or from %s left out (--keep-items).' % (skipped, ', '.join(sorted(keep))))
    planned = {h['ship']: h['to'] for h in plan['hulls']}
    gone = [n for n, to in planned.items() if to is None and d.ships[n].start_fleet]
    # out of its fleet: dismantled, its items to the spares; any other benched hull too (an older plan may send items to
    # one, but in the game you take everything off a ship you bench)
    stripped = ed.strip_bench()
    to_spare = [x for n in gone for x in stripped.get(n, [])]
    other = {n: v for n, v in stripped.items() if n not in gone}
    if other:
        print('  benched hulls emptied into the spares: %s' % '; '.join('%s (%s)' % (n, ', '.join(v)) for n, v in sorted(other.items())))
    items, ships = ed.docs()
    # the result as the planner reads it: slots, energy, positions, leadership
    import tempfile
    tmp = tempfile.mkdtemp(prefix='nsa_apply_')
    try:
        shutil.copytree(args.data, os.path.join(tmp, 'data'))
        write_json(os.path.join(tmp, 'data', 'items.json'), items)
        write_json(os.path.join(tmp, 'data', 'ships.json'), ships)
        try:
            after = Data(os.path.join(tmp, 'data'))
            problems = State(after).problems()
        except DataError as e:
            problems = [str(e)]
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    n_items = len(plan['items']) - skipped
    print('Made: %d of %d hull moves, %d of %d item moves%s.' % (
        len(plan['hulls']) - hull_bad, len(plan['hulls']), n_items - item_bad, n_items,
        '' if not gone else '; dismantled %s (to spare: %s)' % (', '.join(gone), ', '.join(to_spare) or 'no items')))
    if problems:
        print('The data would then have these problems:')
        for x in problems:
            print('  ' + x)
        if not args.force:
            sys.exit('Nothing written. Fix the data (or the moves you made differently), or --force to write it anyway.')
    if not confirm(args, 'the plan\'s moves into data/items.json and data/ships.json'):
        return
    step = vcs.Step(args, step_words())
    from nsalib.calibrate import stamp_setups
    stamp_setups(d, State(d))                 # the fight reports keep the line-up they were fought with
    write_json(ed.items_path, items)
    write_json(ed.ships_path, ships)
    plan['applied'] = time.strftime('%Y-%m-%d %H:%M')
    write_json(mp, plan)
    def count(lst):
        c = Counter()
        for txt in lst:
            n, lv, k = parse_item(txt)
            c[(n, lv)] += k
        return c
    stale = sorted({r['ship'] for r in d.readouts if r['ship'] in ed.touched_items and r['ship'] not in gone and
                    count(r.get('items', [])) != count(items.get('ships', {}).get(r['ship'], []))})
    print('data/items.json and data/ships.json now hold the plan%s.' % (' (%d moves not made: see above)' % len(failed) if failed else ''))
    if stale:
        print('Readouts taken with other items, to retake when you can: ' + ', '.join(stale))
    names.sync(args.data, args.out)
    step.done('%d hull moves, %d item moves%s' % (len(plan['hulls']), n_items, '; not made: ' + '; '.join(failed) if failed else ''))


def cmd_rename(args):
    """Name the copies of each hull by their levels (nsalib/names.py), in data/ and out/."""
    m = names.level_names(read_json(os.path.join(args.data, 'ships.json'))['ships'])
    if not m:
        print('Every ship name matches its level already.'); return
    print('To match their levels: ' + ', '.join('%s → %s' % kv for kv in sorted(m.items())))
    if confirm(args, 'the new names into data/ and out/'):
        step = vcs.Step(args, step_words())
        names.rename(args.data, args.out, m)
        step.done()


def main():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(errors='replace', line_buffering=True)   # each line at once, also into a pipe (tee)
        except Exception:
            pass
    ap = argparse.ArgumentParser(description='Nova Space Armada fleet planner')
    ap.add_argument('--data', default=DATA, help='data folder (default: data)')
    ap.add_argument('--out', default=OUT, help='output folder (default: out)')
    sub = ap.add_subparsers(dest='cmd', required=True)
    def asks(p):
        p.add_argument('-y', '--yes', action='store_true', help='write without asking first')
    def commits(p):
        p.add_argument('--no-commit', action='store_true', help='don\'t keep this step as a git commit')
    def writes(p):
        asks(p); commits(p)
    p = sub.add_parser('check', help='check the data files and compare the model with data/readouts.json')
    p.add_argument('--all', action='store_true', help='list every readout that differs, also the near ones')
    p.add_argument('--close', type=float, default=0.003, help='share that counts as near (default 0.003 = 0.3%%)')
    p.add_argument('--undated', action='store_true', help='compare the readouts without a date too (with today\'s data)')
    commits(p)
    p = sub.add_parser('simulate', help='fight simulation of the current fleets')
    p.add_argument('--fleet', type=int)
    p = sub.add_parser('calibrate', help='fit the opponent model to data/fights/*.json')
    p.add_argument('--holdout', metavar='N|NAMES', help='a test: fit without the newest N reports (or these, comma-separated), '
                   'predict them and write out/holdout_<model>.md; data/calibration.json stays')
    p.add_argument('--model', choices=calibrate.MODELS, help='the opponent model (default: settings.json enemy.opponent_model)')
    p.add_argument('--workers', type=int, help='processes fighting the reports in parallel (default: all cores but one)')
    commits(p)
    p = sub.add_parser('predict', help='the fight reports the calibration has not seen yet, as it expects them (out/predictions.md)')
    commits(p)
    p = sub.add_parser('replay', help='the reports with an opponent loadout fought again ship against ship (out/replays.md)')
    p.add_argument('--fit', action='store_true', help='first fit the rules the reports can\'t show to them (data/duel.json)')
    p.add_argument('--mc', type=int, metavar='N', help='also N runs with a random target fleet each round, as the game')
    p.add_argument('--workers', type=int, help='processes for --fit (default: all cores but one)')
    p.add_argument('--verbose', action='store_true', help='show the fit\'s steps')
    commits(p)
    p = sub.add_parser('import-fight', help='read fight screenshots: the opponent\'s loadout from its fleet and ship screens '
                       '(data/fights/loadouts/, out/import.md)')
    p.add_argument('images', nargs='+', help='the screenshots, or folders of them (taken in order: a fleet screen, its ships\' screens)')
    p.add_argument('--report', help='the fight report they belong to (default: the newest against the player the fleet screens show)')
    p.add_argument('--replace', action='store_true', help='write over a loadout data/fights/loadouts/ has already')
    p.add_argument('--learn', action='store_true', help='keep the item icons of the loadouts as data/fights/loadouts/ has them '
                   '(after checking them by hand) in data/icons.json')
    p.add_argument('--workers', type=int, default=8, help='screenshots read at a time (default 8)')
    commits(p)
    p = sub.add_parser('name-icons', help='write the legendary icons named in icon_sheets/LegendaryItems ("L123 = Russolo GC") '
                       'into data/icons.json and the loadouts')
    writes(p)
    p = sub.add_parser('capture', help='record the game window as you go through a fight report and the opponent\'s '
                       'fleets, then take its screens from the video (photos/capture-<date>/), for import-fight')
    p.add_argument('folder', nargs='?', help='where to save the video and the screens (default photos/capture-<date and time>/)')
    p.add_argument('--minutes', type=float, help='stop after this many minutes (default: at Ctrl+C)')
    p.add_argument('--per-second', type=float, default=4, help='looks a second at the video for new screens (default 4)')
    p = sub.add_parser('capture-spares', help='record the game window as you go through your spare items, then take its '
                       'screens from the video (photos/spares-<date>/), for import-spares')
    p.add_argument('folder', nargs='?', help='where to save the video and the screens (default photos/spares-<date and time>/)')
    p.add_argument('--minutes', type=float, help='stop after this many minutes (default: at Ctrl+C)')
    p.add_argument('--per-second', type=float, default=10, help='looks a second at the video for new screens (default 10: '
                   'a wafer\'s text scrolled through needs them)')
    p = sub.add_parser('import-spares', help='read a recording of your spare items (capture-spares) into data/items.json\'s '
                       'spare list; items and wafers the catalog lacks go into data/item_catalog.json')
    p.add_argument('folder', help='the screens, e.g. photos/spares-<date>/')
    writes(p)
    p = sub.add_parser('frames', help='take the screens from a recording of the game window again (nsa.py capture\'s video)')
    p.add_argument('video', help='the video, e.g. photos/capture-<date>/video.mov')
    p.add_argument('folder', nargs='?', help='where to save them (default a new frames-<time>/ beside the video)')
    p.add_argument('--per-second', type=float, default=4, help='looks a second at the video for new screens (default 4)')
    sub.add_parser('status', help='what is waiting: lists not applied, a plan not applied, new fight reports, git')
    p = sub.add_parser('undo', help='take back the last step a command made (its git commit)')
    asks(p)
    sub.add_parser('bonuses', help='research, talents, manuals and admiral leadership, with levels and totals')
    p = sub.add_parser('research-order', help='which research level to do next, in order, for the fleets')
    p.add_argument('--steps', type=int, help='at most this many levels (default: all that help)')
    p.add_argument('--from-plan', action='store_true', help='for the fleets of out/plan.json instead of the current ones')
    p = sub.add_parser('optimize', help='search for better line-ups and fittings')
    p.add_argument('--minutes', type=float, default=0, help='stop after this many minutes (default: run until Ctrl+C)')
    p.add_argument('--workers', type=int, default=max(1, (os.cpu_count() or 2) - 1))
    p.add_argument('--watch', action='store_true', help='restart when a data file changes')
    p.add_argument('--fresh', action='store_true', help='start from the current fleets, not from the plan out/plan.json '
                   'holds (optimize goes on from it when it was made from the data as it is)')
    p.add_argument('--no-fill', action='store_true', help='skip the pool fill (Fleet 1 picks first from all items, then '
                   'Fleet 2, ...) that runs before the search on fleets it hasn\'t run on yet')
    p.add_argument('--verbose', action='store_true', help='show each move the pool fill keeps')
    p = sub.add_parser('upgrades', help='what to level next')
    for r in upgrades.RES:
        p.add_argument('--' + r.replace('_', '-'), dest=r, type=float, help='%s you have' % upgrades.LABEL[r])
    p.add_argument('--only', choices=['items', 'hulls'])
    p.add_argument('--steps', type=int, help='at most this many level-ups (default: until the budget runs out; 200 '
                   'for a ranking without budget)')
    p.add_argument('--from-plan', action='store_true', help='start from out/plan.json instead of the current fleets')
    p.add_argument('--no-ranks', action='store_true', help='ignore out/ship_ranks.json: hull level-ups by fleet gain alone')
    p.add_argument('--redo-from', type=int, metavar='N', help='keep lines before N of out/upgrades.json (as done, their '
                   'costs paid) and plan the rest again with its budget, e.g. after a rule changed')
    p.add_argument('--optimize', action='store_true', help='also optimize\'s item moves (every slot against every item '
                   'free to take: spares, lower fleets, the same fleet), each with the levels it may buy, judged with the '
                   'level-ups by gain per price; takes hours')
    p.add_argument('--no-hull-moves', action='store_true', help='with --optimize: no hull moves (by default hulls '
                   'trade places, go to empty positions and come in from the bench, as in optimize)')
    p.add_argument('--fleets', help='only these fleets get upgrades and moves, e.g. 2-5 (the others stay as they are)')
    p.add_argument('--workers', type=int, help='processes that value the candidates (default: all cores but one; 1: '
                   'one by one)')
    p.add_argument('--lazy', type=int, metavar='N', help='after a pick, value again only the N best out-of-date '
                   'candidates of that fleet and any new ones (default 18 with --optimize, else 0: all, the exact list)')
    p.add_argument('--full-every', type=int, default=10, metavar='K', help='with --lazy: value all candidates again '
                   'every K picks (default 10)')
    for nm in ('admirals-upgrade', 'admirals_upgrade'):
        p = sub.add_parser(nm, help='best skill and formation upgrades per admiral: admirals-upgrade Jane=500 Elena=200' if nm == 'admirals-upgrade' else None)
        p.add_argument('budget', nargs='*', metavar='ADMIRAL=PACKS', help='Memory Expansion Packs per admiral (default: memory in admirals.json)')
        for r in admiral_plan.SHARED:
            p.add_argument('--' + r, type=float, help='%s you have (default: enough)' % admiral_plan.LABEL[r])
        p.add_argument('--from-plan', action='store_true', help='plan for the fleets of out/plan.json')
    p = sub.add_parser('apply-plan', help='make the moves of out/plan.md on the data, once you have made them in the game')
    p.add_argument('--force', action='store_true', help='write even if the result has problems (python nsa.py check)')
    p.add_argument('--again', action='store_true', help='apply a plan that is marked applied once more')
    p.add_argument('--keep-items', nargs='+', metavar='SHIP', help='ships whose item moves you skipped: no item moves to '
                   'or from them')
    writes(p)
    p = sub.add_parser('apply-admirals', help='write lines of out/admiral_upgrades.md you have done into data/admirals.json')
    p.add_argument('lines', nargs='?', help='line numbers, e.g. 1-3, or all; without it, the list and what is applied')
    p.add_argument('--again', action='store_true', help='apply a line even if it is marked applied')
    p.add_argument('--prev', action='store_true', help='the lines of admiral_upgrades.prev.json, the list before the last '
                   'admirals-upgrade run, kept when it had lines not applied')
    writes(p)
    p = sub.add_parser('apply-computers', help='write steps of out/computer_plan.md you have done into data/')
    p.add_argument('lines', nargs='?', help='step numbers, e.g. 1-2, or all; without it, the list and what is applied')
    p.add_argument('--again', action='store_true', help='apply a step even if it is marked applied')
    writes(p)
    p = sub.add_parser('dismantle', help='ships you dismantled in the game: their items go to spare, the hull stays a spare')
    p.add_argument('ships', nargs='+', metavar='SHIP', help='ship names as in ships.json')
    writes(p)
    p = sub.add_parser('destroy', help='hulls you destroyed in the game: the planner no longer uses them')
    p.add_argument('ships', nargs='+', metavar='SHIP', help='ship names as in ships.json')
    writes(p)
    p = sub.add_parser('apply-upgrades', help='write lines of out/upgrades.md you have done in the game into the data')
    p.add_argument('lines', nargs='?', help='line numbers, e.g. 1-5,8, or all; without it, the list and what is applied')
    p.add_argument('--again', action='store_true', help='apply a line even if it is marked applied')
    writes(p)
    p = sub.add_parser('set-level', help='write one level-up into the data: set-level SHIP ["ITEM LEVEL"] NEW_LEVEL')
    p.add_argument('ship', help='ship name as in ships.json, or spare for a spare item')
    p.add_argument('item', nargs='?', help='the item with its current level, as items.json writes it: "Gemini GRG 12" ("... ×2" for two copies)')
    p.add_argument('to', type=int, help='the new level')
    writes(p)
    p = sub.add_parser('rename-hulls', help='name copies of one hull by their levels (set-level, apply-upgrades and apply-plan do it too)')
    writes(p)
    p = sub.add_parser('fit-readouts', help='set base evasion, accuracy and hull resistance from data/readouts.json')
    p.add_argument('--ship', nargs='*', help='only these ships (default: every readout)')
    writes(p)
    args = ap.parse_args()
    {'check': cmd_check, 'bonuses': cmd_bonuses, 'admirals-upgrade': cmd_admirals_upgrade, 'admirals_upgrade': cmd_admirals_upgrade, 'simulate': cmd_simulate, 'calibrate': cmd_calibrate, 'optimize': cmd_optimize,
     'upgrades': cmd_upgrades, 'research-order': cmd_research_order, 'fit-readouts': cmd_fit, 'apply-plan': cmd_apply, 'dismantle': cmd_dismantle, 'destroy': cmd_dismantle, 'apply-admirals': cmd_apply_admirals, 'apply-computers': cmd_apply_computers, 'apply-upgrades': cmd_apply_upgrades,
     'set-level': cmd_set_level, 'rename-hulls': cmd_rename, 'predict': cmd_predict, 'replay': cmd_replay, 'import-fight': cmd_import_fight, 'name-icons': cmd_name_icons, 'capture': cmd_capture, 'capture-spares': cmd_capture_spares, 'import-spares': cmd_import_spares, 'frames': cmd_frames, 'status': cmd_status,
     'undo': cmd_undo}[args.cmd](args)


if __name__ == '__main__':
    main()
