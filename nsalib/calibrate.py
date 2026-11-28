"""Fit the opponent model to your fight reports (data/fights/*.json with use_for_calibration: true).

Each report is fought again as one battle of all five fleets against a shared opponent of the report's strength
(model.Battle): its fire spreads over our living fleets, a fleet that falls passes its share on, and it wears down
with the damage it takes. Fitted together over all reports, on each fleet's survival time and share of the damage,
each ship's share of its fleet's damage, when each ship died and how much of the opponent was destroyed: its fire and
the damage it takes per million strength, how its fire spreads over the fleets (pressure, Fleet 1 = 1), how often our
shots meet an unshielded target and how its fire splits over the rows (front, main, rear, flagship: what the ships'
death times say, not the formation's stated split; one split for Fleet 1, which counts most and meets the enemy's Fleet
1 at the end, one for Fleets 2-5). The opponent's evasion, armor and resistance stay as set in settings.json. Then each ship gets two correction factors from what the reports show and the model doesn't: damage (Troy,
for example, does far more than its stats suggest) and focus (how much more fire it draws, from when it died relative to its
fleet; Kthaw'keth died first). Both are shrunk towards 1 and capped at 4x (focus at 2.5x), so one odd fight can't swing them far,
and each fleet's damage factors have a geometric mean of 1 (shares only say how the fleet's ships compare; the fleet's own
level comes from the opponent fit). Opponent and factors are fitted in turns, seven rounds.

Each report is simulated with the line-up it was fought with: its "setup" (fleets, positions, levels, items, the
enhancements switched on and the admirals' row and skill levels). A report without one gets the current line-up written into it the first time it is used (and
apply-plan, apply-upgrades and set-level write it before they change anything), so moving ships, levelling or switching
on an enhancement later doesn't change what the report is compared with. An enhancement with "since": "YYYY-MM-DD" in
ships.json counts as off for reports fought before that day when their setup is written.

Older reports count less: each report's part of the fit (and of the ship factors) is weighted by half per
settings.json enemy.report_half_life_days before the newest report, since the research of its day and the opponents
of that time aren't kept with it.
"""
import datetime, math, os, time
from collections import Counter
from .data import (pos_row, write_json, parse_item, item_label, DataError, SECTIONS, parse_effects, with_enhancements,
                   all_effect_rows, admirals_at, admiral_levels)
from .state import State
from .model import FleetSim, Battle, enemy_params, assembly

FLOOR = 0.005      # damage shares below 0.5% count as 0.5%: a ship that dealt nothing shouldn't dominate the fit


class Layout:
    """A line-up to simulate a report with: from the report's setup, or the current state."""
    def __init__(self, data, setup=None, state=None):
        self.place, self.level, self.items = {}, {}, {}
        if setup is None:
            for n, pl in state.place.items():
                self.place[n] = pl
                self.level[n] = state.level[n]
                self.items[n] = [(state.item(u).type, state.ilvl[u]) for u in state.on[n]]
            return
        for n, r in setup.get('ships', {}).items():
            if n not in data.ships:
                raise DataError('fight report setup: unknown ship %r' % n)
            self.place[n] = (int(r['fleet']), r['position'])
            self.level[n] = int(r.get('level', data.ships[n].level))
        for n, lst in setup.get('items', {}).items():
            out = []
            for txt in lst:
                nm, lv, cnt = parse_item(txt)
                t = data.catalog.get(nm)
                if t is None:
                    raise DataError('fight report setup (%s): %r is not in item_catalog.json' % (n, txt))
                out += [(t, lv if t.growth else None)] * cnt
            self.items[n] = out

    def fleet(self, f):
        return [(n, p[1]) for n, p in self.place.items() if p[0] == f]


