"""A fight report read from its screens (nsa.py import-fight): the result screen, Smart Analysis and the round log,
as data/fights/<date>_<opponent>.json and data/fights/rounds/<same>.txt.

The readings come from tools/shot (nsalib/screens.py). Each screen kind is a list that scrolls, and a frame shows a
stretch of it, so the stretches are put together: a fleet's line ("Fleet 2  Strength Destroyed: 1,57M"), then its
ships ("Troy(Main)  1 / 1 [0]"); a frame's ships above its first fleet line belong to the fleet before it.
  - Result screen ("Victory" / "Lose"; a sparring's "Sparring Completed" says neither: the side with no ships left
    lost): per side its name, strength, ships left, strength destroyed and lost; per fleet the strength it destroyed
    and, opened, its ships with their rows and whether they were left.
  - Smart Analysis, Data Display, View More, Fleet Data: per fleet of ours and per ship its "Damage Dealt" (hull and
    shield) and "Time of Survival", one list per choice of the column.
  - Battle Report: per round and fleet hit, "00:05:26 The Fleet 3 of Crownstec has received 74,26K damage (66,87K
    absorbed)"; ours are the lines of our name."""
import difflib, os, re

from .screens import number, text

ROWS = ('Flagship', 'Front', 'Main', 'Rear')
SHIP = re.compile(r"^[^A-Za-z]*([A-Za-z][\w'\- .]*?)\s*\(\s*(Flagship|Front|Main|Rear)\s*\)\s*(.*)$")
CLOCK = re.compile(r'^(\d{1,2}):(\d{2}):(\d{2})\s')
ENTRY = re.compile(r"^(\d{1,2}):(\d{2}):(\d{2})\s+The\s+\S+\s*(\d+)\s*of\s+(.+?)\s+has received\s+([\d.,]+\s*[KkMm]?)\s*damage"
                   r"(?:\s*\(\s*([\d.,]+\s*[KkMm]?)\s*absorbed)?")
HALF = 1180                     # the result screen's two sides (reference pixels): ours left, theirs right


def kind(r):
    """'result', 'analysis' (Smart Analysis' fleet lists), 'summary' (its first page) or 'log' (Battle Report)."""
    t = text(r)
    if 'Total ships' in t and 'Strength' in t:
        return 'result'
    if 'Smart Analysis' in t and 'Fleet Name' in t:
        return 'analysis'
    if 'Smart Analysis' in t and 'Data Display' in t:
        return 'summary'
    if 'Battle Report' in t and 'received' in t:   # an entry, not the sparring screen's "Battle Report" button
        return 'log'
    return None


def _num(t):
    t = (t or '').strip().lstrip('-').replace(' ', '')
    return number(t)


def _ship(t):
    """'Troy(Main) 1 / 1 [0]' -> ('Troy', 'Main', '1 / 1 [0]')."""
    m = SHIP.match(t.strip())
    return (m.group(1).strip(), m.group(2), m.group(3).strip()) if m else None


def _same(a, b):
    """Two ship lines the same: name (read a little differently) and row."""
    return a[1] == b[1] and (a[0] == b[0] or difflib.SequenceMatcher(None, a[0].lower(), b[0].lower()).ratio() >= 0.8)


def _join(slices, size=None):
    """A fleet's whole list from the stretches frames show of it: (items, from its start, to its end). Stretches
    overlap: each is placed where it agrees with what's there (two items, or one where it can only be one). size: the
    fleet's number of ships, if known: a stretch at the list's end that doesn't overlap goes after what's there when it
    fills it up exactly."""
    slices = sorted(slices, key=lambda s: (not s[1], -len(s[0])))
    base, start, end = list(slices[0][0]), slices[0][1], slices[0][2]
    for items, s0, e0 in slices[1:]:
        if not items:
            continue
        best = None
        for off in range(-len(items) + 1, len(base) + 1):
            if start and off < 0 or s0 and off != 0:
                continue
            ov = [(base[off + i], x) for i, x in enumerate(items) if 0 <= off + i < len(base)]
            if not ov or not all(_same(a[:2], b[:2]) for a, b in ov):
                continue
            if len(ov) < min(2, len(items), len(base)) and not s0:
                continue
            if best is None or len(ov) > best[1]:
                best = (off, len(ov))
        if best is None:
            if e0 and start and not end and size and len(base) + len(items) == size:
                base += list(items)
                end = True
            continue
        off = best[0]
        if off < 0:
            base = items[:-off] + base
            off = 0
        for i, x in enumerate(items):
            if off + i >= len(base):
                base.append(x)
        start = start or s0
        end = end or (e0 and off + len(items) >= len(base))
    return base, start, end


