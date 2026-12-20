"""Spare items read from a recording of the game's item list (nsa.py capture-spares, then nsa.py import-spares).

The item list (Not Installed) shows each kind of item once, as a tile: its size and level at the top, how many there
are at the bottom right, its name under it. Identical items stack into one tile, so a tile is the whole count of that
item at that level wherever the list was scrolled to. Each tile is read in every frame that shows it in full, and its
count is the one read most often. A frame's tab is the one its tiles' names belong to in item_catalog.json. The hull
and industrial tabs are skipped, and so are rares, which the spare list doesn't keep.

Wafers can't be told apart by their tiles ("Republic B..."): each one is read from its detail text, so tap each wafer
and scroll its text. The reading uses the name, the activation effect and the overload, and names the wafer as
item_catalog.json does ("Republic Reserve Wafer Shield I [missile -18%]"). A wafer the catalog doesn't have yet is
added from that text. So is an item the catalog doesn't have, when a frame shows its detail panel (tap it)."""
import concurrent.futures, difflib, json, os, re, subprocess
from collections import Counter, defaultdict
from . import screens

# positions in tools/shot's reference pixels (a 2360x1640 screen; a 4:3 window is scaled to its width)
GRID = (380, 1640, 470, 1295)           # the item grid's view: x from, x to, y from, y to
COLS = (540, 852, 1164, 1476)           # the tiles' name centres, left to right
HALF = 135                              # a name's centre is at most this far from its column's
HEAD_DY, COUNT_DY = 253, 52             # a tile's size-and-level line and its count, above its name (centres)
PANEL_X = 1690                          # the detail panel of the picked item, right of the grid
TITLE_Y = (755, 840)                    # its title line
ITEM_SECTIONS = ('Engine', 'Weapons', 'Armor', 'Units')
ORDER = ITEM_SECTIONS + ('Wafer',)
STAT_LABELS = ('HP', 'EVD', 'ATK', 'ATK CD', 'ACU', 'SP', 'SHD', 'Armor', 'Energy', 'FTL', 'SLS')
RES_X = (1815, 1989, 2164)              # an armor's or unit's three resistances (kinetic, laser, missile), unlabelled
CLASS_WORDS = {'frigate': 'FF', 'destroyer': 'DD', 'cruiser': 'CL', 'battlecruiser': 'BC', 'battleship': 'BB',
               'dreadnought': 'DN', 'carrier': 'CV'}
GUN_WORDS = {'kinetic': 'kin', 'laser': 'beam', 'beam': 'beam', 'missile': 'mis'}
# a wafer's overload in its catalog name: "[missile -18%]"
LABEL_WORDS = {'armor_pct': 'armor', 'shd_pct': 'shield', 'evd': 'evasion', 'evd_pct': 'evasion', 'acu': 'accuracy',
               'hp_pct': 'HP', 'res_pct': 'resistances', 'damage': 'damage', 'damage.mis': 'missile',
               'damage.beam': 'laser', 'damage.kin': 'kinetic', 'dmg_taken': 'damage taken',
               'dmg_taken_shd': 'shield damage taken', 'dmg_taken_hp': 'hull damage taken', 'ftl': 'FTL'}


def _mid(l):
    return (l[0] + l[2]) / 2, (l[1] + l[3]) / 2


def _pct(t):
    """'16,0' or '16.0' -> 16.0."""
    return float(t.replace(',', '.'))


# ---- the item tiles --------------------------------------------------------------------------------------------------

def families(catalog):
    """{section: {family name: catalog key}} of the items the spare list keeps: those with levels and the reactors
    (not rares, not wafers)."""
    out = defaultdict(dict)
    for k, v in catalog.items():
        if k.startswith('_') or not isinstance(v, dict) or v.get('section') not in ITEM_SECTIONS or v.get('rarity') == 'rare':
            continue
        out[v['section']][k.rsplit(' ', 1)[0]] = k
    return out


def match(name, fams):
    """The catalog key a tile's name stands for among `fams` ({family: key}), or None. The name can be as written, the
    start of a name the tile cut short ("Morskoy Ts..."), or a close spelling (the catalog's Chernebog is the game's
    Chernobog)."""
    t = name.strip()
    cut = t.endswith('...') or t.endswith('…')
    t = t.rstrip('.… ').strip()
    if len(t) < 3:
        return None
    low = {f.lower(): k for f, k in fams.items()}
    if cut:
        c = [k for f, k in low.items() if f.startswith(t.lower())]
        return c[0] if len(c) == 1 else None
    if t.lower() in low:
        return low[t.lower()]
    c = difflib.get_close_matches(t.lower(), list(low), n=2, cutoff=0.8)
    if not c:
        return None
    if len(c) == 2 and difflib.SequenceMatcher(None, t.lower(), c[0]).ratio() == \
            difflib.SequenceMatcher(None, t.lower(), c[1]).ratio():
        return None
    return low[c[0]]


def _size(head):
    tok = head.split()
    return tok[0] if tok and tok[0] in ('S', 'M', 'L', 'W', 'X') else screens._size(tok[0]) if tok else None