def setup_of(state):
    """The current line-up as a fight report's setup: fleet, position and level of each ship in a fleet, and its items."""
    data = state.data
    sec = {s: i for i, s in enumerate(SECTIONS)}
    ships, items = {}, {}
    for n, (f, p) in sorted(state.place.items(), key=lambda x: (x[1][0], ['Front', 'Main', 'Rear', 'Flagship'].index(pos_row(x[1][1])), x[1][1])):
        ships[n] = {'fleet': f, 'position': p, 'level': state.level[n]}
        cnt = Counter((state.item(u).type.section, state.item(u).type.name, state.ilvl[u]) for u in state.on[n])
        items[n] = [item_label(nm, lv, c) for (_, nm, lv), c in sorted(cnt.items(), key=lambda x: (sec[x[0][0]], x[0][1], -(x[0][2] or 0)))]
    return {'_note': 'The line-up this fight was fought with (enhancements: the ones switched on; admirals: the row and '
                     'skill levels); calibrate simulates the report with it.', 'ships': ships, 'items': items}


def enhancements_at(data, names, date=None):
    """{ship: [enhancements switched on]} for the ships `names` on `date` ('YYYY-MM-DD...'): those enabled in ships.json,
    without the ones whose "since" is later than that day. date None: as they are now."""
    day = str(date or '')[:10]
    out = {}
    for n in names:
        s = data.ships.get(n)
        if s is None:
            continue
        on = []
        for k, v in (s.raw.get('enhancements') or {}).items():
            if k.startswith('_') or not isinstance(v, dict) or not v.get('enabled', True):
                continue
            since = str(v.get('since') or '')[:10]
            if since and day and since > day:
                continue
            on.append(k)
        out[n] = on
    return out


class AsFought:
    """The data with the ships' enhancements and the admirals' row and skill levels as a fight report's setup lists
    them, and the skills' effects with them; everything else as it is now."""
    def __init__(self, data, enh, adm=None):
        self._data = data
        self.ships = dict(data.ships)
        self.changed = []
        for n, on in sorted((enh or {}).items()):
            s = data.ships.get(n)
            if s is None:
                continue
            v = with_enhancements(s, on, data.stats)
            if v is not s:
                self.ships[n] = v
                self.changed.append(n)
        self.admirals = admirals_at(data.admirals, adm or {})
        if self.admirals is not data.admirals:
            self.changed.append('admiral levels')
        if self.changed:
            self.effects = parse_effects(all_effect_rows(data.effect_rows, self.admirals, self.ships.values()), set(self.ships))
        else:
            self.effects = data.effects

    def __getattr__(self, k):
        return getattr(self._data, k)


def _match(layout, fleet, rname, ships):
    base, _, q = rname.partition(' (')
    q = q.rstrip(')')
    cands = [n for n, p in layout.fleet(fleet) if ships[n].hull == base or n == rname]
    if len(cands) > 1 and q:
        c2 = [n for n in cands if pos_row(layout.place[n][1]) == q]
        if c2:
            cands = c2
    return cands[0] if len(cands) == 1 else None


def observation(data, layout, rep):
    o = {'name': rep['name'], 'fleets': {}, 'ships': {}, 'unmatched': []}
    if not rep.get('opponent_strength'):
        raise DataError('fight report %s: give "opponent_strength" (and "opponent_lost" for a fight you lost)' % rep['name'])
    o['strength'] = float(rep['opponent_strength']) / 1e6
    lost = rep.get('opponent_lost', rep['opponent_strength'] if rep.get('result') == 'victory' else None)
    if lost is None:
        raise DataError('fight report %s: give "opponent_lost", the strength the opponent lost' % rep['name'])
    o['destroyed'] = min(1.0, float(lost) / float(rep['opponent_strength']))
    tot = sum(v['damage'] for v in rep['fleets'].values())
    for fk, v in rep['fleets'].items():
        o['fleets'][int(fk)] = {'life': v['life'], 'dshare': v['damage'] / tot, 'damage': v['damage'], 'alive': bool(v.get('alive'))}
    for fk, ships in rep.get('ships', {}).items():
        f = int(fk)
        for rn, v in ships.items():
            n = _match(layout, f, rn, data.ships)
            if n is None:
                o['unmatched'].append('Fleet %d %s' % (f, rn)); continue
            d = {}
            if v.get('life'):
                d['life'] = v['life']
                if v.get('alive'):
                    d['alive'] = True
            if v.get('damage') is not None and f in o['fleets']:
                d['share'] = max(v['damage'], 1.0) / o['fleets'][f]['damage']
            o['ships'][n] = (f, d)
    return o