def _columns(frames, split, value_x=None, sort=None, orphans=None):
    """Per side ('L' / 'R', or 'L' only without split): the fleets' lines in order, with what each frame read as
    their value, and each fleet's ships, put together from all frames: ({side: [(fleet line, [value text])]},
    {side: {fleet index: [ship, ...]}}); a ship is (name, row, value text). The fleets' order is how their lines
    stand above one another in the frames, or with sort (a fleet line's values -> a number) largest first: Smart
    Analysis sorts its fleets by the column chosen. A frame's ships above its first fleet line go to the fleet before
    that line; with orphans ({}), they go to orphans[side] instead, as (ships, the fleet index before it or None,
    whether a fleet line ends them), and so do a frame's ships with no fleet line at all (its fleet's line scrolled
    out of view): the fleet before isn't known when a fleet's line was never seen."""
    seqs = {}                                   # side -> [this frame's lines as items, top to bottom]
    for r in frames:
        sides = {}
        for l in r['lines']:
            side = 'R' if split and l[1] >= split else 'L'
            sides.setdefault(side, []).append(l)
        for side, lines in sides.items():
            seq = []
            for row in _rows(lines):
                left = [l for l in row if l[1] < (value_x or 1e9)]
                t = ' '.join(l[4] for l in sorted(left, key=lambda l: l[1])).strip()
                vals = ' '.join(l[4] for l in sorted(row, key=lambda l: l[1]) if value_x and l[1] >= value_x)
                m = re.match(r'^(Fleet|Flotte|Flota|Flotta)\s*(\d+)', t) or \
                    re.match(r'^(?![•◆♦·\-–—\s])(.{1,20}?)\s+Strength Destroyed', t)     # not the totals' "• Strength ..."
                sh = _ship(t)
                um = None if value_x else re.match(r'^Strength Destroyed:?\s*([\d.,]+\s*[KM]?)', t)
                if sh:
                    seq.append(('S', sh[0], sh[1], vals or sh[2]))
                elif m and ('Strength Destroyed' in t + vals or value_x):
                    seq.append(('H', t.split('Strength')[0].strip(), vals or t))
                elif um:                        # a fleet line with its label not read: by its value, below
                    seq.append(('U', um.group(1), t))
            seqs.setdefault(side, []).append(seq)
    heads, lists = {}, {}
    for side, frs in seqs.items():
        names = []                              # the fleets' lines, and which stands above which
        above = set()
        for seq in frs:
            hs = [it[1] for it in seq if it[0] == 'H']
            ids = []
            for h in hs:
                k = next((i for i, n in enumerate(names) if _fleet_same(n, h)), None)
                if k is None:
                    names.append(h)
                    k = len(names) - 1
                ids.append(k)
            above |= {(a, b) for a, b in zip(ids, ids[1:]) if a != b}
        order, left = [], list(range(len(names)))
        while left:                             # each next: one no other left one stands above (ties: first seen)
            k = next((k for k in left if not any((j, k) in above for j in left if j != k)), left[0])
            order.append(k)
            left.remove(k)
        vals = {k: [] for k in range(len(names))}
        for seq in frs:
            for it in seq:
                if it[0] == 'H':
                    vals[next(i for i, n in enumerate(names) if _fleet_same(n, it[1]))].append(it[2])
        if sort:
            topo = {k: i for i, k in enumerate(order)}
            order.sort(key=lambda k: (-(sort(vals[k]) or 0), topo[k]))
        rank = {k: i for i, k in enumerate(order)}
        sdv = {k: _value(v, _destroyed) for k, v in vals.items()}
        def known(it):                          # a fleet line without its label: the one fleet of that value, else
            if it[0] != 'U':                    # a line of no known fleet ('X'), which still ends the fleet above
                return it
            ks = [k for k, v in sdv.items() if v is not None and v == _num(it[1])]
            return ('H', names[ks[0]], it[2]) if len(ks) == 1 else ('X',)
        frs = [[known(it) for it in seq] for seq in frs]
        parts = {}
        for seq in frs:
            cur, items, s0 = None, [], False
            def close(fleet, items, s0, e0):
                if fleet is not None and fleet >= 0 and items:
                    parts.setdefault(fleet, []).append(([(it[1], it[2], it[3]) for it in items], s0, e0))
            for it in seq:
                if it[0] == 'X':
                    close(cur, items, s0, True)
                    cur, items, s0 = -1, [], False
                elif it[0] == 'H':
                    k = next(i for i, n in enumerate(names) if _fleet_same(n, it[1]))
                    if cur is None and items:   # above the frame's first fleet line: the fleet before it
                        prev = [j for j in order if rank[j] == rank[k] - 1]
                        if orphans is not None:
                            orphans.setdefault(side, []).append(
                                ([(x[1], x[2], x[3]) for x in items], rank[prev[0]] if prev else None, True))
                        else:
                            close(prev[0] if prev else None, items, False, True)
                    elif items:
                        close(cur, items, s0, True)
                    cur, items, s0 = k, [], True
                else:
                    items.append(it)
            if cur is None and items and orphans is not None:
                orphans.setdefault(side, []).append(([(x[1], x[2], x[3]) for x in items], None, False))
            else:
                close(cur, items, s0, False)
        heads[side] = [(names[k], vals[k]) for k in order]
        lists[side] = {rank[k]: sl for k, sl in parts.items()}
    return heads, lists