def tiles(r):
    """A frame's tiles (their names in view): [{'col', 'y', 'name', 'heads': [size-and-level line as read], 'counts':
    [count as read], 'cut'}], from the whole-screen reading. read_boxes adds the enlarged readings. 'cut': the tile's top
    is out of view, so its size and level aren't read (a cut "Lv: 10" reads as 1): track() gives it the level the
    same tile shows in the frames around it, and its count is one more reading (Dec 9: Karna GDS 10's level showed in
    one frame only, which read its 6 as a 9, while three frames below it showed the 6)."""
    lines = [l for l in r.get('lines', []) if GRID[0] <= _mid(l)[1] <= GRID[1] and GRID[2] <= l[0] and l[2] <= GRID[3]]
    out = []
    for l in lines:
        y, x = _mid(l)
        t = l[4].strip()
        if not re.search(r'[A-Za-z]{3}', t) or re.search(r'L[vV]\s*[.:]|L[vV]\b', t):
            continue                                        # counts, and the size-and-level lines
        col = min(range(4), key=lambda c: abs(COLS[c] - x))
        if abs(COLS[col] - x) > HALF:
            continue                                        # not a tile's name
        cut = y - HEAD_DY - 22 < GRID[2]                    # the tile's top is out of view
        head = [] if cut else sorted((h for h in lines if abs(_mid(h)[0] - (y - HEAD_DY)) <= 25 and COLS[col] - 150 <= h[1] <= COLS[col] + 60),
                      key=lambda h: h[1])
        cnt = [h for h in lines if abs(_mid(h)[0] - (y - COUNT_DY)) <= 22 and COLS[col] + 50 <= _mid(h)[1] <= COLS[col] + 150
               and re.fullmatch(r'\d{1,5}', h[4].strip())]
        out.append({'col': col, 'y': y, 'name': t, 'heads': [' '.join(h[4].strip() for h in head)] if head else [],
                    'counts': [int(cnt[0][4].strip())] if cnt else [], 'whole': int(cnt[0][4].strip()) if cnt else None,
                    'cut': cut})
    return out


BOXES = os.path.join(screens.ROOT, 'tools', 'boxes')
BOX_READS = (('count', 2, 'plain'), ('count', 2, 'binary'), ('count', 3, 'plain'), ('count', 3, 'binary'),
             ('head', 3, 'plain'), ('head', 3, 'binary'))


def _box(t, what):
    """A tile's box (x, y, w, h) in reference pixels: its count with its name under it (a lone digit reads badly: a 6
    as a 9), or its size-and-level line."""
    c = COLS[t['col']]
    if what == 'count':
        return c - 130, int(t['y'] - 80), 280, 105
    return c - 130, int(t['y'] - HEAD_DY - 24), 200, 48


def _boxes(specs, workers=8, log=print, what='item counts and levels enlarged'):
    """{spec: what tools/boxes read}, for spec lines ("file\tx\ty\tw\th\tk\tmode"): from the cache in .nsa_shot/ next
    to each screenshot, else read and kept there."""
    caches, todo = {}, []
    for spec in dict.fromkeys(specs):
        f = spec.split('\t', 1)[0]
        if f not in caches:
            try:
                with open(_box_cache(f), encoding='utf-8') as fh:
                    caches[f] = json.load(fh)
            except (OSError, ValueError):
                caches[f] = {}
        if spec not in caches[f]:
            todo.append(spec)
    if todo:
        exe = screens.tool(BOXES)
        log('Reading %d %s ...' % (len(todo), what))
        chunks = [todo[i::workers] for i in range(workers) if todo[i::workers]]

        def run(chunk):
            r = subprocess.run([exe], input=''.join(j + '\n' for j in chunk), capture_output=True, text=True)
            got = {}
            for line in r.stdout.splitlines():
                n, _, txt = line.partition('\t')
                got[chunk[int(n) - 1]] = txt
            return got

        with concurrent.futures.ThreadPoolExecutor(len(chunks)) as ex:
            got = {}
            for g in ex.map(run, chunks):
                got.update(g)
        changed = set()
        for spec in todo:
            f = spec.split('\t', 1)[0]
            caches[f][spec] = got.get(spec, '')
            changed.add(f)
        for f in changed:
            cp = _box_cache(f)
            os.makedirs(os.path.dirname(cp), exist_ok=True)
            with open(cp, 'w', encoding='utf-8') as fh:
                json.dump(caches[f], fh, ensure_ascii=False)
    return {spec: caches[spec.split('\t', 1)[0]].get(spec, '') for spec in specs}


def read_boxes(frames, workers=8, log=print):
    """Each tile's count and size-and-level line read again, enlarged (tools/boxes), into its 'counts' and 'heads'.
    `frames`: [(file, tiles)]. The readings are kept in .nsa_shot/ next to each screenshot, as tools/shot's are."""
    jobs = []
    for f, ts in frames:
        for t in ts:
            for what, k, mode in BOX_READS:
                if what == 'head' and t.get('cut'):
                    continue
                jobs.append((t, what, '\t'.join(str(v) for v in (f,) + _box(t, what) + (k, mode))))
    got = _boxes([j[2] for j in jobs], workers, log)
    for t, what, spec in jobs:
        txt = got[spec]
        if what == 'count':
            d = [w for w in re.split(r'[|\s]+', txt or '') if re.fullmatch(r'\d{1,5}', w)]
            if len(d) == 1:
                t['counts'].append(int(d[0]))
        elif txt:
            t['heads'].append(txt.replace(' | ', ' '))