def used_reports(data):
    return [(path, rep) for path, rep in zip(data.fight_files, data.fights) if rep.get('use_for_calibration')]


def stamp_setups(data, state, log=print):
    """Write the current line-up into every report used for calibration that has no setup yet, and the enhancements
    switched on into every setup that doesn't list them (without those whose "since" is later than the report).
    Returns the names of the reports that got a line-up."""
    done, enh_done, adm_done, off = [], [], [], set()
    for path, rep in used_reports(data):
        st = rep.get('setup')
        if st and 'enhancements' in st and 'admirals' in st:
            continue
        if not st:
            rep['setup'] = st = setup_of(state)
            done.append(rep['name'])
        if 'enhancements' not in st:
            st['enhancements'] = enhancements_at(data, st.get('ships', {}), rep.get('date'))
            now = enhancements_at(data, st.get('ships', {}))
            off |= {'%s without %s' % (n, k) for n in now for k in now[n] if k not in st['enhancements'].get(n, [])}
            enh_done.append(rep['name'])
        if 'admirals' not in st:
            st['admirals'] = admiral_levels(data.admirals)
            adm_done.append(rep['name'])
        write_json(path, rep)
    if done:
        log('Fight reports now holding the line-up they were fought with (the current one): ' + ', '.join(done))
    if enh_done:
        log('Fight reports now listing the enhancements switched on when they were fought: %s%s' % (
            ', '.join(enh_done), ' (%s)' % ', '.join(sorted(off)) if off else ''))
    if adm_done:
        log('Fight reports now listing the admirals\' row and skill levels (the current ones): ' + ', '.join(adm_done))
    return done


