"""Game screenshots read into fight data, for nsa.py import-fight.

tools/shot (tools/shot.swift, built on first use) reads each screenshot: its text with macOS Vision, and on a ship's
screen its star badges and item slots. Each file's reading is kept next to it in .nsa_shot/, so a screenshot is read
once. This module turns the readings into data: the opponent's loadout (data/fights/loadouts/) from its fleet screens
and ship screens. Items are told apart by their icons, against data/icons.json: icons of known items, learnt from
the loadouts checked by hand (learn_icons)."""
import concurrent.futures, itertools, json, os, re, subprocess
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOL = os.path.join(ROOT, 'tools', 'shot')
VERSION = 5                     # of tools/shot's reading: older cached readings are read again


def tool(exe=TOOL, flags=()):
    """tools/shot (or another tool of tools/), built from its .swift when it's missing or older than its source."""
    src = exe + '.swift'
    if not os.path.exists(exe) or os.path.getmtime(exe) < os.path.getmtime(src):
        r = subprocess.run(['swiftc', '-O'] + list(flags) + [src, '-o', exe], capture_output=True, text=True)
        if r.returncode != 0:
            raise RuntimeError('building tools/%s failed:\n%s' % (os.path.basename(exe), r.stderr[-2000:]))
    return exe


def _cache(path):
    return os.path.join(os.path.dirname(path), '.nsa_shot', os.path.basename(path) + '.json')


def _stamp(path):
    st = os.stat(path)
    return [VERSION, st.st_size, int(st.st_mtime)]


def read(files, workers=8, log=print):
    """{file: its reading}, from the cache where it's up to date, else read with tools/shot (`workers` at a time)."""
    out, todo = {}, []
    for f in files:
        c = _cache(f)
        try:
            with open(c, encoding='utf-8') as fh:
                r = json.load(fh)
            if r.get('stamp') == _stamp(f):
                out[f] = r
                continue
        except (OSError, ValueError):
            pass
        todo.append(f)
    if todo:
        exe = tool()
        log('Reading %d screenshots (about 3 s each, %d at a time) ...' % (len(todo), workers))
        chunks = [todo[i::workers] for i in range(workers) if todo[i::workers]]

        def run(chunk):
            r = subprocess.run([exe] + chunk, capture_output=True, text=True)
            got = {}
            for line in r.stdout.splitlines():
                d = json.loads(line)
                got[d['file']] = d
            return got

        with concurrent.futures.ThreadPoolExecutor(len(chunks)) as ex:
            for got in ex.map(run, chunks):
                for f, d in got.items():
                    d['stamp'] = _stamp(f)
                    os.makedirs(os.path.dirname(_cache(f)), exist_ok=True)
                    with open(_cache(f), 'w', encoding='utf-8') as fh:
                        json.dump(d, fh, ensure_ascii=False)
                    out[f] = d
    missing = [f for f in files if f not in out]
    if missing:
        raise RuntimeError('tools/shot read nothing from ' + ', '.join(missing[:5]))
    return out


# ---- a reading's text ----------------------------------------------------------------------------------------------

def text(r):
    return ' '.join(l[4] for l in r.get('lines', []))


def kind(r):
    """What a screenshot shows: 'ship' (a ship's own screen), 'fleet' (a player's fleet screen, or a sparring event's
    view of one: its card with "Server:", the "Sparring" button and the fleet's rows) or None."""
    if 'ship' in r:
        return 'ship'
    t = text(r)
    if 'Tap on the ship hull' in t or ('Challenge' in t and 'Flagship' in t) or \
            ('Server:' in t and 'Flagship' in t and 'Sparring' in t):
        return 'fleet'
    return None


def number(t):
    """'5.69K' or '5,69K' -> 5690, '27.33K' -> 27330, '950' -> 950, '18.908.129' or '18,908,129' -> 18908129: with K or M
    the last separator is the decimal point (the iPad wrote 5.69K, the Mac in a European locale 5,69K), without them
    the separators are thousands. None if it isn't a number."""
    t = t.strip().replace(' ', '').replace('К', 'K').replace('М', 'M').rstrip('.')
    m = re.match(r'^(\d+(?:[.,]\d+)*)([kKmM]?)$', t)
    if not m:
        return None
    digits, u = m.group(1), m.group(2).lower()
    if u and re.search(r'[.,]\d{1,2}$', digits):            # 4,62K / 27.33K / 1,08K: a decimal part
        whole, frac = re.split(r'[.,](?=\d{1,2}$)', digits)
        v = float(re.sub(r'[.,]', '', whole) + '.' + frac)
    else:
        v = float(re.sub(r'[.,]', '', digits))
    return int(round(v * (1e3 if u == 'k' else 1e6 if u == 'm' else 1)))


def _rows(lines, tol=14):
    """Lines grouped into rows by their vertical middle: [[line, ...] left to right]."""
    rows = []
    for l in sorted(lines, key=lambda l: (l[0] + l[2]) / 2):
        mid = (l[0] + l[2]) / 2
        if rows and abs(mid - rows[-1][0]) <= tol:
            rows[-1][1].append(l)
        else:
            rows.append([mid, [l]])
    return [sorted(r[1], key=lambda l: l[1]) for r in rows]


STATS = [('DPS', 'DPS'), ('ACU', 'ACU'), ('HP', 'HP'), ('SHD', 'SHD'), ('Armor', 'Armor'), ('EVD', 'EVD'), ('FTL', 'FTL'),
         ('SLS', 'SLS'), ('Resist Kinetic', 'res_kin'), ('Resist Beam', 'res_beam'), ('Resist Missile', 'res_mis')]
NEEDED = ('DPS', 'ACU', 'HP', 'SHD', 'Armor', 'EVD')      # what the replays rebuild a ship from (resistances: a lone 0)
CLASSES = {'frigate': 'FF', 'destroyer': 'DD', 'cruiser': 'CL', 'battlecruiser': 'BC', 'battleship': 'BB', 'dreadnought': 'DN',
           'carrier': 'CV'}
RARITY = {'orange': 'legendary', 'purple': 'epic', 'blue': 'blue', 'green': 'common', 'grey': 'common'}
SIZES = {'S': 'S', 's': 'S', '5': 'S', '$': 'S', 'M': 'M', 'm': 'M', 'L': 'L', 'l': 'L', '7': 'L'}   # 7: how it reads an L
SECTIONS = ('engine', 'weapons', 'armor', 'units')


def _lv(t):
    t = re.sub(r'(?<=[vV.:\s])[\]\[IiLl](?=[\dOo](?![\dOo]))', '1', t or '')   # "Lv:]1", "LV.I5", "LV.LO": 11, 15, 10
    t = re.sub(r'(?<=\d)[Oo]', '0', t)         # "LV.1O": 10 (Backstabber, Dec 10: kept as 1 against "LV.10")
    m = re.search(r'[vVyY][^0-9A-Za-z]{0,2}[A]?\s*(\d{1,2})(?!\d)', t or '') or re.match(r'^\s*1([12]\d|30)(?!\d)', t or '') \
        or re.search(r'(?<!\d)(\d{1,2})\s*L[vV]', t or '') \
        or re.match(r'^\s*[.:](\d{1,2})\s*$', t or '')                    # "110": the L read as a 1; ":10 LV": turned round
    return int(m.group(1)) if m and 1 <= int(m.group(1)) <= 30 else None


def _clean(t):
    return bool(re.fullmatch(r'\s*L[vV][.:]\s?\d{1,2}\s*', t or ''))