# the item list's filter: a box left of each label, its centre lit when ticked (reference pixels: the centres' x, and y)
FILTERS = {'All': 418, 'Installed': 547, 'Not Installed': 754}
FILTER_Y = 389
TICK = 80                               # a ticked box's centre is about 150 bright, an empty one about 20


def filters(readings, workers=8, log=print):
    """{file: the filter ticked}, for the frames where Not Installed's box is empty and another one ticked ('All' or
    'Installed'): those show the items on ships too."""
    specs = {(f, lab): '\t'.join(str(v) for v in (f, x - 7, FILTER_Y - 7, 14, 14, 1, 'light'))
             for f, _ in readings for lab, x in FILTERS.items()}
    got = _boxes(list(specs.values()), workers, log, 'item list filters')
    lit = defaultdict(dict)
    for (f, lab), spec in specs.items():
        lit[f][lab] = int(got[spec]) >= TICK if re.fullmatch(r'\d+', got[spec] or '') else None
    return {f: on[0] for f, b in lit.items() if b['Not Installed'] is False
            for on in [[lab for lab in ('All', 'Installed') if b[lab]]] if on}


def _box_cache(f):
    return os.path.join(os.path.dirname(f), '.nsa_shot', os.path.basename(f) + '.boxes.json')


def _vote(vals):
    """The value read most often (the first such on a tie), or None."""
    c = Counter(v for v in vals if v is not None)
    return c.most_common(1)[0][0] if c else None


def hull_tab(ts):
    """Whether a frame's tiles (settled) are the hull tab's: hull tiles show a level without a size letter ("Lv: 30";
    items "M Lv: 10"). The detail panel's title can't tell: after a switch to Engine it keeps the hull picked last (Dec
    20: "Krang Dreadnought Hull" over the whole Engine tab, which was left out, while frames with an empty panel read
    the Caelum and Posvist hulls as Caelum AE and Posvist PE)."""
    bare = sum(1 for t in ts if t['heads'] and t['size'] is None)
    return bare >= 2 and bare > sum(1 for t in ts if t['size'])


def settle(t):
    """A tile's size, level and count, each the one its readings agree on most. A count of 6 or 9 is the whole-screen
    reading's ('whole'): the enlarged ones turn a 6 into a 9 and a 9 into a 6, often all of them (Dec 20: Apus PM 1,
    Ognebog PL 1 and Svarozhich PL 1 showed 9 and were taken as 6; Ragnalla Reactor showed 6 and two frames read
    it only enlarged, as 9 each time); in every recording since Dec 3 the whole-screen reading of such a tile was
    right. Without one the count is None here ('six_nine') and read_spares takes the other frames' (6 if no frame
    has one: Dec 3-9 all such tiles were 6)."""
    t['size'] = _vote(_size(h) for h in t['heads'])
    t['level'] = _vote(screens._lv(h) for h in t['heads'])
    c = _vote(t['counts'])
    if c in (6, 9) or 6 in t['counts'] and 9 in t['counts']:
        w = t.get('whole')
        t['count'], t['six_nine'] = (w, False) if w in (6, 9) else (None, True)
    else:
        t['count'], t['six_nine'] = c, False
    return t


# ---- the detail panel -----------------------------------------------------------------------------------------------

def _panel_lines(r):
    return sorted((l for l in r.get('lines', []) if l[1] >= PANEL_X - 60 and 330 <= l[0] <= 1245), key=lambda l: (l[0], l[1]))


def title(r):
    """The picked item's name in the detail panel ("Coma Antimatter Engine"), or None."""
    c = [l for l in _panel_lines(r) if TITLE_Y[0] <= l[0] <= TITLE_Y[1] and re.search(r'[A-Za-z]{3}', l[4])]
    return max(c, key=lambda l: l[3] - l[1])[4].strip() if c else None


def panel(r):
    """The detail panel of the picked item: {'title', 'size', 'level', 'score', 'energy', 'stats': {label: value},
    'res': [kinetic, laser, missile] or None}. Values as shown (rounded: 8,04K is 8040)."""
    ls = _panel_lines(r)
    p = {'title': title(r), 'size': None, 'level': None, 'score': None, 'energy': None, 'stats': {}, 'res': None}
    for l in ls:
        t = l[4].strip()
        if l[0] < 420 and screens._lv(t):
            p['size'], p['level'] = _size(t), screens._lv(t)
        m = re.search(r'core\s*[:;]?\s*(\d{2,3})', t)
        if m:
            p['score'] = int(m.group(1))
    tl = next((l for l in ls if l[4].strip() == p['title']), None)
    below = [l for l in ls if tl and l[0] > tl[2] - 5]
    words = ' '.join(l[4] for l in below[:4])
    ev = [l for l in below if l[1] >= 2080 and re.fullmatch(r'-?\d{1,4}', l[4].strip()) and l[0] < (tl[2] + 120 if tl else 0)]
    if ev:
        v = int(ev[0][4].strip())
        p['energy'] = v if 'Provides' in words else -abs(v)
    for l in below:
        t = l[4].strip()
        if t in STAT_LABELS:
            y, x = _mid(l)
            v = [w for w in below if 25 <= _mid(w)[0] - y <= 55 and abs(w[1] - l[1]) <= 45]
            if v:
                p['stats'][t] = v[0][4].strip()
    nums = [l for l in below if re.fullmatch(r'\d{1,4}', l[4].strip())]
    for l in nums:
        row = sorted((w for w in nums if abs(_mid(w)[0] - _mid(l)[0]) <= 12), key=lambda w: w[1])
        if len(row) == 3 and all(abs(w[1] - x) <= 70 for w, x in zip(row, RES_X)):
            p['res'] = [int(w[4]) for w in row]
            break
    return p


