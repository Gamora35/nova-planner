"""Ship-screen readouts (data/readouts.json): what the game showed for a ship with given items, in a fleet position or
out of a fleet. 'check' compares them with the model; 'fit-readouts' sets the values the rules can't give (base evasion
and accuracy, and the hull's resistance where the Hulls tab doesn't show it) so the model matches them.

A readout keeps what its ship screen was made of besides its items, level and position, so research, enhancements or
admiral rows that change later don't make it look wrong: its "date", and once stamped (stamp(): the first check after
you add it, and the commands that change those, before they do) the enhancements switched on that day, its hull's
research.json bonuses ("research") and its fleet and row bonus ("screen_bonus"). A readout without a date (all of them
before Nov 29) could only be compared with today's data, which it no longer shows: check leaves it out (--undated
compares it anyway) and fit-readouts skips it; retake it."""
import os
from .data import parse_item, normalize_pos, DataError, with_enhancements, read_json, write_json
from .model import assembly, screen, screen_bonus, screen_text, parse_shown, same_shown

STATS = ('DPS', 'ACU', 'HP', 'SHD', 'Armor', 'EVD', 'WR')


class AsRead:
    """The data with a readout's stamped research in place of research.json's: the ship screen as it was read."""
    def __init__(self, data, research):
        self._data, self._research = data, research

    def hull_research(self, ship):
        return self._research

    def __getattr__(self, k):
        return getattr(self._data, k)


def items_of(data, r):
    out = []
    for txt in r.get('items', []):
        n, lv, cnt = parse_item(txt)
        if n not in data.catalog:
            raise DataError('readouts.json (%s): %r is not in item_catalog.json' % (r['ship'], txt))
        t = data.catalog[n]
        out += [(t, lv if t.growth else None)] * cnt
    return out


def where(r):
    f = r.get('fleet')
    return (int(f), normalize_pos(r.get('position'))) if f else (None, None)


def ship_of(data, r):
    """The ship as the readout was taken: with the enhancements its "enhancements" list names, else those switched on
    on its "date" (by their "since"), else as ships.json has it now."""
    s = data.ships[r['ship']]
    on = r.get('enhancements')
    if on is None and r.get('date'):
        from .calibrate import enhancements_at
        on = enhancements_at(data, [s.name], r['date'])[s.name]
    if on is None:
        return s
    bad = [k for k in on if k not in (s.raw.get('enhancements') or {})]
    if bad:
        raise DataError('readouts.json (%s): enhancements %s are not in ships.json' % (r['ship'], ', '.join(bad)))
    return with_enhancements(s, on, data.stats)


def bonus_of(data, r):
    """The fleet and row bonus the readout's screen included: as stamped, else as admirals.json has it now."""
    return r['screen_bonus'] if 'screen_bonus' in r else screen_bonus(data, *where(r))


def compare(data, r):
    """(model values, model as shown, [(stat, model text, shown text)] that differ)."""
    s = ship_of(data, r)
    view = AsRead(data, r['research']) if 'research' in r else data
    a = assembly(view, s, int(r.get('level') or s.level), items_of(data, r))
    v = screen(view, a, *where(r), bonus=bonus_of(data, r))
    t = screen_text(v)
    diff = []
    for k in STATS:
        want = (r.get('shown') or {}).get(k)
        if not want:
            continue
        ok = t[k] == want.replace(' ', '') if k == 'WR' else same_shown(t[k], want)
        if not ok:
            diff.append((k, t[k], want, gap(k, v[k], want)))
    return v, t, diff, a


def gap(k, x, want):
    """How far the model is outside what the shown value allows, as a share of the model (0.001 = 0.1%)."""
    if k == 'WR':
        g = 0.0
        for xi, w in zip(x, [float(y) for y in want.split('/')]):
            lo, hi = w, w + 1
            g = max(g, abs((xi - hi) / xi) if xi >= hi else abs((xi - lo) / max(xi, 1)) if xi < lo else 0.0)
        return g
    v, u = parse_shown(want)
    half = 5000 if v >= 1000000 else 500             # rounded to 0.01M or to whole k
    lo, hi = (v - half, v + half) if u == 0 else (v, v + u)
    return (x - hi) / x if x >= hi else (lo - x) / x if x < lo else 0.0