def _destroyed(text):
    """The number in a fleet line's "Strength Destroyed: 223K", or None."""
    m = re.search(r'Strength Destroyed:?\s*([\d.,]+\s*[KM]?)', text)
    return _num(m.group(1)) if m else None


def _lists(parts, sizes=None):
    """{fleet index: its stretches} -> {fleet index: its whole list}; sizes: {fleet index: its number of ships}."""
    return {k: _join(sl, (sizes or {}).get(k))[0] for k, sl in parts.items()}


def _value(vals, parse):
    """Of what frames read for one line, the value most of them agree on (one read badly in a frame is outvoted)."""
    got = [v for v in (parse(x) for x in vals) if v is not None]
    return max(set(got), key=lambda v: (got.count(v), -got.index(v))) if got else None


def _fleet_no(name, k):
    """A fleet's number: the one in its name ("Fleet 3", "Flotte 3"), else its place in the list."""
    m = re.search(r'(\d+)\s*$', name)
    return int(m.group(1)) if m else k + 1


def _head_same(a, b):
    """Two fleet names (or player names) the same, read a little differently; "Fleet 1" and "Fleet 2" aren't."""
    da, db = re.findall(r'\d+', a), re.findall(r'\d+', b)
    if (da or db) and da != db:
        return False
    return a == b or difflib.SequenceMatcher(None, a.lower(), b.lower()).ratio() >= 0.85


LABEL_NO = re.compile(r'^(\D{1,8}?)\s*(\d+)$')


def _fleet_same(a, b):
    """Two fleet lines of one side the same fleet: _head_same, or both a short word and the same number. A fleet
    label in a script the OCR doesn't know comes out different from frame to frame while its number reads right
    (DKING, Dec 10: "舰队 2" as "AЛ.BA 2", "НЛВА 2", "ÁM BA 2", "ARBA 2" ..., 14 fleets for 5)."""
    if _head_same(a, b):
        return True
    ma, mb = LABEL_NO.match(a.strip()), LABEL_NO.match(b.strip())
    return bool(ma and mb and ma.group(2) == mb.group(2))


def _rows(lines, tol=18):
    rows = []
    for l in sorted(lines, key=lambda l: (l[0] + l[2]) / 2):
        mid = (l[0] + l[2]) / 2
        if rows and abs(mid - rows[-1][0]) <= tol:
            rows[-1][1].append(l)
        else:
            rows.append([mid, [l]])
    return [r[1] for r in rows]