def _value(label, t):
    """A panel value as the catalog keeps it: ATK '4,33K' -> 4330, ATK CD '8s' -> 8, SP '50,00 %' -> 0.5."""
    t = t.replace(' ', '')
    if label == 'ATK CD':
        m = re.match(r'(\d+(?:[.,]\d+)?)s', t)
        return (int(_pct(m.group(1))) if _pct(m.group(1)).is_integer() else _pct(m.group(1))) if m else None
    if label == 'SP':
        m = re.match(r'(\d+(?:[.,]\d+)?)%', t)
        return round(_pct(m.group(1)) / 100, 4) if m else None
    return screens.number(t)


def split_title(t, catalog, section):
    """'Coma Antimatter Engine' -> ('Coma', 'AE'): the family and the code (the kind words' initials) as the catalog
    names it, if it has it; else the split whose code the catalog knows in that section; else the first word."""
    w = re.sub(r',.*$', '', t).split()
    for i in range(1, len(w)):
        fam, code = ' '.join(w[:i]), ''.join(x[0].upper() for x in w[i:])
        if fam + ' ' + code in catalog:
            return fam, code
    codes = {k.rsplit(' ', 1)[1] for k, v in catalog.items() if isinstance(v, dict) and v.get('section') == section}
    for i in range(1, len(w)):
        code = ''.join(x[0].upper() for x in w[i:])
        if code in codes:
            return ' '.join(w[:i]), code
    return w[0], ''.join(x[0].upper() for x in w[1:])


def new_item(p, section, catalog, growth, source):
    """A catalog entry from an item's detail panel (an item the catalog doesn't have yet), or (None, why not)."""
    fam, code = split_title(p['title'], catalog, section)
    rarity = 'legendary' if (p['score'] or 0) >= 100 else 'epic' if p['score'] == 80 else None
    if not rarity or not p['level'] or p['size'] not in ('S', 'M', 'L') or p['energy'] is None:
        return fam + ' ' + code, None, 'its detail panel wasn\'t read in full (score, size, level, energy): tap it again'
    k = 1 + growth[rarity] * (p['level'] - 1)
    st = {lab: _value(lab, v) for lab, v in p['stats'].items()}
    e = {'section': section, 'size': p['size'], 'rarity': rarity, 'score': p['score'], 'energy': p['energy']}
    per, fixed = {}, {}
    if section == 'Weapons':
        guns = Counter(v.get('gun') for kk, v in catalog.items() if isinstance(v, dict) and kk.endswith(' ' + code) and v.get('gun'))
        gun = guns.most_common(1)[0][0] if guns else next((g for w, g in GUN_WORDS.items() if w in p['title'].lower()), None)
        if gun:
            e['gun'] = gun
        per['atk'] = st.get('ATK')
        fixed.update({'cd': st.get('ATK CD'), 'acu': st.get('ACU'), 'sp': st.get('SP')})
    elif section == 'Engine':
        per['hp'] = st.get('HP')
        fixed['evd'] = st.get('EVD')
    else:
        for lab, key in (('HP', 'hp'), ('Armor', 'armor'), ('SHD', 'shd'), ('EVD', 'evd'), ('ACU', 'acu')):
            if st.get(lab):
                per[key] = st[lab]
        if p['res'] and any(p['res']):
            per['wr'] = p['res'][0] if len(set(p['res'])) == 1 else list(p['res'])
    if any(v is None for v in list(per.values()) + list(fixed.values())) or not per:
        return fam + ' ' + code, None, 'its detail panel wasn\'t read in full (%s): tap it again' % ', '.join(sorted(p['stats']) or ['no stats'])
    lv1 = lambda v: [round(x / k, 3) for x in v] if isinstance(v, list) else round(v / k, 3)
    e['max_level'] = 30
    e['per_level'] = {s: lv1(v) for s, v in per.items()}
    if fixed:
        e['fixed'] = fixed
    e['_note'] = ('read from its detail panel at level %d (%s): level-1 values are the shown ones / %.4f (1 + growth x %d), '
                  'and the panel rounds its numbers (8,04K): check them against a readout' % (p['level'], source, k, p['level'] - 1))
    return fam + ' ' + code, e, None


# ---- wafers -----------------------------------------------------------------------------------------------------------

def _roman(t):
    """'Republic Bedrock Wafer 1' / '... Attack |' -> '... I' (how the game's I reads)."""
    w = t.split()
    if w and w[-1] in ('1', '|', 'l', 'i', '!', 'I'):
        w[-1] = 'I'
    elif w and w[-1] in ('11', 'Il', 'lI', '||', 'II', 'll'):
        w[-1] = 'II'
    return ' '.join(w)