def _level(x):
    """An item slot's (level, sure): from its level band read black on white ('lvb'), else as it is ('lv'); not sure
    when only the second was read, or both cleanly ("Lv.1", "LV.11") but not alike. "Lv.20", also as read: "LV-18",
    "LV*10", "LVA12", "Lv:10R", "110" (the L read as a 1), ":10 LV", ".1"."""
    a, b = _lv(x.get('lvb')), _lv(x.get('lv'))
    if a is None:
        return b, False
    if b is not None and b != a and str(b).startswith(str(a)):  # the band's last digit cut off: "Lv.1" for "LV.10"
        return b, False                         # (Dec 10: DKING's Dygra, Backstabber's Honor, both 10 on the image)
    return a, b in (None, a) or not (_clean(x.get('lv')) or not _clean(x.get('lvb')))


def _size(t):
    """A slot's size letter as read ('M', '7' for an L, '-M', '- S'): S, M, L or None."""
    t = re.sub(r'[^A-Za-z0-9$]', '', t or '')
    return SIZES.get(t) if len(t) == 1 else None


def ship_screen(r, hulls=()):
    """A ship screen's reading as a loadout ship (without row, items and weapons: see items_of): hull, level, stars,
    class, power, leadership, the stats, the skills; 'slots' its item slots by section; 'flags' what couldn't be read."""
    sh, flags = {}, []
    s = r['ship']
    m = None
    for lines in (s['header'], s.get('header_b') or [], [l for l in r['lines'] if l[2] < 130 and l[1] > 330]):
        head = ' '.join(l[4] for l in sorted(lines, key=lambda l: l[1]))
        m = re.match(r'^\s*L[vV][.:,]?\s*(\d+)\s*(?:[|:iIl1!](?=\s))?\s*(.+?)\s*$', head)
        if m:
            break
    if m:
        sh['hull'], sh['level'] = _hull(m.group(2), hulls, flags), int(m.group(1))
    else:
        flags.append('the header: %r' % head)
        sh['hull'], sh['level'] = None, None
    sh['stars'] = s['stars']
    cls = [l[4] for l in r['lines'] if 300 < l[0] < 360 and l[1] < 320]
    word = ' '.join(cls).split()
    sh['class'] = next((CLASSES[w.lower()] for w in word if w.lower() in CLASSES), None)
    if sh['class'] is None:
        flags.append('the class: %r' % ' '.join(cls))
    seen = []                                   # the power as each reading has it: black on white, as it is, the page
    for lines in (s.get('power_b') or [], s['power'], [l for l in r['lines'] if 170 < l[0] < 260 and l[1] < 330]):
        for l in lines:
            t = l[4].replace(' ', '').replace('.', ',')
            if l[1] < 125 and len(t) > 1 and t[0] in '14' and re.match(r'^\d{1,3}(,\d{3})+$', t[1:]):
                t = t[1:]                       # the power icon read as a leading 1 or 4
            mm = re.search(r'\d{1,3}(?:,\d{3})+', t)
            if mm:
                seen.append(int(mm.group(0).replace(',', '')))
                break
    pm = max(seen, key=lambda v: (seen.count(v), -seen.index(v))) if seen else None
    sh['power'] = pm
    if pm is None:
        flags.append('the power: not read')
    elif len(set(seen)) > 1 and seen.count(pm) < 2:
        flags.append('the power: read as %s' % ' or '.join('{:,}'.format(v) for v in dict.fromkeys(seen)))
    sh['leadership'] = None                     # the number after the power ("888,859 | 154", or apart: "154")
    for lines in (s.get('power_b') or [], s['power']):
        rest = re.sub(r'\d{1,3}(?:[,.]\d{3})+', ' ', ' '.join(l[4] for l in sorted(lines, key=lambda l: l[1])))
        ld = [int(x) for x in re.findall(r'\d+', rest) if int(x) < 1000]
        if ld:
            sh['leadership'] = ld[-1]
            break
    if sh['leadership'] is None:
        flags.append('the leadership')
    title = [l for l in s['stats'] if l[4].strip() == 'Basic Stats']
    top = title[0][2] + 15 if title else 0     # a row this close under the title is cut off by it (the list scrolled)
    for row in _rows(s['stats']):
        lab = ' '.join(l[4] for l in row if l[1] < 330)
        val = [l[4] for l in row if l[1] >= 330]
        for name, key in STATS:
            if re.search(r'(^|\W)' + name + r'$', lab):
                if min(l[0] for l in row) < top:
                    break                       # half hidden: the frame where it shows whole has it
                if val and re.fullmatch(r'\d+[.,]\d{2}[1lI|]', val[-1].strip()):
                    val[-1] = val[-1].strip()[:-1] + 'K'     # "3.471", "11.17l": the K read as a 1 or an l
                v = number(val[-1]) if val else None
                if v is None and not val and key.startswith('res_'):
                    v = 0                       # a lone 0 the reading skips
                if v is None:
                    flags.append('%s: %r' % (name, val))
                sh[key] = v
    for name, key in STATS:
        if key not in sh and key != 'res_mis':      # Resist Missile: only where the list shows it (scrolled down)
            sh[key] = None
            if key in NEEDED:
                flags.append('no %s (the stats list scrolled down? on the Mac it shows 9 of its 11 rows: keep it at the top)' % name)
            else:
                flags.append('no %s' % name)
    sh['skills'] = skills(s['skills'])
    sh['slots'] = {sec: [x for x in s['slots'] if x['section'] == sec] for sec in SECTIONS}
    sh['flags'] = flags
    return sh


def _hull(raw, hulls, flags):
    raw = raw.strip(' *|.')
    if not hulls or raw in hulls:
        return raw
    import difflib
    m = difflib.get_close_matches(raw, list(hulls), 1, 0.75)
    if m:
        flags.append('hull read as %r, taken as %s' % (raw, m[0]))
        return m[0]
    flags.append('hull %r is not a known hull' % raw)
    return raw


def skills(lines):
    """The skill panel's lines as ['Name: what it does', ...]: a box's first line is its name."""
    out, cur, last = [], None, None
    for l in sorted(lines, key=lambda l: l[0]):
        if l[4].strip() == 'Ship Skill':
            continue
        if cur is None or l[0] - last > 22:
            cur = [l[4].strip(), []]
            out.append(cur)
        else:
            cur[1].append(l[4].strip())
        last = l[2]
    return ['%s: %s' % (n, ' '.join(d)) if d else n for n, d in out]


def fleet_screen(r):
    """A fleet screen's reading: {'player', 'server', 'fleet' (the number its header shows)}."""
    lines = r['lines']
    out = {'player': None, 'server': None, 'fleet': None}
    for l in lines:
        m = re.search(r'Server:\s*(\d+)', l[4])
        if m:
            out['server'] = int(m.group(1))
            near = lambda x, dy: x[2] <= l[0] + 4 and l[0] - x[0] < dy and abs((x[1] + x[3]) / 2 - (l[1] + l[3]) / 2) < 200
            # a sparring's card: "[USSx]llicariusll", then its strength ("27,82M"), then "Server: 311"
            tagged = [x for x in lines if near(x, 260) and re.match(r'^\s*[\[(][^\])]{1,8}[\])]\s*\S', x[4])]
            name = tagged or [x for x in lines if near(x, 90)]
            if name:
                out['player'] = max(name, key=lambda x: x[0])[4].strip()
    head = [l for l in lines if 430 < l[0] < 520 and l[1] > 1600]
    m = re.search(r'(\d+)\s*$', ' '.join(l[4] for l in head))
    out['fleet'] = int(m.group(1)) if m else None
    return out


# ---- item icons ----------------------------------------------------------------------------------------------------

ICONS = 'icons.json'            # in data/: the icons of known items
NEAR = 14.0                     # an icon this close (mean difference per colour value, 0-255) to a known one is that item
SPECIAL, EMPTY = '(special)', '(empty)'


