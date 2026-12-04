"""Changes written into data/items.json and data/ships.json: apply-upgrades (lines of out/upgrades.json), set-level
(one item or hull) and apply-plan (the plan's moves). Each run first writes the current line-up into fight reports
that don't have one yet, so calibration keeps comparing them with what they were fought with; git keeps the earlier
files (nsalib/vcs.py)."""
import os, re
from collections import Counter
from .data import parse_item, item_label, read_json, write_json, SECTIONS


class Edits:
    def __init__(self, data):
        self.data = data
        self.items_path = os.path.join(data.folder, 'items.json')
        self.ships_path = os.path.join(data.folder, 'ships.json')
        self.items_doc = read_json(self.items_path)
        self.ships_doc = read_json(self.ships_path)
        self.inv = {}
        for loc, lst in list(self.items_doc.get('ships', {}).items()) + [('spare', self.items_doc.get('spare', []))]:
            c = Counter()
            for txt in lst:
                n, lv, k = parse_item(txt)
                c[(n, lv)] += k
            self.inv[loc] = c
        self.rows = {r['name']: r for r in self.ships_doc['ships']}
        self.touched_items, self.touched_ships = set(), False

    # ------------------------------------------------------------------ one change
    def item(self, ship, name, frm, to, count=1):
        """Level `count` copies of `name` on `ship` (or 'spare') from `frm` to `to`. Returns (ok, message)."""
        c = self.inv.get(ship)
        if c is None:
            return False, 'no ship %r in items.json' % ship
        t = self.data.catalog.get(name)
        if t is None:
            return False, '%r is not in item_catalog.json' % name
        if not t.growth:
            return False, '%s has no levels' % name
        top = min(self.data.settings['rules']['max_item_level'], t.max_level or 99)
        if to > top:
            return False, '%s goes up to level %d' % (name, top)
        done = 0; notes = []
        for _ in range(count):
            if c[(name, frm)] > 0:
                src = frm
            else:                                   # part of the way already (set-level, or a line done in two goes)
                part = [lv for (n, lv), k in c.items() if n == name and k > 0 and lv is not None and frm < lv < to]
                if part:
                    src = max(part); notes.append('was at %d' % src)
                elif any(k > 0 and n == name and lv is not None and lv >= to for (n, lv), k in c.items()):
                    notes.append('already at %d' % to); continue
                else:
                    have = sorted(lv for (n, lv), k in c.items() if n == name and k > 0)
                    return done > 0, 'no %s %d on %s (%s)' % (name, frm, ship, 'it has ' + ', '.join(map(str, have)) if have else 'none there')
            c[(name, src)] -= 1
            c[(name, to)] += 1
            done += 1
        if done:
            self.touched_items.add(ship)
        msg = '%s %s %d → %d%s' % (ship, name, frm, to, ' ×%d' % done if done > 1 else '')
        return True, msg + (' (%s)' % ', '.join(sorted(set(notes))) if notes else '')

    def convert(self, ship, name, frm, into, to):
        """One `name` at level `frm` on `ship` made into `into` at level `to` (Manufacture, the refund spent on it)."""
        c = self.inv.get(ship)
        if c is None:
            return False, 'no ship %r in items.json' % ship
        if into not in self.data.catalog:
            return False, '%r is not in item_catalog.json' % into
        if c[(name, frm)] <= 0:
            if c[(into, to)] > 0:
                return True, '%s already has %s %d' % (ship, into, to)
            have = sorted(lv for (n, lv), k in c.items() if n == name and k > 0)
            return False, 'no %s %d on %s (%s)' % (name, frm, ship, 'it has ' + ', '.join(map(str, have)) if have else 'none there')
        c[(name, frm)] -= 1
        c[(into, to)] += 1
        self.touched_items.add(ship)
        return True, '%s %s %d → %s %d' % (ship, name, frm, into, to)

    def fit(self, ship, name, frm, to, out, out_level):
        """`name` at level `frm` from spare onto `ship`, levelled to `to`, in place of `out` at `out_level` (to spare). An
        item another ship gave up (an earlier fit line) is in spare by then, so it comes from there too."""
        c, sp = self.inv.get(ship), self.inv['spare']
        if c is None:
            return False, 'no ship %r in items.json' % ship
        if sp[(name, frm)] <= 0:
            if c[(name, to)] > 0 and c[(out, out_level)] <= 0:
                return True, '%s already has %s %d' % (ship, name, to)
            return False, 'no %s %d in spare' % (name, frm)
        if c[(out, out_level)] <= 0:
            return False, 'no %s on %s' % (item_label(out, out_level), ship)
        sp[(name, frm)] -= 1
        c[(out, out_level)] -= 1
        c[(name, to)] += 1
        sp[(out, out_level)] += 1
        self.touched_items |= {ship, 'spare'}
        lv = '%d' % frm if frm == to else '%d → %d' % (frm, to)
        return True, '%s %s %s from spare, %s to spare' % (ship, name, lv, item_label(out, out_level))

    def hull(self, ship, frm, to):
        r = self.rows.get(ship)
        if r is None:
            return False, 'no ship %r in ships.json' % ship
        top = self.data.settings['rules']['max_hull_level']
        if to > top:
            return False, 'hull levels go up to %d' % top
        L = r['level']
        if frm is None:                             # set-level: exactly this level, also to correct a typo downwards
            if L == to:
                return True, '%s already at level %d' % (ship, L)
            r['level'] = to
            self.touched_ships = True
            return True, '%s %d → %d' % (ship, L, to)
        if L >= to:
            return True, '%s already at level %d' % (ship, L)
        if frm is not None and L < frm:
            return False, '%s is at level %d in ships.json, the line starts at %d: check it' % (ship, L, frm)
        r['level'] = to
        self.touched_ships = True
        return True, '%s %d → %d' % (ship, L, to)

    def move(self, name, level, src, dst):
        """One `name` from `src` (a ship, 'spare' or 'make': a blueprint item you make) to `dst`, the copy at `level`
        or, if it was levelled since, the nearest level above it (else below). Returns (ok, message)."""
        if dst not in self.inv:
            if dst not in self.rows:
                return False, 'no ship %r in ships.json' % dst
            self.inv[dst] = Counter()
        if src == 'make':
            self.inv[dst][(name, None)] += 1
            self.touched_items.add(dst)
            return True, '%s made for %s' % (name, dst)
        c = self.inv.get(src)
        have = sorted(lv for (n, lv), k in (c or {}).items() if n == name and k > 0 and lv is not None) if c else []
        if c and c[(name, level)] > 0:
            lv = level
        elif have:
            up = [x for x in have if level is not None and x > level]
            lv = up[0] if up else have[-1]
        else:
            return False, 'no %s on %s' % (item_label(name, level), 'the spares' if src == 'spare' else src)
        c[(name, lv)] -= 1
        self.inv[dst][(name, lv)] += 1
        self.touched_items |= {src, dst}
        return True, '%s: %s → %s%s' % (item_label(name, lv), src, dst, ' (now level %d)' % lv if lv != level else '')

    def place(self, ship, to):
        """Put `ship` at `to` ((fleet, position)) or on the bench (None)."""
        r = self.rows.get(ship)
        if r is None:
            return False, 'no ship %r in ships.json' % ship
        r['fleet'], r['position'] = (int(to[0]), to[1]) if to else (None, None)
        self.touched_ships = True
        return True, '%s → %s' % (ship, 'Fleet %d %s' % tuple(to) if to else 'the bench')

    def strip(self, ship):
        """All of `ship`'s items to the spares (dismantled, as the game does with a hull leaving its fleet)."""
        c = self.inv.get(ship)
        moved = [item_label(n, lv, k) for (n, lv), k in sorted(c.items(), key=lambda x: (x[0][0], x[0][1] or 0)) if k > 0] if c else []
        for key, k in list((c or {}).items()):
            if k > 0:
                self.inv['spare'][key] += k
                c[key] = 0
        if moved:
            self.touched_items |= {ship, 'spare'}
        return moved

    def strip_bench(self):
        """strip() for every hull outside the fleets that still holds items: in the game a benched ship holds none (you
        take everything off a ship you bench), so what the data has on one is in the spares. Returns {hull: [labels]}."""
        out = {}
        for n, r in self.rows.items():
            if not r.get('fleet') and any(k > 0 for k in self.inv.get(n, {}).values()):
                out[n] = self.strip(n)
        return out

    def docs(self):
        """(items.json, ships.json) documents with the changes so far."""
        sec = {s: i for i, s in enumerate(SECTIONS)}
        def order(key):
            n, lv = key
            t = self.data.catalog.get(n)
            return (sec.get(t.section, 9) if t else 9, n, -(lv or 0))
        for loc in self.touched_items:
            lst = [item_label(n, lv, k) for (n, lv), k in sorted(self.inv[loc].items(), key=lambda x: order(x[0])) if k > 0]
            if loc == 'spare':
                self.items_doc['spare'] = lst
            elif lst:
                self.items_doc.setdefault('ships', {})[loc] = lst
            else:
                self.items_doc.get('ships', {}).pop(loc, None)
        return self.items_doc, self.ships_doc

    # ------------------------------------------------------------------ save
    def changed_files(self):
        return ' and '.join(x for x, t in (('data/items.json', self.touched_items), ('data/ships.json', self.touched_ships)) if t)

    def save(self):
        from .state import State
        from .calibrate import stamp_setups
        if not (self.touched_items or self.touched_ships):
            return False
        self.strip_bench()
        stamp_setups(self.data, State(self.data))
        self.docs()
        if self.touched_items:
            write_json(self.items_path, self.items_doc)
        if self.touched_ships:
            write_json(self.ships_path, self.ships_doc)
        return True


def parse_lines(spec, n):
    """'1-5,8' -> [1, 2, 3, 4, 5, 8]; 'all' -> 1..n."""
    if spec.strip().lower() == 'all':
        return list(range(1, n + 1))
    out = []
    for part in spec.replace(' ', '').split(','):
        if not part:
            continue
        m = re.match(r'^(\d+)(?:-(\d+))?$', part)
        if not m:
            raise ValueError('bad line list %r: use numbers like 1-5,8 or all' % spec)
        a = int(m.group(1)); b = int(m.group(2) or a)
        out += list(range(min(a, b), max(a, b) + 1))
    bad = [x for x in out if x < 1 or x > n]
    if bad:
        raise ValueError('the list has lines 1 to %d, not %s' % (n, ', '.join(map(str, bad))))
    return sorted(set(out))