def effect(sentence):
    """A wafer sentence as (stat, value) in the catalog's terms and its overload label word: ('armor_pct', 0.16,
    'armor'); (None, None, None) if it isn't one this knows."""
    s = re.sub(r'\s+', ' ', sentence)
    m = re.search(r'(Kinetic|Laser|Beam|Missile) weapons on the ship equipped with this Wafer to enemy ships with a Shield by '
                  r'([\d.,]+)\s*%', s, re.I)
    if m:
        return 'damage_vs.shielded.' + GUN_WORDS[m.group(1).lower()], _pct(m.group(2)) / 100, None
    m = re.search(r'to enemy (\w+?)s? by ([\d.,]+)\s*%', s, re.I)
    if m and m.group(1).lower() in CLASS_WORDS:
        return 'damage_vs.' + CLASS_WORDS[m.group(1).lower()], _pct(m.group(2)) / 100, None
    m = re.search(r'extra ([\d.,]+)\s*% Shield', s, re.I)
    if m:
        return 'shd_pct', _pct(m.group(1)) / 100, 'shield'
    m = re.search(r'(Increases|Reduces) FTL of the ship equipped with this Wafer by ([\d.,]+)\s*%', s, re.I)
    if m:                                               # travel speed: no effect in a fight (wafers() keeps it out)
        return 'ftl', (-1 if m.group(1).lower() == 'reduces' else 1) * _pct(m.group(2)) / 100, 'FTL'
    m = re.search(r'(Increases|Reduces) (.{2,40}?) (of|dealt by|taken by) the ship equipped with this Wafer by ([\d.,]+)\s*(%?)\s*in combat',
                  s, re.I)
    if not m:
        return None, None, None
    sign = -1 if m.group(1).lower() == 'reduces' else 1
    what, how, pct = m.group(2).strip().lower(), m.group(3).lower(), m.group(5) == '%'
    v = sign * (_pct(m.group(4)) / 100 if pct else float(re.sub(r'[.,]', '', m.group(4))))
    if how == 'dealt by':
        gun = next((g for w, g in GUN_WORDS.items() if what.startswith(w)), None)
        stat = 'damage.' + gun if gun else 'damage' if what == 'damage' else None
    elif how == 'taken by':
        stat = {'damage': 'dmg_taken', 'shield damage': 'dmg_taken_shd', 'hull damage': 'dmg_taken_hp'}.get(what)
    else:
        stat = {'armor': 'armor_pct', 'shield': 'shd_pct', 'hp': 'hp_pct', 'resistances': 'res_pct', 'all resistances': 'res_pct',
                'resistance': 'res_pct', 'evasion': 'evd_pct' if pct else 'evd', 'accuracy': None if pct else 'acu'}.get(what)
    if stat is None:
        return None, None, None
    return stat, v if pct else int(v), LABEL_WORDS.get(stat)


def label(stat, v):
    """An overload's label in a wafer's catalog name: 'missile -18%', 'accuracy -500'."""
    word = LABEL_WORDS[stat]
    if isinstance(v, float) and abs(v) < 5:
        x = round(abs(v) * 100, 1)
        return '%s %s%s%%' % (word, '-' if v < 0 else '+', int(x) if x == int(x) else x)
    return '%s %s%d' % (word, '-' if v < 0 else '+', abs(v))


HEADS = ('Wafer Activation Effect', 'System Overload Impact', 'Wafer Fixed Stats')


def wafer_panel(r):
    """A wafer's detail text as far as the frame shows it: {'title', 'act': (stat, value) or None, 'over': (stat, value,
    label) or None, 'evd': fixed evasion or None, 'raw': {part: text}}."""
    ls = _panel_lines(r)
    t = title(r)
    if not t:
        return None
    tl = next(l for l in ls if l[4].strip() == t)
    txt = ' '.join(l[4].strip() for l in ls if l[0] > tl[2] - 5 and l[4].strip() not in ('Rare', 'Stat Reconstruction'))
    txt = re.split(r'Republic-developed|Scavenger-developed|identification', txt)[0]
    at = sorted((txt.find(h), i) for i, h in enumerate(HEADS) if txt.find(h) >= 0)
    parts = {}
    if at:
        pos, first = at[0]
        if first > 0 and pos > 0:
            parts[first - 1] = txt[:pos]                   # the part above the first heading in view (cut at its top)
        for j, (pos, i) in enumerate(at):
            end = at[j + 1][0] if j + 1 < len(at) else len(txt)
            parts[i] = txt[pos + len(HEADS[i]):end]
    w = {'title': _roman(t), 'act': None, 'over': None, 'evd': None, 'raw': parts}
    if 0 in parts:
        s, v, _ = effect(parts[0])
        w['act'] = (s, v) if s else None
    if 1 in parts:
        s, v, word = effect(parts[1])
        w['over'] = (s, v, label(s, v)) if s and word else None
    m = re.search(r'EVD\s*(\d[\d.,]*)|(\d[\d.,]*)\s*EVD', parts.get(2, ''))   # on one line: either may read first
    if m:
        w['evd'] = int(re.sub(r'[.,]', '', m.group(1) or m.group(2)))
    return w