def _vec(h):
    return bytes.fromhex(h)


def dist(a, b):
    return sum(map(abs, map(int.__sub__, a, b))) / len(a)


class Icons:
    """data/icons.json: icons of known items, each {"section", "size", "rarity", "item", "gun", "sig"}. "item" is the
    catalog name, "legendary L2" for a legendary without a name yet (its number on icon_sheets/1_legendary.png;
    icon_sheets/LegendaryItems names them), else its rarity; "(special)" the engine row's special slot, "(empty)" an
    empty slot. "sig": the art between the size letter and the level, 18 x 9 pixels RGB, hex."""

    def __init__(self, folder):
        self.path = os.path.join(folder, ICONS)
        self.doc = {'icons': []}
        if os.path.exists(self.path):
            with open(self.path, encoding='utf-8') as f:
                self.doc = json.load(f)
        self.icons = self.doc['icons']
        self._v = [_vec(i['sig']) for i in self.icons]
        self.names = legendary_names()

    def nearest(self, sig, section, size=None, items=True):
        """(distance, icon) of the nearest known icon in `section`: an item's (of `size`, if known), or with
        items=False the special or empty slot's."""
        v, best = _vec(sig), (1e9, None)
        for i, w in zip(self.icons, self._v):
            if i['section'] != section or (i['item'] not in (SPECIAL, EMPTY)) != items:
                continue
            if items and size and i.get('size') and i['size'] != size:
                continue
            d = dist(v, w)
            if d < best[0]:
                best = (d, i)
        return best

    def rival(self, sig, section, size, item):
        """(distance, item) of the nearest known icon of another item than `item` in `section` (an epic's name and
        "epic" count as one: the epics aren't all named)."""
        v, best = _vec(sig), (1e9, None)
        for i, w in zip(self.icons, self._v):
            if i['section'] != section or i['item'] in (SPECIAL, EMPTY) or (size and i.get('size') and i['size'] != size):
                continue
            if i['item'] == item or i['rarity'] != 'legendary' and i['rarity'] in (item, i['item']) or item == i['rarity']:
                continue
            d = dist(v, w)
            if d < best[0]:
                best = (d, i['item'])
        return best

    def by_gun(self, sig, size=None):
        """{gun type: the distance to its nearest known weapon icon (of `size`, if known)}."""
        v, out = _vec(sig), {}
        for i, w in zip(self.icons, self._v):
            g = i.get('gun')
            if i['section'] != 'weapons' or not g or (size and i.get('size') and i['size'] != size):
                continue
            d = dist(v, w)
            if d < out.get(g, 1e9):
                out[g] = d
        return out

    def add(self, sig, **lab):
        """Keep an icon of a known item, unless one of the same item already looks like it."""
        v = _vec(sig)
        for i, w in zip(self.icons, self._v):
            if all(i.get(k) == x for k, x in lab.items()) and dist(v, w) < NEAR / 2:
                return False
        self.icons.append(dict(lab, sig=sig))
        self._v.append(v)
        return True

    NOTE = ('The item icons of the opponents\' ship screens, for nsa.py import-fight (nsalib/screens.py): learnt from the '
            'loadouts checked by hand (import-fight --learn). item: the catalog name, "legendary L2" for a legendary '
            'without a name yet (icon_sheets/LegendaryItems names it), else the rarity; "(special)" the engine row\'s '
            'special slot, "(empty)" an empty slot. gun: a weapon\'s type. sig: the art between the size letter and the '
            'level, 18 x 9 pixels RGB in hex. A screen\'s icon is the item of the nearest one here, if near enough.')

    def save(self):
        self.icons.sort(key=lambda i: (SECTIONS.index(i['section']), i.get('size') or '', i['item']))
        with open(self.path, 'w', encoding='utf-8') as f:
            f.write('{\n "_note": %s,\n "icons": [\n%s\n ]\n}\n' % (
                json.dumps(self.NOTE, ensure_ascii=False),
                ',\n'.join('  ' + json.dumps(i, ensure_ascii=False) for i in self.icons)))

    def name(self, item):
        """The catalog name for 'legendary L2' once icon_sheets/LegendaryItems names it."""
        m = re.match(r'legendary (L\d+)$', item)
        return self.names.get(m.group(1), item) if m else item


def catalog_name(name, catalog):
    """`name` as the catalog spells it ("Kassak PE" -> "Kassák PE"), if it's there but for the accents."""
    if name in catalog:
        return name
    import unicodedata
    flat = lambda t: unicodedata.normalize('NFKD', t).encode('ascii', 'ignore').decode().lower()
    return next((n for n in catalog if flat(n) == flat(name)), name)


def legendary_names():
    """icon_sheets/LegendaryItems: "L15 = Russolo GC" lines -> {'L15': 'Russolo GC'}; "L113/L121 = Bondar AKS" names both."""
    p = os.path.join(ROOT, 'icon_sheets', 'LegendaryItems')
    out = {}
    if os.path.exists(p):
        for line in open(p, encoding='utf-8'):
            if '=' in line:
                k, v = line.split('=', 1)
                for x in k.split('/'):
                    if x.strip() and '/' not in v:
                        out[x.strip()] = v.strip()
    return out


def learn(lib, readings, doc, templates=None, catalog=None):
    """Add the icons of a loadout checked by hand (its ships' "img" screenshots read in `readings`) to the library;
    templates: {hull: ships.json's copy}, for the slots' sizes; catalog: a named weapon's type from there (before the
    loadout's own). How many icons it added."""
    by_img = {os.path.splitext(os.path.basename(f))[0]: r for f, r in readings.items()}
    n = 0
    for f, ships in doc['fleets'].items():
        for sh in ships:
            r = by_img.get(sh.get('img'))
            if not r or 'ship' not in r:
                continue
            slots = {sec: [x for x in r['ship']['slots'] if x['section'] == sec and 'sig' in x] for sec in SECTIONS}
            for sec in SECTIONS:
                lv, items = sh['components'].get(sec) or [], sh['items'].get(sec) or []
                known = slot_sizes((templates or {}).get(sh['hull']), sec)
                guns = list(sh.get('weapons') or []) if sec == 'weapons' else []
                gi = 0
                for k, x in enumerate(slots[sec]):
                    if k < len(lv):
                        if lv[k] is None:
                            n += lib.add(x['sig'], section=sec, item=EMPTY)
                            continue
                        it = items[k]
                        t = (catalog or {}).get(it)
                        rar = it.split()[0] if it.split()[0] in ('legendary', 'epic', 'blue', 'common') else \
                            t.rarity if t is not None and t.rarity in ('legendary', 'epic', 'blue', 'common') else 'legendary'
                        lab = {'section': sec, 'size': _size(x.get('size')) or (known[k] if known and k < len(known) else None),
                               'rarity': rar, 'item': it}
                        if sec == 'weapons' and gi < len(guns):
                            lab['size'], lab['gun'] = guns[gi].split()
                            if t is not None and t.gun:
                                lab['gun'] = t.gun
                            gi += 1
                        n += lib.add(x['sig'], **lab)
                    elif k == len(lv) and sec == 'engine' and sum(x['votes'].values()) > 60:
                        n += lib.add(x['sig'], section=sec, item=SPECIAL)
    return n


# ---- a loadout from the screens ------------------------------------------------------------------------------------

SLIVER = (0.02, 0.1)            # this share of glowing pixels at the skill panel's edge: a 7th weapon hidden behind it
GUN_ACU = {'kin': 2300, 'mis': 4400, 'beam': 6700}     # a weapon's accuracy on the screens, about