class Fitter:
    def __init__(self, data):
        self.data = data
        self.obs, self.lineups, self.views, self.weights = [], [], [], []
        reps = used_reports(data)
        # older reports count less (settings.json enemy.report_half_life_days): what a report can't keep of its day, as the
        # research then and the opponents of that time, drifts away; half the weight per half-life before the newest report
        hl = data.settings['enemy'].get('report_half_life_days')
        day = lambda r: datetime.date.fromisoformat(str(r.get('date', ''))[:10]) if r.get('date') else None
        newest = max((day(r) for _, r in reps if day(r)), default=None)
        for path, rep in reps:
            age = (newest - day(rep)).days if newest and day(rep) else 0
            self.weights.append(0.5 ** (age / float(hl)) if hl else 1.0)
            lay = Layout(data, setup=rep['setup']) if rep.get('setup') else Layout(data, state=State(data))
            enh = (rep.get('setup') or {}).get('enhancements')
            view = AsFought(data, enh if enh is not None else enhancements_at(data, lay.place, rep.get('date')),
                            (rep.get('setup') or {}).get('admirals'))
            self.views.append(view)
            self.obs.append(observation(data, lay, rep))
            self.lineups.append({f: [(n, p, assembly(view, view.ships[n], lay.level[n], lay.items.get(n, [])))
                                     for n, p in sorted(lay.fleet(f), key=lambda x: x[1]) if data.ships[n].usable]
                                 for f in data.admirals})
        self.base = enemy_params(data, None)
        self.fixed_pressure = not data.settings['enemy'].get('fit_fleet_pressure', True)   # keep settings' spread
        self.fit_shape = bool(data.settings['enemy'].get('fit_fire_shape', False))
        self.factors = {}

    # parameter vector <-> opponent; every opponent parameter is kept inside a plausible range
    BOUNDS = [('press2', 0.05, 3.0), ('press3', 0.05, 3.0), ('press4', 0.05, 3.0), ('press5', 0.05, 3.0), ('unshielded', 0.05, 0.6),
              ('main', 0.05, 0.45), ('rear', 0.02, 0.30), ('flagship', 0.01, 0.15),       # Fleets 2-5; the front row the rest
              ('main1', 0.05, 0.45), ('rear1', 0.02, 0.30), ('flagship1', 0.01, 0.15),    # Fleet 1's own
              ('fire_per_m', 5e3, 5e5), ('hp_per_m', 2e5, 2e7), ('fire_shape', 0.1, 2.0)]
    NP = len(BOUNDS)

    @staticmethod
    def _to(v, lo, hi):
        t = min(max((v - lo) / (hi - lo), 1e-4), 1 - 1e-4)
        return math.log(t / (1 - t))

    @staticmethod
    def _from(x, lo, hi):
        return lo + (hi - lo) / (1 + math.exp(-x))

    def x0(self):
        e = self.base; rs = e['row_share']; fp = e['fleet_pressure']
        r1 = (e.get('row_share_by_fleet') or {}).get('1') or rs
        vals = [fp.get('2', 1.0), fp.get('3', 1.0), fp.get('4', 1.0), fp.get('5', 1.0), e['unshielded_share'],
                rs['Main'], rs['Rear'], rs['Flagship'], r1['Main'], r1['Rear'], r1['Flagship'], e['fire_per_m'], e['hp_per_m'],
                e.get('fire_shape', 1.0)]
        return [self._to(v, lo, hi) for v, (_, lo, hi) in zip(vals, self.BOUNDS)] + [0.0] * len(self.obs)

    def enemy_of(self, x):
        e = dict(self.base)
        v = [self._from(xi, lo, hi) for xi, (_, lo, hi) in zip(x, self.BOUNDS)]
        e['fleet_pressure'] = dict(self.base['fleet_pressure']) if self.fixed_pressure else \
            {'1': 1.0, '2': v[0], '3': v[1], '4': v[2], '5': v[3]}
        e['unshielded_share'] = v[4]
        e['row_share'] = {'Front': 1.0 - v[5] - v[6] - v[7], 'Main': v[5], 'Rear': v[6], 'Flagship': v[7]}
        e['row_share_by_fleet'] = {'1': {'Front': 1.0 - v[8] - v[9] - v[10], 'Main': v[8], 'Rear': v[9], 'Flagship': v[10]}}
        e['fire_per_m'], e['hp_per_m'] = v[11], v[12]
        e['fire_shape'] = v[13] if self.fit_shape else self.base.get('fire_shape', 1.0)
        return e

    def battle(self, k, e, m):
        """Report k's battle with opponent e, its fire times exp(m) (this opponent's make-up against the average)."""
        o = self.obs[k]
        sims = {}
        for f in self.data.admirals:
            ef = dict(e, row_share=e['row_share_by_fleet'].get(str(f), e['row_share']))
            sims[f] = FleetSim(self.views[k], f, self.lineups[k][f], ef, self.factors)
        res, info = Battle(sims, e['fire_per_m'] * o['strength'] * math.exp(m), e['hp_per_m'] * o['strength'],
                           e['fleet_pressure'], e.get('fire_shape', 1.0)).run(float(self.data.settings.get('time_cap_s', 600)))
        return {f: (sims[f], res[f]) for f in sims}, info

    def simulate(self, x):
        """Each report's battle: [{fleet: (FleetSim, result)}]; self.info holds each battle's end, win and what is left of
        the opponent."""
        e = self.enemy_of(x)
        out, self.info = [], []
        for k in range(len(self.obs)):
            res, info = self.battle(k, e, x[self.NP + k])
            out.append(res); self.info.append(info)
        return out

    def report_loss(self, o, res, info):
        L = 10.0 * (1.0 - info['enemy_left'] - o['destroyed']) ** 2           # how much of the opponent went down
        tot = sum(r['damage'] for _, r in res.values()) or 1.0
        for f, fo in o['fleets'].items():
            sim, r = res[f]
            life = max(r['life']) if r['life'] else 1.0
            L += 2.0 * (math.log(life) - math.log(fo['life'])) ** 2
            L += 2.0 * (math.log(max(r['damage'], 1.0) / tot) - math.log(fo['dshare'])) ** 2
        for n, (f, d) in o['ships'].items():
            sim, r = res[f]
            if n not in sim.names:
                continue
            i = sim.names.index(n)
            if 'share' in d and r['damage'] > 0:
                L += 0.5 * (math.log(max(r['ship_damage'][i] / r['damage'], FLOOR)) - math.log(max(d['share'], FLOOR))) ** 2
            if 'life' in d:                           # when it died (or when the fight ended, if it was still there)
                L += 0.5 * (math.log(max(r['life'][i], 0.5)) - math.log(d['life'])) ** 2
        return L

    def loss(self, x):
        L = sum(w * self.report_loss(o, res, info) for w, o, res, info in zip(self.weights, self.obs, self.simulate(x), self.info))
        m = x[self.NP:]                               # each opponent's fire level: near the common one, averaging it
        return L + 0.5 * sum(v * v for v in m) + 4.0 * (sum(m) / len(m)) ** 2

    def fit_levels(self, x):
        """Each report's own fire level by a scan with the rest fixed: the battles are close, so a small change in fire
        flips a fight from won to lost, which the joint fit can't find its way across."""
        e = self.enemy_of(x); x = list(x)
        for k, o in enumerate(self.obs):
            best = None
            for j in range(-12, 13):
                m = j * 0.08
                res, info = self.battle(k, e, m)
                L = self.report_loss(o, res, info) + 0.5 * m * m
                if best is None or L < best[0]:
                    best = (L, m)
            x[self.NP + k] = best[1]
        return x

    def ship_factors(self, x, shrink=1.0, cap=4.0, cap_focus=2.5):
        """Per ship: observed / simulated damage share and simulated / observed life, as geometric means, shrunk."""
        acc = {}
        for w, o, res in zip(self.weights, self.obs, self.simulate(x)):
            for n, (f, d) in o['ships'].items():
                sim, r = res[f]
                if n not in sim.names:
                    continue
                i = sim.names.index(n)
                a = acc.setdefault(n, {'dmg': [], 'foc': []})
                if 'share' in d and r['damage'] > 0 and r['ship_damage'][i] > 0 and d['share'] > FLOOR:
                    a['dmg'].append((math.log(d['share'] / (r['ship_damage'][i] / r['damage'])), w))
                fl = o['fleets'][f]['life']
                if 'life' in d and d['life'] < fl - 1:     # died before its fleet: when, relative to the fleet's end
                    rel_sim = max(r['life'][i], 0.5) / max(max(r['life']), 1.0)
                    a['foc'].append((math.log(rel_sim / (d['life'] / fl)), w))
        out = {}
        for n, a in acc.items():
            fx = dict(self.factors.get(n, {'damage': 1.0, 'focus': 1.0}))
            for k, key in (('dmg', 'damage'), ('foc', 'focus')):
                v = a[k]
                if v:
                    n_w = sum(wi for _, wi in v)                  # weighted mean, shrunk by the reports' total weight
                    m = sum(vi * wi for vi, wi in v) / n_w * n_w / (n_w + shrink)
                    c = cap if key == 'damage' else cap_focus
                    fx[key] = min(c, max(1 / c, fx.get(key, 1.0) * math.exp(m)))
            fx['reports'] = max(len(a['dmg']), len(a['foc']))
            out[n] = fx
        # damage shares only fix the factors of one fleet relative to each other: anchor each fleet's geometric mean at 1,
        # so a single ship the model gets wrong carries its own correction (the fleet's level is the opponent fit's)
        if True:
            fleet_of = {}
            for o in self.obs:
                for n, (f, d) in o['ships'].items():
                    if 'share' in d:
                        fleet_of[n] = f
            for f in set(fleet_of.values()):
                ns = [n for n, g in fleet_of.items() if g == f and n in out]
                if len(ns) < 3:
                    continue
                m = math.exp(sum(math.log(out[n]['damage']) for n in ns) / len(ns))
                for n in ns:
                    out[n]['damage'] = min(4.0, max(0.25, out[n]['damage'] / m))
        return out