def wafers(readings, catalog, source):
    """The wafers the frames show, in their catalog names: ({name: count}, {name: new catalog entry}, notes). Frames in
    a row with the same wafer name and no other overload are one wafer; one read twice (picked again) counts once."""
    groups, notes, storage = [], [], None
    for f, r in readings:
        m = re.search(r'Wafer Storage \((\d+)\s*/', screens.text(r))
        if not m:
            continue
        storage = int(m.group(1))
        w = wafer_panel(r)
        if not w or not re.match(r'(Republic|Scavenger)\b', w['title']):
            continue                                        # a hull's or item's panel kept over the tab (Dec 20)
        g = groups[-1] if groups else None
        if g and g['title'] == w['title'] and not (g['over'] and w['over'] and g['over'][2] != w['over'][2]):
            g['frames'].append(f)
        else:
            g = {'title': w['title'], 'act': None, 'over': None, 'evd': None, 'frames': [f], 'raw': {}}
            groups.append(g)
        for k in ('act', 'over', 'evd'):
            g[k] = g[k] or w[k]
        for k, v in w['raw'].items():
            g['raw'][k] = max(g['raw'].get(k, ''), v, key=len)
    found, new = {}, {}
    for g in groups:
        if not g['over']:
            notes.append('a wafer (%s, frames %s) without its overload in full: tap it and scroll its text'
                         % (g['title'], ', '.join(sorted({_short(f) for f in g['frames']}))))
            continue
        name = '%s [%s]' % (g['title'], g['over'][2])
        found[name] = 1
        if name not in catalog and name not in new:
            if not g['act']:
                notes.append('%s: its activation effect wasn\'t read (%r): fill it into item_catalog.json'
                             % (name, g['raw'].get(0, '').strip()))
            act = {g['act'][0]: round(g['act'][1], 4)} if g['act'] else {}
            over = {} if g['over'][0] == 'ftl' else \
                {g['over'][0]: round(g['over'][1], 4) if isinstance(g['over'][1], float) else g['over'][1]}
            new[name] = {'section': 'Wafer', 'size': 'W', 'rarity': 'wafer', 'energy': 0, 'fixed': {'evd': g['evd'] or 350},
                         'effects': act, 'overload': over,
                         '_note': '%s; overload: %s (%s%s)' % (
                             _words(act) or 'activation effect not read', _words(over) or g['over'][2] + ' (not in a fight)',
                             source, '' if g['evd'] else '; its EVD 350 not seen, as on every wafer')}
    if storage is not None and len(found) != storage:
        notes.append('Wafer Storage holds %d, %d told apart: tap each wafer once and scroll its text (two alike count once)'
                     % (storage, len(found)))
    return found, new, notes


def _words(fx):
    out = []
    for s, v in fx.items():
        if s.startswith('damage_vs.shielded.'):
            out.append('%s damage %+g%% to ships with a shield' % ({'kin': 'kinetic', 'beam': 'laser', 'mis': 'missile'}[s.split('.')[-1]], v * 100))
        elif s.startswith('damage_vs.'):
            out.append('damage %+g%% to %s' % (v * 100, s.split('.')[-1]))
        elif isinstance(v, float) and abs(v) < 5:
            out.append('%s %+g%%' % (LABEL_WORDS.get(s, s), round(v * 100, 1)))
        else:
            out.append('%s %+d' % (LABEL_WORDS.get(s, s), v))
    return ', '.join(out)


TRACK_DY = 30           # a tile in the next frame sits where the scroll between the two frames puts it, within this


def track(frames):
    """Each tile followed from frame to frame: the same item in the same column, where the scroll between two frames of
    one tab puts it (the shift most of their shared tiles agree on, at least two of them). Its level becomes what
    its readings in all those frames agree on most, so a level misread in one frame is outvoted by the frames around it
    (Dec 9: "Lv: 1" read as 11 once each for Karna GDS, Lada GDS and Kostroma SG, three ghosts), and a tile whose
    level isn't in view (cut) gets it. Counts stay each frame's own, voted over the frames as before: pooled along a
    tile, two frames reading Janus PE 1's 6 as a 9 (Dec 6) would outvote the one that read it right. `frames`:
    [(file, section, tiles)] in order, each tile settled and with its 'key'. Returns notes on the readings overruled."""
    parent = {}

    def root(i):
        while parent.setdefault(i, i) != i:
            i = parent[i]
        return i
    byid = {}
    for (f1, s1, a), (f2, s2, b) in zip(frames, frames[1:]):
        if s1 != s2:
            continue
        pairs = [(t, u) for t in a for u in b if t.get('key') and t['key'] == u.get('key') and t['col'] == u['col']]
        shifts = [u['y'] - t['y'] for t, u in pairs]
        if not shifts:
            continue
        dy = max(shifts, key=lambda v: sum(abs(x - v) <= TRACK_DY / 2 for x in shifts))
        if sum(abs(x - dy) <= TRACK_DY / 2 for x in shifts) < 2:
            continue                                        # one shared tile: no sure scroll
        for t, u in pairs:
            if abs(u['y'] - t['y'] - dy) <= TRACK_DY:
                byid[id(t)], byid[id(u)] = (f1, t), (f2, u)
                parent[root(id(t))] = root(id(u))
    groups = defaultdict(list)
    for i, ft in byid.items():
        groups[root(i)].append(ft)
    notes = []
    for g in groups.values():
        lv = _vote(screens._lv(h) for _, t in g for h in t['heads'])
        if lv is None:
            continue
        off = sorted(f for f, t in g if t['level'] is not None and t['level'] != lv)
        if off:
            notes.append('%s: level %s in frame %s, %s in the same tile in frames %s: took %s' % (
                g[0][1]['key'], '/'.join(sorted({str(t['level']) for f, t in g if f in off})), _span(off), lv,
                _span(sorted(f for f, t in g if t['level'] == lv)), lv))
        for _, t in g:
            t['level'] = lv
    return notes