def result(frames, hulls=()):
    """The result screen: {'result', 'us'/'them': {'name', 'strength', 'ships_left', 'ships', 'destroyed', 'lost',
    'fleets': [{'name', 'destroyed', 'ships': [(hull, row, left)]}]}}. Without "Victory" or "Lose" on it (a sparring:
    "Sparring Completed"), the result is the side with no ships left losing."""
    out = {'result': None}
    for r in frames:
        t = text(r)
        if out['result'] is None:
            out['result'] = 'victory' if re.search(r'\bVictory\b', t) else 'defeat' if re.search(r'\b(Lose|Defeat)\b', t) else None
        for side, key in (('L', 'us'), ('R', 'them')):
            d = out.setdefault(key, {})
            lines = [l for l in r['lines'] if (l[1] >= HALF) == (side == 'R')]
            for row in _rows(lines):
                s = ' '.join(l[4] for l in sorted(row, key=lambda l: l[1]))
                if 'name' not in d:
                    m = re.match(r'^\s*(\([^)]*\)\s*\S+)\s*$', s)
                    if m and row[0][0] < 260:
                        d['name'] = m.group(1).replace(' ', '')
                m = re.search(r'([\d.,]+\s*[KM])\s*\[\s*-?\s*([\d.,]+\s*[KM])\s*\]', s)
                if m and 'strength' not in d and row[0][0] < 340:
                    d['strength'] = _num(m.group(1))
                m = re.search(r'Total ships:?\s*(\d+)\s*/\s*(\d+)', s)
                if m:
                    d['ships_left'], d['ships'] = int(m.group(1)), int(m.group(2))
                m = re.search(r'^\W*Strength Destroyed:?\s*([\d.,]+\s*[KM]?)\s*$', s)
                if m and row[0][0] < 540:
                    d['destroyed'] = _num(m.group(1))
                m = re.search(r'Strength Lost:?\s*-?\s*([\d.,]+)', s)
                if m:
                    d['lost'] = _num(m.group(1))
    if out['result'] is None:                   # no word for it ("Sparring Completed"): the side left with no ships lost
        a, b = out.get('us', {}).get('ships_left'), out.get('them', {}).get('ships_left')
        if a is not None and b is not None and (a == 0) != (b == 0):
            out['result'] = 'defeat' if a == 0 else 'victory'
    heads, parts = _columns(frames, HALF)
    lists = {side: _lists(p) for side, p in parts.items()}
    for side, key in (('L', 'us'), ('R', 'them')):
        fl = []
        for k, (name, vals) in enumerate(heads.get(side, [])):
            sd = lambda v: (lambda m: _num(m.group(1)) if m else None)(re.search(r'Strength Destroyed:?\s*([\d.,]+\s*[KM]?)', v))
            ships = []
            for hull, row, v in lists.get(side, {}).get(k, []):
                c = re.search(r'(\d+)\s*/\s*(\d+)', v)
                ships.append((_hull(hull, hulls), row, bool(c and c.group(1) != '0')))
            fl.append({'name': name, 'destroyed': _value(vals, sd), 'ships': ships})
        out.setdefault(key, {})['fleets'] = fl
    return out


def _within(items, ships):
    """Every ship of items (name, row, ...) is one of ships, each used once (names read a little differently)."""
    left = list(ships)
    for it in items:
        k = next((i for i, x in enumerate(left) if _same(it[:2], x[:2])), None)
        if k is None:
            return False
        left.pop(k)
    return True