def nelder_mead(f, x0, step=0.3, iters=1500, tol=1e-6, log=None):
    n = len(x0)
    pts = [list(x0)] + [[x0[j] + (step if j == i else 0.0) for j in range(n)] for i in range(n)]
    vals = [f(p) for p in pts]
    for it in range(iters):
        order = sorted(range(n + 1), key=lambda i: vals[i])
        pts = [pts[i] for i in order]; vals = [vals[i] for i in order]
        if log and it % 100 == 0:
            log('  step %4d  loss %.4f' % (it, vals[0]))
        if abs(vals[-1] - vals[0]) < tol * (1 + abs(vals[0])):
            break
        c = [sum(p[j] for p in pts[:-1]) / n for j in range(n)]
        xr = [c[j] + (c[j] - pts[-1][j]) for j in range(n)]; fr = f(xr)
        if fr < vals[0]:
            xe = [c[j] + 2 * (c[j] - pts[-1][j]) for j in range(n)]; fe = f(xe)
            pts[-1], vals[-1] = (xe, fe) if fe < fr else (xr, fr)
        elif fr < vals[-2]:
            pts[-1], vals[-1] = xr, fr
        else:
            xc = [c[j] + 0.5 * (pts[-1][j] - c[j]) for j in range(n)]; fc = f(xc)
            if fc < vals[-1]:
                pts[-1], vals[-1] = xc, fc
            else:
                for i in range(1, n + 1):
                    pts[i] = [pts[0][j] + 0.5 * (pts[i][j] - pts[0][j]) for j in range(n)]
                    vals[i] = f(pts[i])
    i = min(range(n + 1), key=lambda i: vals[i])
    return pts[i], vals[i]