def _span(files):
    """'0004-0009, 0012': the frames' numbers, runs joined."""
    ns = [_short(f) for f in files]
    out, i = [], 0
    while i < len(ns):
        j = i
        while j + 1 < len(ns) and ns[j + 1].isdigit() and ns[j].isdigit() and int(ns[j + 1]) == int(ns[j]) + 1:
            j += 1
        out.append(ns[i] if j == i else '%s-%s' % (ns[i], ns[j]))
        i = j + 1
    return ', '.join(out)


def _short(f):
    return os.path.splitext(os.path.basename(f))[0]


# ---- the whole recording ------------------------------------------------------------------------------------------------

def _codes(catalog):
    """{code: section} for the codes the catalog has in one section only (AE: Engine, GDS: Units)."""
    secs = defaultdict(set)
    for k, v in catalog.items():
        if isinstance(v, dict) and v.get('section') in ITEM_SECTIONS and ' ' in k:
            secs[k.rsplit(' ', 1)[1]].add(v['section'])
    return {c: s.pop() for c, s in secs.items() if len(s) == 1}


def _title_section(t, codes):
    """The section a detail panel's title names by its kind words ('Coma Antimatter Engine': AE, Engine), or None."""
    w = re.sub(r',.*$', '', t or '').split()
    for i in range(1, len(w)):
        c = ''.join(x[0].upper() for x in w[i:])
        if c in codes:
            return codes[c]
    return None


def _count(cs):
    """(count, its other readings or None, guessed): the count read most often; 1 if none was read."""
    got = Counter(c for c in cs if c is not None)
    if not got:
        return 1, None, True
    v = got.most_common(1)[0][0]
    return v, (', '.join('%d (%dx)' % kv for kv in got.most_common()) if len(got) > 1 else None), False


def read_spares(readings, catalog, growth, source, log=print):
    """What the frames show: {'items': {(section, key, level): count}, 'seen': sections read, 'wafers': {name: count},
    'new': {catalog name: entry}, 'notes': [...], 'skipped': [...]}. `readings`: [(file, tools/shot reading)] in order."""
    fams, codes = families(catalog), _codes(catalog)
    size_of = {k: v.get('size') for k, v in catalog.items() if isinstance(v, dict)}

    def fit(t, fs):                                          # its catalog key among fs, the size agreeing if it was read
        k = match(t['name'], fs)
        return k if k and (t['size'] is None or size_of.get(k) == t['size']) else None
    seen, skipped, notes, framed = set(), [], [], []
    shown = filters(readings, log=log)
    off = [f for f, _ in readings if f in shown]
    if off:
        notes.append('frames %s show the list with %s ticked, not Not Installed (items on ships too): left out'
                     % (_span(off), ' or '.join(sorted(set(shown.values())))))
        readings = [(f, r) for f, r in readings if f not in set(off)]
    for f, r in readings:
        if 'Wafer Storage' in screens.text(r):
            seen.add('Wafer')
            continue
        tt = title(r)
        if tt and re.search(r'\bHull\b', tt):
            tt = None                                        # a hull's panel, maybe kept over an item tab: hull_tab tells
        ts = tiles(r)
        if ts:
            framed.append((f, r, tt, ts))
    read_boxes([(f, ts) for f, _, _, ts in framed], log=log)
    counts = defaultdict(list)              # (section, key, level) -> the counts read, one per frame showing it
    unknown = defaultdict(lambda: {'frames': set(), 'counts': []})   # (section, name, size, level): not in the catalog
    panels = {}                             # a panel's title -> (section, its reading, frame)
    tiled = []                              # (frame, section, its tiles settled, each with its catalog key or None)
    for f, r, tt, ts in framed:
        ts = [settle(t) for t in ts]
        if hull_tab(ts):
            continue                                         # the hull tab: hulls aren't items
        votes = Counter()
        for t in ts:
            secs = {s for s in fams if fit(t, fams[s])}
            if len(secs) == 1:
                votes[secs.pop()] += 1
        if _title_section(tt, codes):
            votes[_title_section(tt, codes)] += 1.5         # the picked item's kind words: the tab, when a switch picks one
        if not votes:
            continue
        sec = votes.most_common(1)[0][0]
        seen.add(sec)
        if tt and _title_section(tt, codes) in (sec, None):
            panels[tt] = (sec, panel(r), f)
        for t in ts:
            t['key'] = fit(t, fams[sec])
        tiled.append((f, sec, ts))
    notes += track(tiled)
    six_nine = set()
    for f, sec, ts in tiled:
        per = defaultdict(list)
        for t in ts:
            k = t['key']
            if not k:
                name = t['name'].rstrip('.… ')
                if t['level'] and t['size'] and len(name) >= 4 and re.fullmatch(r"[A-Za-z' .-]+", name):
                    u = unknown[(sec, name, t['size'], t['level'])]
                    u['frames'].add(_short(f))
                    u['counts'].append(t['count'])
                continue
            leveled = 'per_level' in catalog[k]
            if leveled and t['level'] is None:
                continue                                     # the level wasn't read: another frame has it
            per[(sec, k, t['level'] if leveled else None)].append(t['count'])
            if t.get('six_nine'):
                six_nine.add((sec, k, t['level'] if leveled else None))
        for key, cs in per.items():
            if len(cs) > 1:
                notes.append('%s: %d tiles of %s level %s in one frame (%s): added up' % (sec, len(cs), key[1], key[2], _short(f)))
            counts[key].append(None if None in cs else sum(cs))
    items, guessed = {}, []
    for key, cs in counts.items():
        items[key], other, guess = _count(cs)
        if guess and key in six_nine:
            items[key], guess = 6, False                     # read only as 6 and 9, never whole: see settle
            notes.append('%s %s: count read only enlarged, as 6 or 9: took 6 (check it)'
                         % (key[1], '' if key[2] is None else key[2]))
        if other:
            notes.append('%s %s: count read %s; took %d' % (key[1], '' if key[2] is None else key[2], other, items[key]))
        if guess:
            guessed.append(key)
    new, once, added = {}, [], defaultdict(list)
    by_name = {tt.split()[0].lower(): (tt, sec, p, f) for tt, (sec, p, f) in panels.items()}
    for (sec, name, size, lv), u in sorted(unknown.items()):
        fr = u['frames']
        if size in ('W', 'X'):
            skipped.append('%s (%s, %s level %d): size %s fits no slot the planner knows' % (name, sec, size, lv, size))
            continue
        hit = by_name.get(name.split()[0].lower())
        if hit and hit[1] == sec:
            key, entry, why = new_item(hit[2], sec, catalog, growth, '%s, frame %s' % (source, _short(hit[3])))
            if entry and key in catalog:                     # a known item's name misread ("Janus Legendary"): its
                once.append('%s (frame %s)' % (name, ', '.join(sorted(fr))))   # tiles count from the other frames
                continue
            if entry:
                new[key] = entry
                items[(sec, key, lv)], other, guess = _count(u['counts'])
                if guess:
                    guessed.append((sec, key, lv))
                added[key].append(lv)
                continue
            skipped.append('%s (%s %s level %d): %s' % (key, sec, size, lv, why))
        elif len(fr) == 1:
            once.append('%s (frame %s)' % (name, next(iter(fr))))
        else:
            skipped.append('%s (%s %s level %d, frames %s): not in item_catalog.json; tap it in the next recording so its '
                           'detail panel shows' % (name, sec, size, lv, ', '.join(sorted(fr)[:3])))
    for key, lvs in added.items():
        notes.append('%s (level %s): not in the catalog, added from its detail panel' % (key, ', '.join(map(str, sorted(lvs)))))
    if guessed:
        notes.append('count not read in any frame, taken as 1: ' +
                     ', '.join('%s %s' % (k, lv) if lv is not None else k for _, k, lv in sorted(guessed)))
    if once:
        notes.append('%d names read in one frame only and not in the catalog: taken as misreadings (%s)'
                     % (len(once), ', '.join(once[:4]) + (', ...' if len(once) > 4 else '')))
    wf, wnew, wnotes = wafers(readings, catalog, source)
    new.update(wnew)
    notes += wnotes
    return {'items': items, 'seen': seen, 'wafers': wf, 'new': new, 'notes': notes, 'skipped': skipped}