def slot_sizes(tm, sec):
    """A hull's slot sizes in a section, left to right: "2M 5S" -> ['M', 'M', 'S', 'S', 'S', 'S', 'S']; None unknown."""
    spec = ((tm or {}).get('slots') or {}).get(sec.capitalize())
    if not spec:
        return None
    out = []
    for part in spec.split():
        m = re.match(r'^(\d+)([SML])$', part)
        if not m:
            return None
        out += [m.group(2)] * int(m.group(1))
    return out


def items_of(sh, lib, catalog, flags, tm=None, unnamed=None):
    """The ship's items from its slots: components (levels, None for an empty slot), items, weapons, hidden_weapons.
    tm: the hull's template (ships.json's copy of the hull): its slots tell the 7th weapon hidden behind the skill
    panel, and a slot's size where its item's size letter wasn't read (an item can be smaller than its slot).
    unnamed: where given, each legendary without a name is added to it (its section, place in the list, slot, size,
    icon), for number_icons."""
    comps, items, weapons = {}, {}, []
    for sec in SECTIONS:
        lv, its = [], []
        known = slot_sizes(tm, sec)
        for x in sh['slots'][sec]:
            if 'sig' not in x:
                continue
            (level, sure), size = _level(x), _size(x.get('size'))
            slot = known[len(lv)] if known and len(lv) < len(known) else None
            glow = sum(x['votes'].values())
            if level is None:
                de, e = lib.nearest(x['sig'], sec, items=False)
                di, i = lib.nearest(x['sig'], sec, size)
                if e and de < NEAR / 2 and de <= di:
                    if e['item'] == EMPTY:
                        lv.append(None)
                        its.append(None)
                    continue                    # the engine's special slot
                if x['grey'] < 10 or not (i and di < NEAR / 2):
                    break                       # past the last slot (an item has its level's white letters)
                flags.append('%s slot %d: no level read' % (sec, x['slot'] + 1))
            if level is not None and not sure:
                flags.append('%s slot %d: the level (%d) read once or two ways (%r, %r)' % (
                    sec, x['slot'] + 1, level, x.get('lvb'), x.get('lv')))
            d, i = lib.nearest(x['sig'], sec, size)
            if i and d < NEAR:
                name = catalog_name(lib.name(i['item']), catalog)
                size = size or i.get('size')
                d2, other = lib.rival(x['sig'], sec, size, i['item'])
                if other and d2 < d + 1.0:
                    flags.append('%s slot %d: looks like %s or %s' % (sec, x['slot'] + 1, name, lib.name(other)))
            else:
                rar = RARITY[max(sorted(x['votes']), key=lambda k: x['votes'][k])] if x['votes'] else 'common'
                name = rar if rar != 'legendary' else 'legendary ?'
                if rar == 'legendary':
                    flags.append('%s slot %d: a legendary icon not known yet' % (sec, x['slot'] + 1))
            size = size or slot                 # an item can be smaller than its slot: the letter read comes first
            if unnamed is not None and name.startswith('legendary') and name not in catalog:
                unnamed.append({'section': sec, 'index': len(its), 'slot': x['slot'], 'size': size, 'sig': x['sig'],
                                'item': name, 'cx': x['cx'], 'cy': x['cy'], 'path': x.get('_path'), 'w': x.get('_w'),
                                'h': x.get('_h')})
            lv.append(level)
            its.append(name)
            if sec == 'weapons':
                t = catalog.get(name)
                if t is not None and t.gun:
                    gun = t.gun
                elif i and d < NEAR and _clear(lib.by_gun(x['sig'], size)):
                    gun = i.get('gun')
                else:
                    gun = None                  # an icon not known: settled below, with the others and the accuracy
                if not size:
                    flags.append('weapons slot %d: no size read' % (x['slot'] + 1))
                weapons.append({'size': size or 'M', 'gun': gun, 'slot': x['slot'], 'sig': x['sig']})
        comps[sec], items[sec] = lv, its
    known = slot_sizes(tm, 'weapons')
    if known:
        hidden = len(known) - len(weapons) if len(weapons) == 6 and len(known) > 6 else 0
    else:
        hidden = sum(1 for x in sh['slots']['weapons'] if SLIVER[0] < x.get('sliver', 0) < SLIVER[1])
    _guns(weapons, hidden, sh.get('ACU'), lib, flags)
    return comps, items, ['%s %s' % (w['size'], w['gun']) for w in weapons], hidden


def _clear(near, margin=2.0):
    """True if one weapon type's known icons look clearly nearest (plain blue and common icons can look the same
    whatever the type)."""
    d = sorted(near.values())
    return len(d) < 2 or d[1] - d[0] >= margin


def _guns(weapons, hidden, acu, lib, flags):
    """The type of each weapon whose icon isn't known: weapons that look alike share one; each group's type is the
    one whose known icons look nearest, unless another fits the ship's accuracy (about the mean of its weapons' by
    type, give or take 300) clearly better."""
    todo = [w for w in weapons if w['gun'] is None]
    if not todo:
        return
    groups = []
    for w in todo:
        g = next((g for g in groups if dist(_vec(g[0]['sig']), _vec(w['sig'])) < NEAR), None)
        if g:
            g.append(w)
        else:
            groups.append([w])
    near = [lib.by_gun(g[0]['sig'], g[0]['size']) or {'kin': 0.0} for g in groups]
    import itertools
    best = None
    for combo in itertools.product(*[sorted(n) for n in near]):
        for g, k in zip(groups, combo):
            for w in g:
                w['gun'] = k
        cost = sum(n[k] - min(n.values()) for n, k in zip(near, combo)) / 4.0
        if acu:
            kinds = [w['gun'] for w in weapons] + [weapons[-1]['gun']] * hidden
            cost += abs(sum(GUN_ACU[k] for k in kinds) / len(kinds) - acu) / 300.0
        if best is None or cost < best[0]:
            best = (cost, combo)
    for g, k in zip(groups, best[1]):
        for w in g:
            w['gun'] = k
        flags.append('weapons slot %s: the type (%s) by the icons it looks like and the accuracy (an icon not known '
                     'yet, or like known ones of two types)' % (', '.join(str(w['slot'] + 1) for w in g), k))


def report_fleets(rep):
    """A report's opponent_detail as {fleet: [[hull, row], ...]}: "Dygra, Gloon, Lam (Front)": the row goes with the
    names before it."""
    out = {}
    for f, det in (rep.get('opponent_detail') or {}).items():
        sa = []
        for x in (det.get('ships') or '').split(','):
            m = re.match(r"\s*(.*?)\s*(?:\((\w+)\))?\s*$", x)
            if m and m.group(1):
                sa.append([m.group(1), m.group(2)])
        row = None
        for e in reversed(sa):
            if e[1]:
                row = e[1]
            else:
                e[1] = row
        out[f] = sa
    return out


ASPECT = 2360 / 1640            # the iPad's screens' shape: tools/shot.swift maps its places onto taller ones, not wider
FIELDS = ('hull', 'row', 'level', 'stars', 'class', 'power', 'leadership', 'DPS', 'ACU', 'HP', 'SHD', 'Armor', 'EVD', 'FTL',
          'SLS', 'res_kin', 'res_beam', 'res_mis', 'components', 'items', 'weapons', 'hidden_weapons', 'skills', 'img')


# a ship screen with these on it is still fading in over the fleet screen or a sparring's view: half of each, read as
# a ship of its own with no stats (Dec 10: 41 of 236 frames made 13 phantom ships); its own frames follow
THROUGH = re.compile(r'Collaborative Simulation|Remaining attempts|In Progress|Server:\s*\d')