def run(data, out_dir, log=print):
    t0 = time.time()
    data.calibration = None                      # fit from the settings' opponent, not from an earlier fit
    stamp_setups(data, State(data), log)
    F = Fitter(data)
    if not F.obs:
        log('No fight report has use_for_calibration: true.'); return None
    for o in F.obs:
        if o['unmatched']:
            log('%s: no ship found for %s' % (o['name'], ', '.join(o['unmatched'])))
    x = F.fit_levels(F.x0())
    log('Fitting the opponent to %d reports (one battle each, about 20 minutes)...' % len(F.obs))
    factors = data.settings.get('use_ship_factors', True)
    NR = 7 if factors else 2                     # the opponent, then the ship factors, in turns; without factors a restart
    for rnd in range(NR):
        x, L = nelder_mead(F.loss, x, step=0.4 if rnd == 0 else 0.15, iters=1200 if rnd == 0 else 600, log=log)
        x = F.fit_levels(x); L = F.loss(x)
        log('round %d: loss %.3f (%.0f s)' % (rnd + 1, L, time.time() - t0))
        if factors and rnd < NR - 1:
            F.factors = F.ship_factors(x)
    e = F.enemy_of(x)
    from .model import our_strength
    ratio = float(data.settings['enemy'].get('strength_ratio', 1.1))
    e['dps'] = e['fire_per_m'] * ratio * our_strength(data) / 1e6      # the planning opponent's fire (rank_ships)
    res_all = F.simulate(x)
    cal = {'_note': 'Written by "python nsa.py calibrate"; delete this file to use settings.json alone.',
           'fitted': time.strftime('%Y-%m-%d %H:%M'), 'loss': round(L, 4),
           'enemy': {k: e[k] for k in ('fire_per_m', 'hp_per_m', 'dps', 'row_share', 'row_share_by_fleet', 'fleet_pressure', 'evasion',
                                       'armor', 'resistance', 'unshielded_share', 'fire_shape')},
           'reports': {o['name']: {'won': info['won'], 'end_s': round(info['end']), 'destroyed': round(1 - info['enemy_left'], 3)}
                       for o, info in zip(F.obs, F.info)},
           'ship_factors': {n: {'damage': round(v.get('damage', 1.0), 3), 'focus': round(v.get('focus', 1.0), 3)} for n, v in sorted(F.factors.items())}}
    write_json(os.path.join(data.folder, 'calibration.json'), cal)
    # comparison table
    lines = ['# Calibration', '', 'Fitted %s from %s. Loss %.3f.' % (cal['fitted'], ', '.join(o['name'] for o in F.obs), L), '',
             '## Opponent', '',
             '- Fire by row on Fleet 1: ' + ', '.join('%s %.0f%%' % (r, v * 100) for r, v in e['row_share_by_fleet']['1'].items()),
             '- Fire by row on Fleets 2-5: ' + ', '.join('%s %.0f%%' % (r, v * 100) for r, v in e['row_share'].items()),
             '- How its fire spreads over your living fleets (Fleet 1 = 1): ' + ', '.join('Fleet %s %.2f' % (k, v) for k, v in e['fleet_pressure'].items()),
             '- Per million of its strength: fire %.0f/s at full strength; %.2fM of our damage to destroy it' % (e['fire_per_m'], e['hp_per_m'] / 1e6),
             '- Its fire as it wears down: full fire x (what is left)^%.2f (at half its strength, %.0f%% of its fire)' % (
                 e['fire_shape'], 100 * 0.5 ** e['fire_shape']),
             '- Evasion %.0f, armor %.0f, resistance %.0f; %.0f%% of our hits land on targets without shields' % (
                 e['evasion'], e['armor'], e['resistance'], e['unshielded_share'] * 100), '',
             '| Report | Weight | Opponent | Its fire vs the average | Result: report | model | Opponent destroyed: report | model | Fight: model |',
             '| --- | --- | --- | --- | --- | --- | --- | --- | --- |']
    for k, (o, info) in enumerate(zip(F.obs, F.info)):
        lines.append('| %s | %.2f | %.2fM | %+.0f%% | %s | %s | %.0f%% | %.0f%% | %.0f s |' % (
            o['name'], F.weights[k], o['strength'], (math.exp(x[F.NP + k]) - 1) * 100, 'won' if o['destroyed'] >= 0.999 else 'lost',
            'won' if info['won'] else 'lost', o['destroyed'] * 100, (1 - info['enemy_left']) * 100, info['end']))
    lines.append('')
    for o, res, info in zip(F.obs, res_all, F.info):
        tot = sum(r['damage'] for _, r in res.values()) or 1
        lines += ['## %s' % o['name'], '', '| Fleet | Life: report | model | Damage share: report | model |', '| --- | --- | --- | --- | --- |']
        for f, fo in sorted(o['fleets'].items()):
            sim, r = res[f]
            lines.append('| %d | %.0f s%s | %.0f s%s | %.1f%% | %.1f%% |' % (
                f, fo['life'], ' (alive)' if fo['alive'] else '', max(r['life']) if r['life'] else 0,
                ' (alive)' if any(sim.alive) else '', fo['dshare'] * 100, r['damage'] / tot * 100))
        lines += ['', '| Ship | Fleet | Life: report | model | Share of fleet damage: report | model | Factors (damage, focus) |',
                  '| --- | --- | --- | --- | --- | --- | --- |']
        for n, (f, d) in o['ships'].items():
            sim, r = res[f]
            if n not in sim.names:
                continue
            i = sim.names.index(n)
            fx = cal['ship_factors'].get(n, {})
            lines.append('| %s | %d | %s | %.0f s | %s | %.1f%% | %.2f, %.2f |' % (
                n, f, ('%.0f s%s' % (d['life'], ' (alive)' if d.get('alive') else '')) if 'life' in d else '', r['life'][i], '%.1f%%' % (d['share'] * 100) if 'share' in d else '',
                r['ship_damage'][i] / r['damage'] * 100 if r['damage'] else 0, fx.get('damage', 1), fx.get('focus', 1)))
        lines.append('')
    os.makedirs(out_dir, exist_ok=True)
    open(os.path.join(out_dir, 'calibration.md'), 'w', encoding='utf-8').write('\n'.join(lines))
    log('Wrote data/calibration.json and out/calibration.md (%.0f s).' % (time.time() - t0))
    data.calibration = cal
    return cal