def merge(old_spare, got, catalog, parse_item, item_label):
    """The new spare list: what the recording read, in the order items.json keeps (section, name, level down). A
    section, or a section's rarity and size, the recording didn't show keeps its entries from `old_spare`, so a list
    filtered down (Legendary only) loses nothing. Returns (list, kept notes)."""
    cat = dict(catalog)
    cat.update(got['new'])
    old = defaultdict(int)
    for txt in old_spare:
        n, lv, k = parse_item(txt)
        old[(n, lv)] += k
    group = lambda n: ((cat.get(n) or {}).get('section'), (cat.get(n) or {}).get('rarity'), (cat.get(n) or {}).get('size'))
    read_groups = {group(k) for (_, k, _) in got['items']} | {group(n) for n in got['wafers']}
    new, kept = defaultdict(int), defaultdict(int)
    for (_, k, lv), c in got['items'].items():
        new[(k, lv)] += c
    for n, c in got['wafers'].items():
        new[(n, None)] += c
    for (n, lv), c in old.items():
        g = group(n)
        if g[0] not in got['seen'] or (g[0] != 'Wafer' and g not in read_groups):
            new[(n, lv)] += c
            kept[g] += c
    notes = ['%s %s %s: none in the recording, so the %d from items.json stay (was the list filtered?)'
             % (s or '?', r or '', z or '', c) for (s, r, z), c in sorted(kept.items(), key=lambda kv: str(kv[0]))]
    sec_i = lambda n: ORDER.index(cat[n]['section']) if n in cat and cat[n].get('section') in ORDER else len(ORDER)
    out = [item_label(n, lv, c) for (n, lv), c in sorted(new.items(), key=lambda kv: (sec_i(kv[0][0]), kv[0][0], -(kv[0][1] or 0)))
           if c > 0]
    return out, notes


def add_to_catalog(catalog, new):
    """The catalog with `new` entries in their places: items among the items by name, wafers after the wafers."""
    items = [(k, v) for k, v in new.items() if v.get('section') != 'Wafer']
    out = {}
    for k, v in catalog.items():
        while items and not k.startswith('_') and not k.startswith('rare') and (catalog[k] or {}).get('section') != 'Wafer' \
                and k.lower() > items[0][0].lower():
            out.update([items.pop(0)])
        out[k] = v
    out.update(items)
    out.update((k, v) for k, v in new.items() if v.get('section') == 'Wafer')
    return out