def loadout(readings, data, lib, rep=None, templates=None):
    """One opponent's loadout from its fleet screens and ship screens (in file order). With the fight report, its
    opponent_detail sorts the ship screens into its fleets (each fleet's screens one after the other, in any order of
    the fleets: cut where the fleet screens before them change fleet (_screen_split), else matched by their hulls
    (_segments)) and gives the ships' rows; without it each fleet screen starts a fleet. A ship the report's list
    lacks (cut off at its end) gets the row its hull, else its class, has most in the loadouts so far, of the rows
    the list hasn't passed yet (_usual_row). (doc, problems): problems lists what to check on the images, as
    (image, what)."""
    hulls = set(s.hull for s in data.ships.values())
    for lo in data.loadouts.values():
        hulls |= set(sh['hull'] for ships in lo['fleets'].values() for sh in ships)
    if templates is None:
        from .duel import templates as tmpl
        templates = tmpl(data)
    from .fightreport import kind as report_kind
    ships, starts, problems, players, others = [], [], [], [], []
    run, last = [], None                        # the ship frames since the last other screen
    labels, cur = [], [None]                    # each ship's fleet, as the last fleet screen before it reads it
    def end_run():
        for sh, flags in _one_ship(run):        # its items again, from its frames' slots as most of them read them
            flags = [x for x in flags if not ITEM_FLAG.match(x)]
            un = []
            comps, items, weapons, hidden = items_of(sh, lib, data.catalog, flags, templates.get(sh['hull']), un)
            sh.update(components=comps, items=items, weapons=weapons, _unnamed=un)
            if hidden:
                sh['hidden_weapons'] = hidden
            del sh['slots']
            problems.extend((sh['img'], x) for x in flags)
            ships.append(sh)
            labels.append(cur[0])
        run.clear()
    for f in sorted(readings):
        r, img = readings[f], os.path.splitext(os.path.basename(f))[0]
        k = kind(r)
        if k != 'ship':
            end_run()
        if k == 'fleet':
            fs = fleet_screen(r)
            players.append(fs['player'])
            starts.append((len(ships), fs['fleet'], img))
            if fs['fleet'] is not None and 1 <= fs['fleet'] <= 9:     # "68", "75": other numbers read there
                cur[0] = fs['fleet']
        elif k == 'ship':
            if THROUGH.search(text(r)):         # the fleet or sparring screen showing through: a ship screen fading in
                others.append(img)
                continue
            if r['w'] / r['h'] > 1.02 * ASPECT:
                problems.append((img, 'a %dx%d screen: wider than the iPad\'s (%.2f:1), a layout the reading isn\'t '
                                      'measured on: left out (a taller window, as the Mac\'s 4:3, is fine)' % (r['w'], r['h'], ASPECT)))
                continue
            sh = ship_screen(r, hulls)
            flags = sh.pop('flags')
            for x in (x for xs in sh['slots'].values() for x in xs):
                x.update(_path=f, _w=r['w'], _h=r['h'])      # the frame a slot was read on (an icon's sheet)
            sh['img'] = img
            items_of(sh, lib, data.catalog, flags, templates.get(sh['hull']))   # its flags: which frame reads best
            run.append((sh, flags))
        elif report_kind(r) is None:
            others.append(img)
    end_run()
    if others:                                  # a video's transitions and animations: expected, one line for all
        problems.append((others[0], '%d screens neither a fleet, ship nor report screen, left out (%s)' % (
            len(others), ', '.join(others[:8]) + (' ...' if len(others) > 8 else ''))))
    det = report_fleets(rep) if rep else {}
    if det:
        hl = [sh['hull'] for sh in ships]
        blocks = _segments(hl, det)
        # the fleet screens' cut, where it matches as many of the report's ships: a list the report cut off (Finan,
        # Dec 10: its Fleet 4 as Caelum alone) doesn't cap that fleet's screens at its length (+3), so they don't
        # spill into the fleets next to it
        by_screens = _screen_split(hl, labels, det)
        if by_screens and _split_overlap(hl, by_screens, det) >= _split_overlap(hl, blocks, det):
            blocks = by_screens
        used = set(i for _, a, b in blocks for i in range(a, b))
        problems += [(sh['img'], 'matches none of the report\'s fleets: left out') for i, sh in enumerate(ships) if i not in used]
    else:
        cut = [(a, str(n) if n is not None else str(k + 1), img) for k, (a, n, img) in enumerate(starts)]
        if not cut or cut[0][0] > 0:
            cut.insert(0, (0, '1' if not cut else '?', ships[0]['img'] if ships else ''))
        blocks = [(f, a, cut[k + 1][0] if k + 1 < len(cut) else len(ships)) for k, (a, f, _) in enumerate(cut)]
        problems += [(img, 'fleet number %s from the fleet screen (no report: check it)' % f) for (_, f, img) in cut]
    if det:
        blocks = [(f, a, b) for f, a, b in blocks]
        for k, (f, a, b) in enumerate(blocks):
            run = _merge_repeats(ships[a:b], [e[0] for e in det[f]], problems)
            ships[a:b] = run + [None] * (b - a - len(run))       # keep the indices; the Nones are dropped below
    fleets, usual = {}, _usual_rows(data)
    for f, a, b in blocks:
        sa = [list(e) + [False] for e in det.get(f, [])]
        run = [x for x in ships[a:b] if x is not None]
        for sh in run:
            e = next((e for e in sa if not e[2] and e[0] == sh['hull']), None)
            if e:
                e[2] = True
                sh['row'] = e[1]
        for sh in run:
            if 'row' in sh:
                continue
            if det and len(run) == len(sa) + 1 and sa and all(x[2] for x in sa):
                sh['row'] = sa[-1][1]           # the one ship the report's list lacks (cut at its bottom): its last row
                problems.append((sh['img'], '%s: not in the report\'s fleet %s list (cut off at its end?): row %s, '
                                            'the list\'s last, guessed' % (sh['hull'], f, sh['row'])))
            elif det and sa and all(x[2] for x in sa):
                sh['row'] = _usual_row(usual, sh, sa[-1][1])   # more than one the list lacks: where its hull usually is
                problems.append((sh['img'], '%s: not in the report\'s fleet %s list (cut off at its end?): row %s, '
                                            'guessed (where its hull or class is most in the loadouts)' % (sh['hull'], f, sh['row'])))
            else:
                sh['row'] = None
                problems.append((sh['img'], '%s: no row (%s)' % (sh['hull'], 'not in the report\'s fleet %s' % f if det else 'no report')))
        if det.get(f) and any(not e[2] for e in sa):
            problems.append((ships[a]['img'], 'fleet %s: the report lists %s, no screen for them' % (
                f, ', '.join(e[0] for e in sa if not e[2]))))
        if b > a:
            fleets.setdefault(f, []).extend({k: sh[k] for k in FIELDS if k in sh} for sh in ships[a:b] if sh is not None)
    icons = number_icons([sh for sh in ships if sh is not None], lib, problems)   # the fleets share the item lists
    for f in det:
        if f not in fleets:
            problems.append(('', 'fleet %s of the report: no ship screens' % f))
    player = max(set(p for p in players if p), key=players.count, default=None)
    doc = {'player': (rep or {}).get('opponent') or player, 'seen': None, 'fleets': dict(sorted(fleets.items(), key=lambda kv: kv[0])),
           '_icons': icons}
    return doc, problems


def ship_place(w, h, x, y):
    """A place of the reference (iPad) ship screen in a w x h one's pixels, as tools/shot.swift maps it: the layout
    scaled to fit, the lower part (from y 500) at the bottom."""
    sc = min(w / 2360.0, h / 1640.0)
    return x * sc + (w - 2360 * sc) / 2, y * sc + ((h - 1640 * sc) if y >= 500 else 0), sc