def analysis(frames):
    """Smart Analysis' fleet lists: {column name ("Damage Dealt", "Time of Survival"): {'fleets': [value], 'ships':
    [[(hull, row, value)]]}}, our fleets in order. A frame the result screen shows through (going back to it: its
    "Strength Destroyed" lines) is left out. A frame's ships without their fleet's line above them (scrolled out of
    view) go to the one fleet whose ships, as another column lists them, they all are; failing that, to the fleet
    before the frame's first fleet line. A fleet whose line no frame shows gets its value from its ships: the longest
    life, or the damage added up. A ship's value one frame misread is the one the other frames agree on."""
    by = {}
    for r in frames:                            # the column: the list's header beside "Fleet Name" says which
        if re.search(r'Strength Destroyed|Total ships|View Report', text(r)):
            continue                            # the result screen showing through: going back to it
        top = [l for l in r['lines'] if 380 < l[0] < 480 and l[1] > 1150]
        t = ' '.join(l[4] for l in top)
        col = next((c for c in ('Damage Dealt', 'Time of Survival', 'Damage Taken', 'Damage Absorbed') if c in t), None)
        if col:
            by.setdefault(col, []).append(r)
    first = lambda v: _num(re.split(r'\s*\(', v.strip())[0])
    cols, orph = {}, {}
    for col, fr in by.items():
        o = {}
        cols[col] = _columns(fr, None, value_x=1150, sort=lambda vals: _value(vals, first), orphans=o)
        orph[col] = o.get('L', [])
    # per column: {fleet number: [stretches]} and {fleet number: value}, fleets by their names
    parts, vals = {}, {}
    for col, (heads, p) in cols.items():
        hs = heads.get('L', [])
        parts[col] = {_fleet_no(name, k): list(p.get('L', {}).get(k, [])) for k, (name, _) in enumerate(hs)}
        vals[col] = {_fleet_no(name, k): _value(v, first) for k, (name, v) in enumerate(hs)}
    ref = {}                                    # each fleet's ships as the column listing most of them has them
    for col in parts:
        for n, sl in parts[col].items():
            got = _join(sl)[0] if sl else []
            if len(got) > len(ref.get(n, [])):
                ref[n] = got
    for col, (heads, _) in cols.items():
        hs = heads.get('L', [])
        for items, before, e0 in orph[col]:
            fits = [n for n, ships in ref.items() if _within(items, ships)]
            hint = _fleet_no(hs[before][0], before) if before is not None and before < len(hs) else None
            n = fits[0] if len(fits) == 1 else hint if hint is not None and (not fits or hint in fits) else None
            if n is not None:
                parts[col].setdefault(n, []).append((items, False, e0))
    sizes = {}                                  # a fleet's number of ships: the longest list any column has of it
    for col in parts:
        for n, sl in parts[col].items():
            sizes[n] = max(sizes.get(n, 0), len(_join(sl, None)[0]) if sl else 0)
    out = {}
    for col in parts:
        out[col] = {}
        for n in sorted(parts[col]):
            sl = parts[col][n]
            ships = [(h, row, first(v)) for h, row, v in (_join(sl, sizes.get(n))[0] if sl else [])]
            for i, (h, row, v) in enumerate(ships):     # a value misread here: what the other frames read
                if v is None and sum(_same((h, row), x[:2]) for x in ships) == 1:
                    seen = [first(x[2]) for st in sl for x in st[0] if _same((h, row), x[:2])]
                    seen = [x for x in seen if x is not None]
                    if seen:
                        ships[i] = (h, row, max(set(seen), key=seen.count))
            v = vals[col].get(n)
            if v is None and ships and all(x[2] is not None for x in ships):
                v = max(x[2] for x in ships) if col == 'Time of Survival' else \
                    sum(x[2] for x in ships) if col == 'Damage Dealt' else None
            out[col][n] = {'value': v, 'ships': ships}
    return out


def log(frames, ours=None):
    """The round log: [(seconds from the first round, clock, side, fleet, damage, absorbed)], each fleet hit of a
    round once (frames overlap). ours: our player's name (else: the lines further left are ours)."""
    got = {}
    for r in frames:
        lines = sorted([l for l in r['lines'] if l[1] > 560], key=lambda l: (l[0], l[1]))
        entries, cur = [], None
        for l in lines:
            t = l[4].strip()
            if CLOCK.match(t):
                cur = [t, l[1], l[2]]
                entries.append(cur)
            elif cur and l[0] - cur[2] < 30 and not re.match(r'^Fleet\W', t):
                cur[0] += ' ' + t
                cur[2] = l[2]
        for t, x, _ in entries:
            m = ENTRY.match(re.sub(r'(\d)of\b', r'\1 of', t))
            if not m:
                continue
            h, mi, s, fleet, who, dmg, ab = m.groups()
            clock = '%02d:%s:%s' % (int(h), mi, s)
            got[(clock, who.strip(), int(fleet))] = (_num(dmg), _num(ab) if ab else 0, x)
    if not got:
        return []
    names = {}
    for (c, who, f), (_, _, x) in got.items():
        names.setdefault(who, []).append(x)
    if ours is None or not any(_head_same(ours, n) for n in names):
        ours = min(names, key=lambda n: sum(names[n]) / len(names[n]))
    secs = lambda c: (int(c[:2]) * 3600 + int(c[3:5]) * 60 + int(c[6:8])) % 86400
    ss = sorted(set(secs(c) for c, _, _ in got))
    gaps = [((ss[(i + 1) % len(ss)] - s) % 86400 or 86400, i) for i, s in enumerate(ss)]
    t0 = ss[(max(gaps)[1] + 1) % len(ss)]      # the first round: the clock after the widest gap round the day
    ts = {c: (secs(c) - t0) % 86400 for c, _, _ in got}
    runs = [[]]                                 # a misread clock stands apart (Backstabber, Dec 10: 23:21:46 read as
    for t in sorted(set(ts.values())):          # 28:21:46, 18131 s into a 141 s fight): the longest run of clocks
        if runs[-1] and t - runs[-1][-1] > 600: # no more than 10 minutes apart is the fight (a capture can skip
            runs.append([])                     # minutes of rounds: Kisl, Dec 2, 139 s to 278 s)
        runs[-1].append(t)
    keep = max(runs, key=len)
    t0 += keep[0]
    out = []
    for (c, who, f), (dmg, ab, _) in got.items():
        t = (secs(c) - t0) % 86400
        if t <= keep[-1] - keep[0]:
            out.append((t, c, 'us' if _head_same(ours, who) else 'them', f, dmg, ab))
    return sorted(out)