def fit(data, r):
    """New base evd/acu and hull resistance at level 1 for one readout; only what the readout shows.
    wr_ok is False when no single hull value gives all three shown resistances (the closest one is returned)."""
    s = ship_of(data, r)
    L = int(r.get('level') or s.level)
    v, t, diff, a = compare(data, r)
    sh = r.get('shown') or {}
    out = {}
    for k, key in (('EVD', 'evd'), ('ACU', 'acu')):
        p = parse_shown(sh.get(k))
        if p:
            out[key] = round((s.base or {}).get(key, 0.0) + p[0] + p[1] / 2 - v[k], 1)
    wr = sh.get('WR')
    if wr:
        R = [float(x) for x in wr.split('/')]
        mv = a.m['res'] + bonus_of(data, r).get('res_pct', 0.0)
        gl = 1 + s.growth * (L - 1)
        hw = s.hull_stats(L)[3]
        items = [x - hw for x in a.RESb]
        lo, hi = 0.0, 1e18
        for i in range(3):                          # shown = floor(flat + (hull + items) x multiplier)
            lo = max(lo, ((R[i] - a.flat) / (mv + a.m['res_t'][i]) - items[i]) / gl)
            hi = min(hi, ((R[i] + 1 - a.flat) / (mv + a.m['res_t'][i]) - items[i]) / gl)
        g = s.raw.get('hull_wr_shown')
        if g:                                       # the Hulls tab shows the hull value cut to a whole number
            g0 = 1 + s.growth * (int(g['level']) - 1)
            lo2, hi2 = g['wr'] / g0, (g['wr'] + 1) / g0
            if max(lo, lo2) < min(hi, hi2):
                lo, hi = max(lo, lo2), min(hi, hi2)
            else:
                out['wr'] = lo2 if hi <= lo2 else hi2 - 1e-6; out['wr_ok'] = False
                return out
        if lo < hi:
            out['wr'] = (lo + hi) / 2; out['wr_ok'] = True
        else:
            i = min(range(3), key=lambda j: items[j])     # the type with the fewest item points: least item error
            out['wr'] = max(0.0, ((R[i] + 0.5 - a.flat) / (mv + a.m['res_t'][i]) - items[i]) / gl); out['wr_ok'] = False
    return out


def to_stamp(data):
    """The readouts that have a date and no stamps yet."""
    return [r for r in data.readouts if r.get('date') and 'research' not in r and r.get('ship') in data.ships]


def stamp(data, log=print):
    """Write into readouts.json what each new readout (a "date", no stamps yet) was read with, as data/ has it now:
    the enhancements switched on that day (by their "since") unless it lists them, its hull's research.json bonuses and
    its fleet and row bonus. Returns the ships stamped."""
    from .calibrate import enhancements_at
    path = os.path.join(data.folder, 'readouts.json')
    if not to_stamp(data) or not os.path.exists(path):
        return []
    doc = read_json(path)
    done = []
    for r in doc.get('readouts', []):
        n = r.get('ship')
        if not r.get('date') or 'research' in r or n not in data.ships:
            continue
        if 'enhancements' not in r:
            r['enhancements'] = enhancements_at(data, [n], r['date'])[n]
        r['research'] = {k: round(v, 6) for k, v in sorted(data.hull_research(data.ships[n]).items())}
        r['screen_bonus'] = {k: round(v, 6) for k, v in sorted(screen_bonus(data, *where(r)).items())}
        done.append(n)
    write_json(path, doc)
    data.readouts = doc['readouts']
    log('Readouts now holding what they were read with (enhancements, research, fleet and row bonus): ' + ', '.join(done))
    return done