def legendary_numbers(lib):
    """The L-numbers given so far: icon_sheets/LegendaryItems' and the library's."""
    got = set(int(k[1:]) for k in lib.names if re.match(r'L\d+$', k))
    got |= set(int(m.group(1)) for i in lib.icons for m in [re.match(r'legendary L(\d+)$', i['item'])] if m)
    return got


def number_icons(ships, lib, problems):
    """The ships' legendaries without a name numbered as icon_sheets/1_legendary.png's (L123, ...): one number per
    icon, look-alikes of one section and size one number, an icon the library knows unnamed its number. Their items
    become "legendary L123", the new icons go into the library (unnamed), and the problems say which number. The
    sheet's tiles: [{'number', 'path', 'x', 'y', 'w', 'h', 'caption'}], one per number (the first ship seen)."""
    nxt = max(legendary_numbers(lib) or {0}) + 1
    groups = []                                 # [number, section, size, sig, [entries]]
    for sh in ships:
        for u in sh.get('_unnamed', []):
            m = re.match(r'legendary L(\d+)$', u['item'])
            if m:
                no = int(m.group(1))
                g = next((g for g in groups if g[0] == no), None)
            else:
                g = next((g for g in groups if g[1] == u['section'] and (not g[2] or not u['size'] or g[2] == u['size'])
                          and dist(_vec(g[3]), _vec(u['sig'])) < NEAR), None)
                no = g[0] if g else None
            if g is None:
                if no is None:
                    no, nxt = nxt, nxt + 1
                    lib.add(u['sig'], section=u['section'], size=u['size'], rarity='legendary', item='legendary L%d' % no)
                g = [no, u['section'], u['size'], u['sig'], []]
                groups.append(g)
            g[4].append((sh, u))
            sh['items'][u['section']][u['index']] = 'legendary L%d' % no
            key = '%s slot %d: a legendary icon not known yet' % (u['section'], u['slot'] + 1)
            for k, (img, what) in enumerate(problems):
                if img == sh['img'] and what == key:
                    problems[k] = (img, '%s slot %d: legendary L%d, not named yet (name it in icon_sheets/LegendaryItems)' % (
                        u['section'], u['slot'] + 1, no))
    tiles = []
    for no, sec, size, sig, entries in sorted(groups):
        sh, u = entries[0]
        x, y, sc = ship_place(u['w'], u['h'], u['cx'] - 65, u['cy'] - 65)
        tiles.append({'number': no, 'path': u['path'], 'x': round(x), 'y': round(y), 'w': round(130 * sc), 'h': round(130 * sc),
                      'caption': 'L%d|%s %s, %d ship%s|%s %s' % (no, sec, size or '?', len(entries), '' if len(entries) == 1 else 's',
                                                                 sh['img'], sh['hull'])})
    return tiles


def _one_ship(run):
    """A run of ship frames with no other screen between them: [(ship, flags)]. Frames of one hull and level, one after
    the other, are one ship seen more than once (a video's frames, or its stats list scrolled): the frame read best
    (most stats, fewest flags) with what it lacks from the others. Where the run changes hull or level, another ship
    starts; a frame whose hull or level wasn't read goes with its neighbours. A run of three ships or more is
    screenshots, one ship after the other (the iPad's): each frame is its own ship there, twins of one build too
    (_merge_repeats joins a ship's repeats by the report's ship lists)."""
    groups = []
    for sh, flags in run:
        key = (sh.get('hull'), sh.get('level'))
        if groups and (None in key or groups[-1][0] == key or None in groups[-1][0]):
            if None in groups[-1][0]:
                groups[-1][0] = key
            groups[-1][1].append((sh, flags))
        else:
            groups.append([key, [(sh, flags)]])
    if len(groups) >= 3:                        # screenshots, a fleet's ships one after the other: each its own
        return [(sh, list(flags)) for sh, flags in run]
    out = []
    for key, frames in groups:
        best = max(frames, key=lambda x: (sum(1 for n, k in STATS if x[0].get(k) is not None), -len(x[1])))
        sh, flags = dict(best[0]), list(best[1])
        for o, _ in frames:
            for k, v in o.items():
                if sh.get(k) is None and v is not None:
                    sh[k] = v
        flags = [x for x in flags if not (x.startswith('no ') and sh.get(_stat_key(x)) is not None)]
        if len(frames) > 1:
            sh['img'] = best[0]['img']
            if sh.get('slots'):
                sh['slots'] = _vote_slots([f[0].get('slots') or {} for f in frames], sh['slots'])
        out.append((sh, flags))
    return out


ITEM_FLAG = re.compile(r'^(engine|weapons|armor|units) slot')   # items_of's flags


def _vote_slots(frames, base):
    """A ship's item slots (base: its best frame's) as most of its frames read them: a video holds a ship screen for
    several frames, and one frame misreads a level that the others read right (Backstabber, Dec 10: Agony Hecate's
    first unit 'LV71' or 'Lv:]1' on three frames, 'Lv.11' on one; DKING's Kaunuzoth 'LVH' for 1). Each slot takes the
    level most frames give, a clean one (sure) counting twice, as a frame that reads it surely has it; its icon stays
    the best frame's (another frame's can be still fading in: a legendary not known, a weapon's type not sure)."""
    out = {}
    for sec, xs in base.items():
        new = []
        for x in xs:
            votes = {}
            for sl in frames:
                for s in sl.get(sec, []):
                    if s.get('slot') == x.get('slot') and 'sig' in s:
                        lv, sure = _level(s)
                        if lv is not None:
                            votes.setdefault(lv, []).append((sure, s))
            if not votes or 'sig' not in x:
                new.append(x)
                continue
            lv = max(votes, key=lambda v: (sum(2 if su else 1 for su, _ in votes[v]), v == _level(x)[0]))
            pick = next((s for su, s in votes[lv] if su), votes[lv][0][1])
            new.append(dict(x, lvb=pick.get('lvb'), lv=pick.get('lv')))     # its icon as the best frame shows it
        out[sec] = new
    return out


def _merge_repeats(run, listed, problems):
    """A fleet's ship screens with one ship's repeated frames (its stats list scrolled the other way) made one, where
    the report lists fewer ships of that hull than there are frames: the frames of one hull and power, one after the
    other, merged (what one doesn't show, the other does; a level read two ways, as "Lv.1 | Koliada" for 11, keeps the
    first and is listed). Twins of one build stay apart while the report lists them both."""
    out = []
    for sh in run:
        prev = out[-1] if out else None
        if prev and all(prev.get(k) == sh.get(k) for k in ('hull', 'power')) and prev.get('power') is not None and \
                sum(1 for x in out if x['hull'] == sh['hull']) >= listed.count(sh['hull']):
            if None not in (prev.get('level'), sh.get('level')) and prev['level'] != sh['level']:
                problems.append((prev['img'], '%s: the level read %s here and %s on %s (its frames merged, power %s on '
                                              'both): %s kept' % (prev['hull'], prev['level'], sh['level'], sh['img'],
                                                                 prev['power'], prev['level'])))
            for k, v in sh.items():
                if prev.get(k) is None and v is not None:
                    prev[k] = v
            problems[:] = [p for p in problems if p[0] != sh['img'] and
                           not (p[0] == prev['img'] and p[1].startswith('no ') and prev.get(_stat_key(p[1])) is not None)]
            continue
        out.append(sh)
    return out


def _stat_key(what):
    """'no DPS (...)' -> 'DPS'."""
    name = what[3:].split(' (')[0]
    return next((key for n, key in STATS if n == name), None)