def _hull(name, hulls):
    if not hulls or name in hulls:
        return name
    m = difflib.get_close_matches(name, list(hulls), 1, 0.75)
    return m[0] if m else name


def _rows_text(ships):
    """"Undead Zeus (Flagship), Antu'valu, Tigris (Front), ...": a row's name after its last ship."""
    out = []
    for i, (h, row, _) in enumerate(ships):
        last = i + 1 == len(ships) or ships[i + 1][1] != row
        out.append('%s (%s)' % (h, row) if last else h)
    return ', '.join(out)


def report(readings, data, date, folder=''):
    """The fight report from the readings of one fight's screens: (doc, rounds, problems), doc as
    data/fights/<name>.json, rounds the round log's lines, problems what to check."""
    hulls = set(s.hull for s in data.ships.values())
    for lo in data.loadouts.values():
        hulls |= set(sh['hull'] for ships in lo['fleets'].values() for sh in ships)
    files = sorted(readings)
    kinds = {f: kind(readings[f]) for f in files}
    pick = lambda k: [readings[f] for f in files if kinds[f] == k]
    imgs = lambda k: [os.path.splitext(os.path.basename(f))[0] for f in files if kinds[f] == k]
    problems = []
    res = result(pick('result'), hulls)
    ana = analysis(pick('analysis'))
    us, them = res.get('us', {}), res.get('them', {})
    ours = re.sub(r'^\([^)]*\)', '', us.get('name') or '') or None
    rounds = log(pick('log'), ours)
    opp = them.get('name') or '?'
    plain = re.sub(r'^\([^)]*\)', '', opp)
    name = '%s_%s' % (date, re.sub(r'[^\w-]+', '', plain) or 'opponent')
    dmg, life = ana.get('Damage Dealt'), ana.get('Time of Survival')
    if not res['result']:
        problems.append(('', 'the result (victory or defeat): no result screen read'))
    for what, ok in (('Damage Dealt', dmg), ('Time of Survival', life)):
        if not ok:
            problems.append(('', 'Smart Analysis, View More, Fleet Data: no "%s" list read (the fleets\' and ships\' %s)' % (
                what, 'damage' if what == 'Damage Dealt' else 'life')))
    fleets, ships = {}, {}
    ourf = {_fleet_no(fl['name'], k): fl for k, fl in enumerate(us.get('fleets', []))}
    nums = sorted(set(dmg or {}) | set(life or {}) | set(ourf))
    for n in nums:
        f = str(n)
        e = {'life': (life or {}).get(n, {}).get('value'), 'damage': (dmg or {}).get(n, {}).get('value')}
        left = ourf.get(n, {}).get('ships', [])
        if any(x[2] for x in left):
            e['alive'] = True
        fleets[f] = e
        per = {}
        for h, row, v in (dmg or {}).get(n, {}).get('ships', []):
            key = '%s (%s)' % (_hull(h, hulls), row)
            while key in per:
                key += ' #2'
            per[key] = {'damage': v}
        for h, row, v in (life or {}).get(n, {}).get('ships', []):
            key = '%s (%s)' % (_hull(h, hulls), row)
            while key in per and 'life' in per[key]:
                key += ' #2'
            per.setdefault(key, {})['life'] = v
        for h, row, alive in left:
            key = '%s (%s)' % (h, row)
            if alive and key in per:
                per[key]['alive'] = True
        ships[f] = per
        if e['damage'] is None or e['life'] is None:
            problems.append(('', 'Fleet %s: its %s not read from Smart Analysis' % (f, ' and '.join(
                x for x, v in (('damage', e['damage']), ('life', e['life'])) if v is None))))
    for f, per in ships.items():
        for k, v in per.items():
            for what in ('damage', 'life'):
                if v.get(what) is None:
                    problems.append(('', 'Fleet %s, %s: no %s read from Smart Analysis (%s)' % (
                        f, k, what, 'Damage Dealt' if what == 'damage' else 'Time of Survival')))
    for key, d in (('us', us), ('them', them)):
        n = sum(len(fl['ships']) for fl in d.get('fleets', []))
        if d.get('ships') and n != d['ships']:
            problems.append(('', '%s: the result screen\'s lists have %d ships of the %d it counts (a list not opened, or '
                                 'cut at the bottom)' % ('our side' if key == 'us' else 'the opponent', n, d['ships'])))
    T = max([v['life'] for v in fleets.values() if v.get('life')] or [0])
    if rounds:
        span = rounds[-1][0] + 3
        if not T or any(not v.get('life') for v in fleets.values()):
            T = max(T, span)                    # a fleet's life not read: it may have lasted longest (Dec 10: 102 s for 150)
        elif abs(span - T) > 10:
            problems.append(('', 'the round log spans %d s, the longest survival is %d s: the log may be cut short' % (span, T)))
    det = {}
    for k, fl in enumerate(them.get('fleets', [])):
        lost = [h for h, _, alive in fl['ships'] if not alive]
        left = len(fl['ships']) - len(lost)
        det[str(k + 1)] = {'kills': float(fl['destroyed']) if fl['destroyed'] is not None else None,
                           'ships': _rows_text(fl['ships']),
                           'lost': 'all %d' % len(fl['ships']) if not left else
                           ('%s: %d left' % (', '.join(lost[:-1]) + (' and ' if len(lost) > 1 else '') + lost[-1], left) if lost else 'none')}
        if not fl['ships']:
            problems.append(('', 'the opponent\'s fleet %d (%s): its ships not read from the result screen (open it there)' % (k + 1, fl['name'])))
    our_lost, our_str = us.get('lost'), us.get('strength')
    if us.get('ships_left') == 0 and our_lost:
        our_str = our_lost                      # all ours lost: the exact strength
    opp_str = them.get('strength')
    if them.get('ships_left') == 0 and them.get('lost'):
        opp_str = them['lost']
    for what, v in (('our strength', our_str), ('the opponent\'s strength', opp_str), ('the opponent\'s strength lost', them.get('lost'))):
        if not v:
            problems.append(('', '%s: not read from the result screen' % what))
    def span(k):
        x = imgs(k)
        return '%s-%s' % (x[0], x[-1]) if x else 'none'
    doc = {
        'name': name, 'date': date, 'opponent': opp,
        'opponent_strength': float(opp_str) if opp_str else None,
        'opponent_fleets': len(them.get('fleets', [])) or None,
        'our_strength': float(our_str) if our_str else None,
        'result': res['result'], 'duration_s': int(round(T)) if T else None,
        'use_for_calibration': True,
        'note': ('Read by nsa.py import-fight from %s (result screen %s, Smart Analysis %s, round log %s). Damage: damage '
                 'dealt (hull + shield); life: time of survival. "alive": still there when the fight ended (its life is the '
                 'fight\'s length, a lower bound). opponent_detail: kills is the "Strength Destroyed" of ours by each of its '
                 'fleets, ships and rows from the result screen.' % (folder or 'the screens', span('result'), span('analysis'), span('log'))),
        'fleets': fleets, 'ships': ships,
        'opponent_lost': float(them['lost']) if them.get('lost') else None,
        'opponent_detail': det,
    }
    return doc, rounds, problems


def rounds_text(name, rounds, imgs):
    """data/fights/rounds/<name>.txt, as the hand-made ones."""
    head = ['# Round log of fight report %s, read by nsa.py import-fight from %s (%d lines, %d rounds of the %d s it shows).' % (
                name, imgs, len(rounds), len(set(r[0] for r in rounds)), (rounds[-1][0] if rounds else 0)),
            '# One line per fleet hit in a round: seconds from the start, game clock, side (us = our fleet received it,',
            '# them = the opponent\'s fleet received it), fleet number, damage received, of it absorbed, as the game words it:',
            '# "The Fleet 1 of GaMora has received 142K damage (122K absorbed)". A fleet not hit in a round has no line.',
            '# t_s  clock     side  fleet  damage  absorbed']
    return '\n'.join(head + ['%4d  %s  %-4s  %d  %9d  %9d' % (t, c, s, f, d, a) for t, c, s, f, d, a in rounds]) + '\n'