def _segments(hulls, det):
    """The ship screens (their hulls, in order) cut into runs, one per fleet of the report, each run matched to the
    fleet whose hulls it has: [(fleet, start, end)]. A run may miss up to two of its fleet's ships or have three more
    (a ship's frames twice, its stats list scrolled); a screen no run takes is left out."""
    fl = {f: [e[0] for e in v] for f, v in det.items()}
    keys = sorted(fl)
    n = len(hulls)
    best = {(0, 0): (0.0, None)}
    for i in range(n + 1):
        for mask in range(1 << len(keys)):
            cur = best.get((i, mask))
            if cur is None or i == n:
                continue
            cand = [((i + 1, mask), cur[0] - 1.0, (i, mask, None, i + 1))]      # a screen left out
            for j, f in enumerate(keys):
                if mask >> j & 1:
                    continue
                m = len(fl[f])
                for L in range(max(1, m - 2), m + 4):       # up to 3 frames more: a ship's stats seen twice
                    if i + L > n:
                        break
                    ov = _overlap(hulls[i:i + L], fl[f])
                    cand.append(((i + L, mask | 1 << j), cur[0] + 2 * ov - L - 0.2 * (m - ov), (i, mask, f, i + L)))
            for key, sc, back in cand:
                if key not in best or sc > best[key][0]:
                    best[key] = (sc, back)
    end = max((k for k in best if k[0] == n), key=lambda k: best[k][0])
    out = []
    while best[end][1] is not None:
        i, mask, f, e = best[end][1]
        if f is not None:
            out.append((f, i, e))
        end = (i, mask)
    return sorted(out, key=lambda x: x[1])


def _screen_split(hulls, labels, det):
    """The ship screens cut where the fleet screens before them change fleet, each run matched to the report's fleet
    whose hulls it has most (a fleet screen's numbering can differ from the report's: momoyu, Nov 28), the number as
    the tie-break: [(fleet, start, end)], or None where it can't stand alone (a fleet number not read, a fleet seen
    twice, not one run per fleet of the report). A ship whose fleet screen reads otherwise than both its neighbours'
    is taken for a misread."""
    lab = list(labels)
    for i in range(1, len(lab)):
        if lab[i] is None:
            lab[i] = lab[i - 1]
    for i in range(len(lab) - 2, -1, -1):
        if lab[i] is None:
            lab[i] = lab[i + 1]
    if not lab or None in lab:
        return None
    for i in range(1, len(lab) - 1):
        if lab[i - 1] == lab[i + 1] != lab[i]:
            lab[i] = lab[i - 1]
    runs = []
    for i, x in enumerate(lab):
        if runs and runs[-1][0] == x:
            runs[-1][2] = i + 1
        else:
            runs.append([x, i, i + 1])
    if len(set(x for x, _, _ in runs)) != len(runs) or len(runs) != len(det):
        return None
    fl = {f: [e[0] for e in v] for f, v in det.items()}
    best = max(itertools.permutations(sorted(fl)), key=lambda perm: (
        sum(_overlap(hulls[a:b], fl[f]) for (_, a, b), f in zip(runs, perm)),
        sum(1 for (x, _, _), f in zip(runs, perm) if str(x) == str(f))))
    return [(f, a, b) for (_, a, b), f in zip(runs, best)]


def _split_overlap(hulls, blocks, det):
    """How many of the report's listed ships a cut into fleets matches."""
    return sum(_overlap(hulls[a:b], [e[0] for e in det[f]]) for f, a, b in blocks)


ROWS = ('Flagship', 'Front', 'Main', 'Rear')        # the order of a Smart Analysis list


def _usual_rows(data):
    """The rows the hulls and classes have in the loadouts so far: {('hull' | 'class', name): Counter}."""
    out = {}
    for lo in data.loadouts.values():
        for lst in lo['fleets'].values():
            for sh in lst:
                row = (sh.get('row') or '').capitalize()
                if row in ROWS[1:]:
                    for key in (('hull', sh['hull']), ('class', sh.get('class'))):
                        out.setdefault(key, Counter())[row] += 1
    return out


def _usual_row(usual, sh, last):
    """A ship the report's list lacks: the row its hull (else its class) has most, of the rows from the list's last
    on (the list runs Flagship, Front, Main, Rear); Main where nothing is known."""
    last = (last or 'Front').capitalize()
    ok = [x for x in ROWS[max(1, ROWS.index(last)) if last in ROWS else 1:]]
    for key in (('hull', sh['hull']), ('class', sh.get('class'))):
        c = usual.get(key)
        if c and any(c[x] for x in ok):
            return max(ok, key=lambda x: (c[x], -ok.index(x)))
    return 'Main' if 'Main' in ok else ok[0]


def _overlap(a, b):
    b = list(b)
    n = 0
    for x in a:
        if x in b:
            b.remove(x)
            n += 1
    return n


# ---- a batch of screenshots ----------------------------------------------------------------------------------------

IMAGES = ('.png', '.jpg', '.jpeg', '.heic')
LOOKALIKE = str.maketrans('АВСЕНКМОРТХУаеорсухк', 'ABCEHKMOPTXYaeopcyxk')   # Cyrillic letters read for Latin ones


def image_files(paths):
    """The screenshots named, folders' screenshots included, sorted by name (the order they were taken)."""
    out = []
    for p in paths:
        if os.path.isdir(p):
            out += [os.path.join(p, f) for f in os.listdir(p) if f.lower().endswith(IMAGES) and not f.startswith('.')]
        elif os.path.exists(p):
            out.append(p)
    return sorted(set(out), key=lambda f: (os.path.basename(f).lower(), f))


def plain(name):
    """A player's name to compare: without a clan tag "(FLLB)", Cyrillic look-alikes as Latin, lower case."""
    return re.sub(r'^\s*[\[(][^\])]*[\])]\s*', '', name or '').translate(LOOKALIKE).strip().lower()


def same_player(a, b):
    """Two players' names the same, as read: "Crownstec", "Crownstec-" and "Crownistec" are one."""
    import difflib
    a, b = plain(a), plain(b)
    return a == b or difflib.SequenceMatcher(None, a, b).ratio() >= 0.8


def by_player(readings):
    """The readings cut where a fleet screen shows another player: [(player, {file: reading})], in file order."""
    out = []
    for f in sorted(readings, key=lambda f: (os.path.basename(f).lower(), f)):
        r = readings[f]
        if kind(r) == 'fleet':
            p = fleet_screen(r)['player']
            if out and out[-1][0] is None and p:
                out[-1] = (p, out[-1][1])       # the screens before the first fleet screen: its player's
            elif not out or (p and not same_player(p, out[-1][0] or p)):
                out.append((p, {}))
        elif not out:
            out.append((None, {}))
        out[-1][1][f] = r
    return out


def report_for(data, player):
    """The newest fight report against `player` (by its name, clan tag aside), or None."""
    reps = [r for r in data.fights if player and same_player(r.get('opponent'), player)]
    return max(reps, key=lambda r: (str(r.get('date', '')), r.get('name', '')), default=None)


# ---- capturing the game window on the Mac --------------------------------------------------------------------------

CAPTURE = os.path.join(ROOT, 'tools', 'capture')
VIDEO = 'video.mov'             # a capture folder's recording


def record(video, minutes=0, log=print):
    """Record the game window into `video` (tools/capture.swift) until Ctrl+C (or `minutes`); it only looks. True
    when recorded; None if macOS doesn't let it record the screen yet, False if the game's window isn't there."""
    exe = tool(CAPTURE, ['-parse-as-library'])
    os.makedirs(os.path.dirname(os.path.abspath(video)), exist_ok=True)
    p = subprocess.Popen([exe, 'record', video, str(minutes)], stdout=subprocess.PIPE, text=True)
    state = True
    while True:
        try:                                    # Ctrl+C reaches the recorder too: it finishes the video, then ends
            for line in p.stdout:
                line = line.strip()
                if line == 'no-permission':
                    state = None
                elif line == 'no-window':
                    state = False
                elif line.startswith('recording'):
                    log('Recording the game window (%s)... Ctrl+C stops.' % line.split()[1])
                elif line.startswith('recorded'):
                    log('Recorded %s s.' % line.split()[1])
            p.wait()
            break
        except KeyboardInterrupt:
            log('Stopping: finishing the video...')
    return state if p.returncode in (0, 2, 3) else False


def frames(video, folder, per_second=4, log=print):
    """The frames worth reading from a recording, into `folder` (0001.png ...): one each time the screen changed and
    then held still, or its text is mostly new (a list going on scrolling); a screen saved already isn't again."""
    exe = tool(CAPTURE, ['-parse-as-library'])
    p = subprocess.Popen([exe, 'frames', video, folder, str(per_second)], stdout=subprocess.PIPE, text=True)
    out = []
    for line in p.stdout:
        if line.startswith('saved '):
            out.append(line.split()[1])
        elif line.startswith('error'):
            raise RuntimeError(line.strip())
    p.wait()
    log('%d frames from %s.' % (len(out), os.path.basename(video)))
    return out


SHEET = os.path.join(ROOT, 'tools', 'sheet')


def draw_sheet(tiles, path):
    """The tiles of number_icons on one sheet (tools/sheet.swift), to name them by."""
    exe = tool(SHEET)
    spec = '\n'.join('%s\t%d\t%d\t%d\t%d\t%s' % (t['path'], t['x'], t['y'], t['w'], t['h'], t['caption']) for t in tiles)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    r = subprocess.run([exe, path, '6'], input=spec, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError('tools/sheet failed: ' + r.stderr[-500:])
    return path


# ---- the admirals' portraits on the battle screen --------------------------------------------------------------------

SIG = os.path.join(ROOT, 'tools', 'sig')
PORTRAIT_SAME = 13.0            # a portrait this near a known one (mean RGB difference, 12 x 12) is that admiral's


def battle_frames(readings):
    """The files of readings that show the battle screen, in file order: a fight as it starts (its "Skip Battle"
    button) or a replay from the report list ("Enemy" with "1x Speed" or "3x Speed": BudvaD31's attack, Dec 12)."""
    return sorted(f for f, r in readings.items()
                  if 'Skip Battle' in text(r) or ('Enemy' in text(r) and re.search(r'\dx Speed', text(r))))


def _enemy_count(r):
    """The "×5" under "Enemy" on a battle screen: the enemy's fleets still fighting, or None where it isn't read."""
    lab = next((l[4] for l in r.get('lines', []) if l[0] < 80 and l[1] < 600 and re.match(r'^[x×]\s*\d$', l[4])), '')
    return int(lab[-1]) if lab else None


def _portrait_boxes(r, n=5):
    """The enemy's first n admiral portraits on a battle screen, left to right: (x, y, w, h) of each face in the
    image's pixels. The bar sits at the screen's top edge (the Mac's 4:3 window has the iPad's layout scaled to its
    width); the box is a portrait's inside, without its frame and colour bar."""
    w, h = r['w'], r['h']
    sc = min(w / 2360.0, h / 1640.0)
    ex = w - 2360 * sc
    return [(ex / 2 + sc * (658 + 134.1 * k), sc * 42.2, sc * 88, sc * 75) for k in range(min(n, 5))]


class Portraits:
    """data/portraits.json: the admirals' portraits as the battle screen's enemy bar shows them, each {"admiral",
    "sig", "seen"}: "admiral" the name in data/formations.json (null for one not named yet: its "id", P3, is its
    number on the sheet import-fight draws, and the reports hold it as "?P3" until it has a name here); "sig" the face
    at 12 x 12 pixels RGB, hex; "seen" the report it's from. Only the enemy bar's: our own bar's frames are another
    colour, and the same admiral there differs more than two admirals in the same bar."""

    def __init__(self, folder):
        self.path = os.path.join(folder, 'portraits.json')
        try:
            with open(self.path, encoding='utf-8') as fh:
                self.doc = json.load(fh)
        except (OSError, ValueError):
            self.doc = {}
        self.doc = dict({'_note': ' '.join(self.__doc__.split())}, **self.doc)
        self.items = self.doc.setdefault('portraits', [])

    def nearest(self, sig):
        """(admiral or "?P3", distance) of the known portrait nearest sig, or (None, inf)."""
        v = _vec(sig)
        best = (None, float('inf'))
        for p in self.items:
            d = dist(v, _vec(p['sig']))
            if d < best[1]:
                best = (p.get('admiral') or '?' + p['id'], d)
        return best

    def add(self, sig, seen):
        """A portrait not known yet, under the next number: returns "?P<n>"."""
        n = 1 + max([int(p['id'][1:]) for p in self.items if p.get('id')] or [0])
        self.items.append({'id': 'P%d' % n, 'admiral': None, 'sig': sig, 'seen': seen})
        return '?P%d' % n

    def name(self, admiral):
        """A report's "?P3": its name, once data/portraits.json has one for P3; else as it is."""
        if not str(admiral).startswith('?P'):
            return admiral
        return next((p['admiral'] for p in self.items if p.get('id') == admiral[1:] and p.get('admiral')), admiral)

    def save(self):
        with open(self.path, 'w', encoding='utf-8') as fh:
            json.dump(self.doc, fh, ensure_ascii=False, indent=1)
            fh.write('\n')


def opponent_admirals(readings, lib, seen):
    """The opponent's admirals, left to right on the battle screen's enemy bar (not in the order of the report's
    fleets: DKING's Morpheus, third there, led its Fleet 4), from the frame where each portrait is brightest (they fade
    in), among the frames that still show all of the enemy's fleets: ([admiral, ...] or None without a battle screen,
    [(file, problem)], [sheet tiles of the portraits not known]). A portrait not known goes into lib as "?P<n>"."""
    frames = battle_frames(readings)
    if not frames:
        return None, [], []
    counts = {f: _enemy_count(readings[f]) for f in frames}
    top = max([c for c in counts.values() if c] or [5])
    if any(counts.values()):                    # a dead fleet's portrait leaves the bar (the rest move left): only the
        frames = [f for f in frames if counts[f] == top]        # frames with every fleet's (a count not read: any)
    spec, keys = [], []
    for f in frames:
        for k, (x, y, w, h) in enumerate(_portrait_boxes(readings[f], top)):
            spec.append('%s\t%.1f\t%.1f\t%.1f\t%.1f' % (f, x, y, w, h))
            keys.append((f, k, (x, y, w, h)))
    r = subprocess.run([tool(SIG), '12'], input='\n'.join(spec) + '\n', capture_output=True, text=True)
    best = {}
    for (f, k, box), sig in zip(keys, r.stdout.splitlines()):
        if sig:
            b = _vec(sig)
            m = sum(b) / len(b)
            if k not in best or m > best[k][0]:
                best[k] = (m, sig, f, box)
    out, probs, tiles = [], [], []
    for k in sorted(best):
        m, sig, f, (x, y, w, h) = best[k]
        if m < 25:                              # black: the bar not shown yet in any frame
            probs.append((os.path.basename(f), 'the enemy\'s admiral portrait %d is dark in every battle frame' % (k + 1)))
            out.append('?')
            continue
        name, d = lib.nearest(sig)
        if name is None or d > PORTRAIT_SAME:
            name = lib.add(sig, seen)
            probs.append((os.path.basename(f), 'the enemy\'s admiral portrait %d is not known yet (%s)' % (k + 1, name)))
            tiles.append({'path': f, 'x': int(x - 9 * w / 88), 'y': int(y - 5 * h / 75), 'w': int(w * 106 / 88),
                          'h': int(h * 101 / 75), 'caption': name})
        out.append(name)
    return out, probs, tiles
