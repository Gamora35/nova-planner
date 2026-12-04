"""Fit the opponent model to your fight reports (data/fights/*.json with use_for_calibration: true).

Each report is fought again as one battle of all five fleets against an opponent of the report's strength. Two
opponent models (settings.json enemy.opponent_model, or calibrate --model):

- "pool" (model.Battle): one shared opponent; its fire spreads over our living fleets, a fleet that falls passes its
  share on, and it wears down with the damage it takes, its fire times (what is left)^fire_shape.
- "fleets" (model.FleetsBattle): the opponent as its fleets (the report's opponent_fleets): a strong one with
  main_share of its strength and the others splitting the rest, each next one rest_ratio times the one before. Each
  fires by its strength and wears down on its own; our fire spreads over its living fleets by their size^spread, so its
  weak fleets fall first and the rest of the fight is against its strong fleet. Our guns meet their own evasion, armor
  and resistance in its strong fleet and in the others. Its fleets' kills of ours (opponent_detail) and the round logs
  (data/fights/rounds/) show how its fire and ours ran over time, and when its weak fleets fell.

Fitted together over all reports, on each fleet's survival time and share of the damage, each ship's share of its
fleet's damage, when each ship died, how much of the opponent was destroyed and, where a report has them, its round log
(our fire and its fire per 30 s, as shares of the fight's) and its fleets' kills: its fire and the damage it takes per
million strength, how its fire spreads over the fleets (pressure, Fleet 1 = 1), how often our shots meet an unshielded
target, how its fire splits over the rows (front, main, rear, flagship: what the ships' death times say, not the
formation's stated split; one split for Fleet 1, one for Fleets 2-5), and one fire level per report around the common
one. With "use_ship_factors" each ship also gets two correction factors from what the reports show and the model
doesn't: damage (Troy, for example, does far more than its stats suggest) and focus (how much more fire it draws, from
when it died relative to its fleet). Both are shrunk towards 1 and capped at 4x (focus at 2.5x), each fleet's damage
factors have a geometric mean of 1; opponent and factors are fitted in turns, seven rounds.

Each report is simulated with the line-up it was fought with: its "setup" (fleets, positions, levels, items, the
enhancements switched on and the admirals' row and skill levels). A report without one gets the current line-up written into it the first time it is used (and
apply-plan, apply-upgrades and set-level write it before they change anything), so moving ships, levelling or switching
on an enhancement later doesn't change what the report is compared with. An enhancement with "since": "YYYY-MM-DD" in
ships.json counts as off for reports fought before that day when their setup is written.

Older reports count less: each report's part of the fit (and of the ship factors) is weighted by half per
settings.json enemy.report_half_life_days before the newest report, since the research of its day and the opponents
of that time aren't kept with it.

The fit: the simplex (Nelder-Mead) moves the opponent's parameters with each report's fire level held, then a scan
sets each report's level, and so on in turns.

The prediction check: before it fits, calibrate predicts each report the previous calibration hasn't seen, at the
common fire level and against the calibration's average opponent (its fire mix, and for "fleets" its fleets), not the
report's own loadout or the kills of its fleets, which are known only after the fight: what the planner knows before a
fight. It keeps the score in data/predictions.json and out/predictions.md. --holdout fits without the newest reports
and predicts them, to compare models.
"""
import datetime, math, multiprocessing as mp, os, re, time
from collections import Counter
from .data import (pos_row, write_json, write_text, read_json, parse_item, item_label, DataError, SECTIONS,
                   parse_effects, with_enhancements, all_effect_rows, admirals_at, admiral_levels, Research, Data)
from .state import State
from .model import FleetSim, Battle, FleetsBattle, enemy_params, assembly, targets_of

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
    """The data with the ships' enhancements, the admirals' row and skill levels and the research as a fight report's
    setup lists them, and the skills' and research's effects with them; everything else as it is now."""
    def __init__(self, data, enh, adm=None, research=None):
        self._data = data
        self.ships = dict(data.ships)
        self.changed = []
        rows = data.effect_rows
        if research is not None and data.research is not None and research_doc(data) != research:
            self.research, self._hr = Research(research), {}
            rows = [r for r in rows if not str(r.get('_src', '')).startswith('research.json')] + self.research.fight_rows()
            self.changed.append('research')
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
            self.effect_rows = rows
            self.effects = parse_effects(all_effect_rows(rows, self.admirals, self.ships.values()), set(self.ships))
        else:
            self.effects = data.effects

    def hull_research(self, ship):
        return Data.hull_research(self, ship)    # with this view's research, if the report's differs

    def __getattr__(self, k):
        return getattr(self._data, k)


def research_doc(data):
    """research.json as a fight report's setup keeps it (its notes left out): the research the fight was fought with."""
    if not data.research_path or not os.path.exists(data.research_path):
        return None
    strip = lambda o: {k: strip(v) for k, v in o.items() if k != '_note'} if isinstance(o, dict) else o
    return strip(read_json(data.research_path))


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
    o['won'] = o['destroyed'] >= 0.999
    det = rep.get('opponent_detail') or {}
    o['n_foes'] = int(rep.get('opponent_fleets') or len(det) or 5)
    kills = {int(k): float(v['kills']) for k, v in det.items() if isinstance(v, dict) and v.get('kills') is not None}
    o['kills'] = kills if len(kills) == o['n_foes'] and sum(kills.values()) > 0 else None
    st = {int(k): float(v['strength']) for k, v in det.items() if isinstance(v, dict) and v.get('strength')}
    o['foe_strength'] = st if len(st) == o['n_foes'] else None
    o['log'] = round_log(data.rounds.get(rep['name']), o)
    lo = data.loadouts.get(rep['name'])
    o['foe_stats'] = loadout_fleets(lo) if lo else None
    if o['foe_stats']:
        o['n_foes'] = len(o['foe_stats'])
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


BIN = 30.0         # round logs are compared per 30 s


def round_log(rows, o):
    """What a round log shows: per 30 s window the damage our fleets took ('us') and the opponent's fleets took
    ('them'), the windows it covers, and when each of the opponent's weak fleets was last hit (as it fell: in a fight
    you won all of them, else those last hit more than 20 s before the log ends). None without a log."""
    if not rows:
        return None
    end = max(r[0] for r in rows)
    nb = int(end // BIN) + 1
    us, them = [0.0] * nb, [0.0] * nb
    last, got = {}, Counter()
    for t, side, f, dmg, _ in rows:
        (us if side == 'us' else them)[int(t // BIN)] += dmg
        if side == 'them':
            last[f] = max(last.get(f, 0.0), t); got[f] += dmg
    main = max(o['kills'], key=o['kills'].get) if o.get('kills') else (max(got, key=got.get) if got else None)
    fell = sorted((t + 1.5 for f, t in last.items() if f != main and (o['won'] or t < end - 20)), reverse=True)
    return {'end': end, 'us': us, 'them': them, 'fell': fell}


SELF = [('dmg', r"this ship's (?:(?:Laser|Missile|Kinetic) )?Damage by (\d+)% in combat"),
        ('evd', r"this ship's Evasion by ([\d,]+) in combat"), ('armor', r"this ship's Armor by (\d+)%")]
# a weapon's share of its ship's fire by size: the catalog's attack per second, L : M : S (the same for blue, epic, legendary)
GUN_SIZE = {'L': 1.6, 'M': 1.0, 'S': 0.32}
GUN_TYPES = ('kin', 'beam', 'mis')


def loadout_fleets(doc):
    """The opponent's fleets from its loadout (data/fights/loadouts/), strongest first: each fleet's strength (its ships'
    power), fire (their DPS with their own damage skills), HP + shield, and the evasion, armor and resistance our guns
    meet in it (weighted by HP + shield, with the ships' own evasion and armor skills). mix: its fire by type, each
    ship's fire split over its weapons by size (None if no ship lists its weapons)."""
    out = []
    for f, ships in doc['fleets'].items():
        fire = ehp = ev = ar = rs = 0.0
        mix = dict.fromkeys(GUN_TYPES, 0.0)
        for sh in ships:
            b = {k: sum(float(v.replace(',', '')) for t in sh.get('skills', []) for v in re.findall(rx, t)) for k, rx in SELF}
            h = sh['HP'] + sh['SHD']
            dps = sh['DPS'] * (1 + b['dmg'] / 100.0)
            fire += dps
            ehp += h
            ev += h * (sh['EVD'] + b['evd'])
            ar += h * sh['Armor'] * (1 + b['armor'] / 100.0)
            rs += h * (sh['res_kin'] + sh['res_beam']) / 2.0
            guns = [w.split() for w in sh.get('weapons', [])]
            guns += guns[-1:] * sh.get('hidden_weapons', 0)          # behind the screen's edge: like the last one seen
            wt = sum(GUN_SIZE[s] for s, _ in guns)
            for s, t in guns:
                mix[t] += dps * GUN_SIZE[s] / wt
        tm = sum(mix.values())
        out.append({'fleet': int(f), 'strength': sum(sh['power'] for sh in ships), 'fire': fire, 'ehp': ehp,
                    'evasion': ev / ehp, 'armor': ar / ehp, 'resistance': rs / ehp,
                    'mix': {t: v / tm for t, v in mix.items()} if tm else None})
    return sorted(out, key=lambda x: -x['strength'])


def kill_ranks(obs):
    """The share of the opponent's kills by its fleets' rank (its strongest fleet first), over the reports with a
    loadout and kills per fleet; None without one."""
    rows = [[o['kills'].get(x['fleet'], 0.0) / sum(o['kills'].values()) for x in o['foe_stats']]
            for o in obs if o['foe_stats'] and o['kills']]
    if not rows:
        return None
    return [sum(r[j] for r in rows if len(r) > j) / sum(1 for r in rows if len(r) > j) for j in range(max(map(len, rows)))]


def report_mix(o, ranks):
    """The fire by type that hit us in a report with a loadout: its fleets' mixes weighted by their kills (from
    opponent_detail), else by the loadouts' kills by rank, else by their fire. None without the weapons."""
    fl = o['foe_stats']
    if not fl or any(x['mix'] is None for x in fl):
        return None
    if o['kills']:
        w = [o['kills'].get(x['fleet'], 0.0) for x in fl]
    elif ranks:
        w = [ranks[j] if j < len(ranks) else 0.0 for j in range(len(fl))]
    else:
        w = [x['fire'] for x in fl]
    tw = sum(w) or 1.0
    return {t: sum(wj * x['mix'][t] for wj, x in zip(w, fl)) / tw for t in GUN_TYPES}


def loadout_template(fleet_lists):
    """The average opponent of the loadouts, rank by rank (its strongest fleet, the next ...): each rank's share of the
    fire, of the HP + shield and of the strength, and its evasion, armor and resistance."""
    if not fleet_lists:
        return None
    out = []
    for r in range(max(len(fl) for fl in fleet_lists)):
        rows = [(fl[r], fl) for fl in fleet_lists if len(fl) > r]
        sh = lambda k: sum(x[k] / sum(y[k] for y in fl) for x, fl in rows) / len(rows)
        out.append({'fire': sh('fire'), 'ehp': sh('ehp'), 'strength': sh('strength'),
                    'evasion': sum(x['evasion'] for x, _ in rows) / len(rows), 'armor': sum(x['armor'] for x, _ in rows) / len(rows),
                    'resistance': sum(x['resistance'] for x, _ in rows) / len(rows)})
    return out


def used_reports(data):
    return [(path, rep) for path, rep in zip(data.fight_files, data.fights) if rep.get('use_for_calibration')]


def stamp_setups(data, state, log=print):
    """Write the current line-up into every report used for calibration that has no setup yet, the enhancements
    switched on into every setup that doesn't list them (without those whose "since" is later than the report), and
    the admirals' levels and research.json as they are now into every setup without them.
    Returns the names of the reports that got a line-up."""
    done, enh_done, adm_done, res_done, off = [], [], [], [], set()
    for path, rep in used_reports(data):
        st = rep.get('setup')
        if st and 'enhancements' in st and 'admirals' in st and 'research' in st:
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
        if 'research' not in st and research_doc(data) is not None:
            st['research'] = research_doc(data)
            res_done.append(rep['name'])
        write_json(path, rep)
    if done:
        log('Fight reports now holding the line-up they were fought with (the current one): ' + ', '.join(done))
    if enh_done:
        log('Fight reports now listing the enhancements switched on when they were fought: %s%s' % (
            ', '.join(enh_done), ' (%s)' % ', '.join(sorted(off)) if off else ''))
    if adm_done:
        log('Fight reports now listing the admirals\' row and skill levels (the current ones): ' + ', '.join(adm_done))
    if res_done:
        log('Fight reports now keeping the research (research.json as it is now): ' + ', '.join(res_done))
    return done


class Fitter:
    """The reports `names` (default: every one used for calibration) and the opponent model to fit them with."""
    def __init__(self, data, names=None, model=None):
        self.data = data
        self.model = model or data.settings['enemy'].get('opponent_model', 'pool')
        if self.model not in MODELS:
            raise DataError('opponent_model %r: use %s' % (self.model, ' or '.join(MODELS)))
        self.obs, self.lineups, self.views, self.weights, self.reports = [], [], [], [], []
        reps = [(p, r) for p, r in used_reports(data) if names is None or r['name'] in names]
        # older reports count less (settings.json enemy.report_half_life_days): what a report can't keep of its day, as the
        # research then and the opponents of that time, drifts away; half the weight per half-life before the newest report
        hl = data.settings['enemy'].get('report_half_life_days')
        day = lambda r: datetime.date.fromisoformat(str(r.get('date', ''))[:10]) if r.get('date') else None
        newest = max((day(r) for _, r in reps if day(r)), default=None)
        for path, rep in reps:
            age = (newest - day(rep)).days if newest and day(rep) else 0
            self.weights.append(0.5 ** (age / float(hl)) if hl else 1.0)
            self.reports.append(rep)
            lay = Layout(data, setup=rep['setup']) if rep.get('setup') else Layout(data, state=State(data))
            enh = (rep.get('setup') or {}).get('enhancements')
            view = AsFought(data, enh if enh is not None else enhancements_at(data, lay.place, rep.get('date')),
                            (rep.get('setup') or {}).get('admirals'), (rep.get('setup') or {}).get('research'))
            self.views.append(view)
            self.obs.append(observation(data, lay, rep))
            self.lineups.append({f: [(n, p, assembly(view, view.ships[n], lay.level[n], lay.items.get(n, [])))
                                     for n, p in sorted(lay.fleet(f), key=lambda x: x[1]) if data.ships[n].usable]
                                 for f in data.admirals})
        self.base = enemy_params(data, None)
        self.template = loadout_template([o['foe_stats'] for o in self.obs if o['foe_stats']]) if self.model == 'fleets' else None
        # its fire by type: a report with a loadout fights its own (weighted by its fleets' kills); the others, and the
        # planner, the average of those (settings.json enemy.fire_mix_from_loadouts: false keeps settings' fire_mix)
        self.fire_mix = None
        if data.settings['enemy'].get('fire_mix_from_loadouts', True):
            ranks = kill_ranks(self.obs)
            for o in self.obs:
                o['fire_mix'] = report_mix(o, ranks)
            mixed = [(w, o['fire_mix']) for w, o in zip(self.weights, self.obs) if o['fire_mix']]
            if mixed:
                tw = sum(w for w, _ in mixed)
                self.fire_mix = {t: round(sum(w * m[t] for w, m in mixed) / tw, 4) for t in GUN_TYPES}
        self.fixed_pressure = not data.settings['enemy'].get('fit_fleet_pressure', True)   # keep settings' spread
        self.fit_shape = bool(data.settings['enemy'].get('fit_fire_shape', False))
        self.use_logs = data.settings['enemy'].get('fit_round_logs', True)
        self.BOUNDS = self.POOL + ((self.FLEETS_LO if self.template else self.FLEETS) if self.model == 'fleets' else [])
        self.NP = len(self.BOUNDS)
        self.factors = {}
        self.pool = None                          # worker processes (run() starts them)

    # parameter vector <-> opponent; every opponent parameter is kept inside a plausible range
    POOL = [('press2', 0.05, 3.0), ('press3', 0.05, 3.0), ('press4', 0.05, 3.0), ('press5', 0.05, 3.0), ('unshielded', 0.05, 0.6),
            ('main', 0.05, 0.45), ('rear', 0.02, 0.30), ('flagship', 0.01, 0.15),       # Fleets 2-5; the front row the rest
            ('main1', 0.05, 0.45), ('rear1', 0.02, 0.30), ('flagship1', 0.01, 0.15),    # Fleet 1's own
            ('fire_per_m', 5e3, 5e5), ('hp_per_m', 2e5, 2e7), ('fire_shape', 0.1, 2.0)]
    # opponent model "fleets": its strong fleet's share of its strength, the others' split, how our fire spreads over its
    # fleets, the evasion our guns meet in its strong fleet and in the others, and their armor and resistance against
    # settings.json's
    FLEETS = [('main_share', 0.2, 0.97), ('rest_ratio', 0.2, 1.0), ('spread', 0.0, 1.5), ('main_evasion', 1000, 16000),
              ('other_evasion', 500, 12000), ('main_tough', 0.2, 6.0), ('other_tough', 0.1, 4.0)]
    FLEETS_START = {'main_share': 0.6, 'rest_ratio': 0.7, 'spread': 0.3, 'main_evasion': 8000, 'other_evasion': 4000,
                    'main_tough': 1.5, 'other_tough': 0.6, 'evd_bonus': 500, 'tough': 1.2}
    # with loadouts (data/fights/loadouts/) its fleets are what they show; fitted: how our fire spreads over them, and
    # what the fight adds to their evasion (admiral, formation) and multiplies their armor and resistance by
    FLEETS_LO = [('spread', 0.0, 1.5), ('evd_bonus', -1500, 4000), ('tough', 0.3, 3.0)]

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
        if self.model == 'fleets':
            st = dict(self.FLEETS_START, **(self.data.settings['enemy'].get('fleets_start') or {}))
            vals += [st[k] for k, _, _ in (self.FLEETS_LO if self.template else self.FLEETS)]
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
        e['model'] = self.model
        if self.fire_mix:
            e['fire_mix'] = self.fire_mix
        if self.model == 'fleets' and self.template:
            sp, eb, tf = v[14:17]
            e.update(spread=sp, evd_bonus=eb, tough=tf, template=self.template)
            rest = self.template[1:] or self.template
            w = sum(t['ehp'] for t in rest)
            e['main_target'] = met(self.template[0], eb, tf)
            e['other_target'] = met({k: sum(t[k] * t['ehp'] for t in rest) / w for k in ('evasion', 'armor', 'resistance')}, eb, tf)
        elif self.model == 'fleets':
            ms, rr, sp, me, oe, mt, ot = v[14:21]
            e.update(main_share=ms, rest_ratio=rr, spread=sp,
                     main_target={'evasion': me, 'armor': self.base['armor'] * mt, 'resistance': self.base['resistance'] * mt},
                     other_target={'evasion': oe, 'armor': self.base['armor'] * ot, 'resistance': self.base['resistance'] * ot})
        return e

    def foes(self, k, e, m):
        """Report k's opponent fleets for the "fleets" model, its strong fleet first, and the targets our guns meet in
        them: from its loadout, else the loadouts' average opponent, else the fitted split."""
        o = self.obs[k]
        S = o['strength']
        if e.get('template'):
            fl = o['foe_stats'] or e['template'][:o['n_foes']]
            ft, et = sum(x['fire'] for x in fl), sum(x['ehp'] for x in fl)
            base = {kk: v for kk, v in e.items() if kk not in ('targets', 'target_mix', 'template')}
            tg = [dict(base, **met(x, e['evd_bonus'], e['tough'])) for x in fl]
            return [{'fire': e['fire_per_m'] * S * x['fire'] / ft * math.exp(m), 'pool': e['hp_per_m'] * S * x['ehp'] / et,
                     'target': j} for j, x in enumerate(fl)], tg
        if o['foe_strength']:
            w = sorted(o['foe_strength'].values(), reverse=True)
            tot = sum(w); w = [x / tot for x in w]
        else:
            n = o['n_foes']
            r = [e['rest_ratio'] ** j for j in range(n - 1)]
            w = [e['main_share']] + [(1 - e['main_share']) * x / sum(r) for x in r] if n > 1 else [1.0]
        return [{'fire': e['fire_per_m'] * S * x * math.exp(m), 'pool': e['hp_per_m'] * S * x, 'target': 0 if j == 0 else 1}
                for j, x in enumerate(w)], targets_of(e)

    def battle(self, k, e, m, record=None):
        """Report k's battle with opponent e, its fire times exp(m) (this opponent's make-up against the average)."""
        o = self.obs[k]
        sims = {}
        foes, tg = self.foes(k, e, m) if e.get('model') == 'fleets' else (None, None)
        for f in self.data.admirals:
            ef = dict(e, row_share=e['row_share_by_fleet'].get(str(f), e['row_share']))
            if o.get('fire_mix'):
                ef['fire_mix'] = o['fire_mix']
            if tg:
                ef['targets'] = tg
            sims[f] = FleetSim(self.views[k], f, self.lineups[k][f], ef, self.factors)
        cap = float(self.data.settings.get('time_cap_s', 600))
        if e.get('model') == 'fleets':
            res, info = FleetsBattle(sims, foes, e['fleet_pressure'], e.get('fire_shape', 1.0), e['spread']).run(cap, record)
        else:
            res, info = Battle(sims, e['fire_per_m'] * o['strength'] * math.exp(m), e['hp_per_m'] * o['strength'],
                               e['fleet_pressure'], e.get('fire_shape', 1.0)).run(cap, record)
        return {f: (sims[f], res[f]) for f in sims}, info

    def simulate(self, x):
        """Each report's battle: [{fleet: (FleetSim, result)}]; self.info holds each battle's end, win and what is left of
        the opponent, self.records their steps (for the round logs)."""
        e = self.enemy_of(x)
        out, self.info, self.records = [], [], []
        for k in range(len(self.obs)):
            rec = []
            res, info = self.battle(k, e, x[self.NP + k], rec)
            out.append(res); self.info.append(info); self.records.append(rec)
        return out

    def outcome_loss(self, o, res, info):
        """How far the battle is from the report: the part every model is judged on (predictions use it too)."""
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

    def time_loss(self, o, info, rec):
        """The round log against the battle: our fire and its fire per 30 s as shares of what the log covers, when its
        weak fleets fell, and (model "fleets") how much of the killing its strong fleet did."""
        L = 0.0
        lg = o['log']
        if lg and self.use_logs and rec is not None:
            mu, mt = log_bins(rec, len(lg['us']), lg['end'])
            for model_b, log_b in ((mu, lg['us']), (mt, lg['them'])):
                ms, ls = sum(model_b) or 1.0, sum(log_b) or 1.0
                for a, b in zip(model_b, log_b):
                    L += 0.5 * (math.log(max(a / ms, 0.01)) - math.log(max(b / ls, 0.01))) ** 2
            if self.model == 'fleets' and lg['fell']:
                ends = sorted((t if t is not None else info['end'] for t in info['foe_end'][1:]), reverse=True)
                for a, b in zip(ends, lg['fell']):
                    L += 0.5 * (math.log(max(a, 1.0)) - math.log(b)) ** 2
        if self.model == 'fleets' and o['kills'] and info.get('foe_fire'):
            ff = info['foe_fire']; obs_rest = 1 - max(o['kills'].values()) / sum(o['kills'].values())
            L += 1.0 * (math.log(max(1 - ff[0] / (sum(ff) or 1.0), 0.005)) - math.log(max(obs_rest, 0.005))) ** 2
        return L

    def report_loss_k(self, k, e, m):
        rec = [] if self.obs[k]['log'] else None
        res, info = self.battle(k, e, m, rec)
        return self.outcome_loss(self.obs[k], res, info) + self.time_loss(self.obs[k], info, rec)

    def report_losses(self, x):
        n = len(self.obs)
        if self.pool:
            out = {}
            for part in self.pool.map(_losses, [(c, x, self.factors) for c in self.chunks()]):
                out.update(part)
            return [out[k] for k in range(n)]
        e = self.enemy_of(x)
        return [self.report_loss_k(k, e, x[self.NP + k]) for k in range(n)]

    def chunks(self):
        W = self.pool._processes
        return [c for c in (list(range(i, len(self.obs), W)) for i in range(W)) if c]

    def loss(self, x):
        L = sum(w * l for w, l in zip(self.weights, self.report_losses(x)))
        m = x[self.NP:]                               # each opponent's fire level: near the common one, averaging it
        return L + 0.5 * sum(v * v for v in m) + 4.0 * (sum(m) / len(m)) ** 2

    def best_level(self, k, e):
        best = None
        for j in range(-12, 13):
            m = j * 0.08
            L = self.report_loss_k(k, e, m) + 0.5 * m * m
            if best is None or L < best[0]:
                best = (L, m)
        return best[1]

    def fit_levels(self, x):
        """Each report's own fire level by a scan with the rest fixed: the battles are close, so a small change in fire
        flips a fight from won to lost, which the joint fit can't find its way across."""
        x = list(x)
        if self.pool:
            for part in self.pool.map(_levels, [(c, x, self.factors) for c in self.chunks()]):
                for k, m in part:
                    x[self.NP + k] = m
            return x
        e = self.enemy_of(x)
        for k in range(len(self.obs)):
            x[self.NP + k] = self.best_level(k, e)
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


MODELS = ('pool', 'fleets')


def met(x, evd_bonus, tough):
    """What our guns meet in an opponent fleet of the loadouts: its evasion plus the fight's, armor and resistance times it."""
    return {'evasion': x['evasion'] + evd_bonus, 'armor': x['armor'] * tough, 'resistance': x['resistance'] * tough}


def log_bins(rec, nb, end=None):
    """A battle's steps as the round log's windows: (damage our fleets took, damage the opponent took) per 30 s, up
    to where the log ends."""
    us, them = [0.0] * nb, [0.0] * nb
    for t, dt, took, per in rec:
        mid = t + dt / 2
        b = int(mid // BIN)
        if b < nb and (end is None or mid <= end + 1.5):
            us[b] += sum(took.values()); them[b] += sum(per)
    return us, them


# ------------------------------------------------------------------------------------------------ worker processes
_F = None


def _init(folder, names, model):
    """A worker: its own copy of the data and the reports (spawned processes share nothing)."""
    global _F
    from .data import Data
    d = Data(folder)
    d.calibration = None
    _F = Fitter(d, names, model)


def _losses(task):
    ks, x, factors = task
    _F.factors = factors
    e = _F.enemy_of(x)
    return [(k, _F.report_loss_k(k, e, x[_F.NP + k])) for k in ks]


def _levels(task):
    ks, x, factors = task
    _F.factors = factors
    e = _F.enemy_of(x)
    return [(k, _F.best_level(k, e)) for k in ks]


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


def holdout_names(reps, spec):
    """The reports --holdout names: a number (the newest that many) or names, comma-separated (a part of one will do)."""
    if not spec:
        return []
    names = [r['name'] for _, r in sorted(reps, key=lambda x: (str(x[1].get('date', '')), x[1]['name']))]
    if str(spec).isdigit():
        return names[-int(spec):]
    out = []
    for part in str(spec).split(','):
        hit = [n for n in names if part.strip() and part.strip().lower() in n.lower()]
        if not hit:
            raise DataError('--holdout: no report used for calibration matches %r' % part)
        out += [n for n in hit if n not in out]
    return out


def start_pool(data, names, model, workers):
    if workers is None:
        workers = max(1, (os.cpu_count() or 2) - 1)
    workers = min(workers, len(names))
    if workers < 2:
        return None
    return mp.get_context('spawn').Pool(workers, initializer=_init, initargs=(data.folder, names, model))


def run(data, out_dir, log=print, holdout=None, model=None, workers=None):
    """Fit the opponent to the reports and write data/calibration.json and out/calibration.md. With holdout, fit
    without those reports, predict them and write out/holdout_<model>.md only."""
    t0 = time.time()
    prev = data.calibration
    data.calibration = None                      # fit from the settings' opponent, not from an earlier fit
    stamp_setups(data, State(data), log)
    reps = used_reports(data)
    model = model or data.settings['enemy'].get('opponent_model', 'pool')
    held = holdout_names(reps, holdout)
    if prev and not held:                        # the honest test first: the new reports as the last fit expected them
        new = [r['name'] for _, r in reps if r['name'] not in prev.get('reports', {})]
        if new:
            predict(data, prev, new, out_dir, log)
            data.calibration = None
    names = [r['name'] for _, r in reps if r['name'] not in held]
    if not names:
        log('No fight report has use_for_calibration: true.'); return None
    F = Fitter(data, names, model)
    for o in F.obs:
        if o['unmatched']:
            log('%s: no ship found for %s' % (o['name'], ', '.join(o['unmatched'])))
    F.pool = start_pool(data, names, model, workers)
    try:
        x = F.fit_levels(F.x0())
        log('Fitting the %s opponent to %d reports%s (%s)...' % (
            model, len(F.obs), ', leaving out ' + ', '.join(held) if held else '',
            '%d processes' % F.pool._processes if F.pool else 'one process'))
        factors = data.settings.get('use_ship_factors', True)
        NR = 7 if factors else 2                     # the opponent, then the ship factors, in turns; without factors a restart
        for rnd in range(NR):
            # the simplex moves the opponent's parameters with each report's fire level held: the scan after it sets
            # the levels anyway (on its grid), and a simplex of 29 dimensions instead of 14 learns slowly
            lv = x[F.NP:]
            xs, L = nelder_mead(lambda p: F.loss(list(p) + lv), x[:F.NP], step=0.4 if rnd == 0 else 0.15,
                                iters=1200 if rnd == 0 else 600, log=log)
            x = F.fit_levels(list(xs) + lv); L = F.loss(x)
            log('round %d: loss %.3f (%.0f s)' % (rnd + 1, L, time.time() - t0))
            if factors and rnd < NR - 1:
                F.factors = F.ship_factors(x)
    finally:
        if F.pool:
            F.pool.terminate()
            F.pool = None
    e = F.enemy_of(x)
    # the common level is the average opponent: the reports' own fire levels, weighted, go into its fire, so a report's
    # level says how far its opponent was from the average one (the battles stay as fitted)
    mbar = sum(w * x[F.NP + k] for k, w in enumerate(F.weights)) / sum(F.weights)
    e['fire_per_m'] *= math.exp(mbar)
    levels = [x[F.NP + k] - mbar for k in range(len(F.obs))]
    from .model import our_strength
    ratio = float(data.settings['enemy'].get('strength_ratio', 1.1))
    e['dps'] = e['fire_per_m'] * ratio * our_strength(data) / 1e6      # the planning opponent's fire (rank_ships)
    res_all = F.simulate(x)
    common = [F.battle(k, e, 0.0) for k in range(len(F.obs))]         # each report at the common fire level
    keys = ['fire_per_m', 'hp_per_m', 'dps', 'row_share', 'row_share_by_fleet', 'fleet_pressure', 'evasion', 'armor',
            'resistance', 'unshielded_share', 'fire_shape', 'fire_mix', 'model']
    if model == 'fleets':
        keys += ['spread', 'main_target', 'other_target', 'planner_mix'] + (
            ['evd_bonus', 'tough', 'template'] if F.template else ['main_share', 'rest_ratio'])
        # the planner's opponent doesn't wear down: our guns meet its fleets in the share of our damage that went to
        # its strong fleet in these battles
        to_main = sum(w * info['foe_taken'][0] for w, info in zip(F.weights, F.info))
        allin = sum(w * sum(info['foe_taken']) for w, info in zip(F.weights, F.info)) or 1.0
        e['planner_mix'] = [round(to_main / allin, 4), round(1 - to_main / allin, 4)]
    cal = {'_note': 'Written by "python nsa.py calibrate"; delete this file to use settings.json alone.',
           'fitted': time.strftime('%Y-%m-%d %H:%M'), 'loss': round(L, 4),
           'enemy': {k: e[k] for k in keys},
           'reports': {o['name']: {'won': info['won'], 'end_s': round(info['end']), 'destroyed': round(1 - info['enemy_left'], 3),
                                   'fire_level': round(levels[k], 3)}
                       for k, (o, info) in enumerate(zip(F.obs, F.info))},
           'ship_factors': {n: {'damage': round(v.get('damage', 1.0), 3), 'focus': round(v.get('focus', 1.0), 3)} for n, v in sorted(F.factors.items())}}
    if held:
        cal['_note'] = 'A test fit without %s (calibrate --holdout): not the calibration the planner uses.' % ', '.join(held)
        rows = predict(data, cal, held, out_dir, log, record=False)
        os.makedirs(out_dir, exist_ok=True)
        md = os.path.join(out_dir, 'holdout_%s.md' % model)
        write_text(md, '\n'.join(
            ['# Holdout test: the %s opponent' % model, '',
             'Fitted %s from %d reports without %s (loss %.3f, %.0f s), then those predicted at the common fire level, as '
             'the planner sees a fight before it happens.' % (cal['fitted'], len(F.obs), ', '.join(held), L, time.time() - t0), '']
            + prediction_lines(rows) + [''] + calibration_lines(F, e, levels, cal, res_all, common)))
        log('Wrote %s (%.0f s).' % (md, time.time() - t0))
        data.calibration = prev
        return dict(cal, rows=rows)
    write_json(os.path.join(data.folder, 'calibration.json'), cal)
    os.makedirs(out_dir, exist_ok=True)
    write_text(os.path.join(out_dir, 'calibration.md'), '\n'.join(calibration_lines(F, e, levels, cal, res_all, common)))
    log('Wrote data/calibration.json and out/calibration.md (%.0f s).' % (time.time() - t0))
    data.calibration = cal
    return cal


def calibration_lines(F, e, levels, cal, res_all, common):
    """out/calibration.md: the fitted opponent, each report against its battle, the round logs against the model."""
    L = cal['loss']
    lines = ['# Calibration', '', 'Fitted %s from %s. Opponent model: %s. Loss %.3f.' % (
                 cal['fitted'], ', '.join(o['name'] for o in F.obs), F.model, L), '',
             '## Opponent', '',
             '- Fire by row on Fleet 1: ' + ', '.join('%s %.0f%%' % (r, v * 100) for r, v in e['row_share_by_fleet']['1'].items()),
             '- Fire by row on Fleets 2-5: ' + ', '.join('%s %.0f%%' % (r, v * 100) for r, v in e['row_share'].items()),
             '- How its fire spreads over your living fleets (Fleet 1 = 1): ' + ', '.join('Fleet %s %.2f' % (k, v) for k, v in e['fleet_pressure'].items()),
             '- Per million of its strength: fire %.0f/s at full strength; %.2fM of our damage to destroy it' % (e['fire_per_m'], e['hp_per_m'] / 1e6),
             '- Its fire as it wears down: full fire x (what is left%s)^%.2f (at half its strength, %.0f%% of its fire)' % (
                 ' of each of its fleets' if F.model == 'fleets' else '', e['fire_shape'], 100 * 0.5 ** e['fire_shape'])]
    if F.model == 'fleets' and F.template:
        T = e['template']
        mt, ot = e['main_target'], e['other_target']
        lines += ['- Its fleets from the loadouts (data/fights/loadouts/); a report without one gets their average, by rank: '
                  + '; '.join('%s %.0f%% of its strength, %.0f%% of its fire, %.0f%% of its HP + shield, evasion %.0f, armor %.0f, '
                              'resistance %.0f' % ('the strongest' if r == 0 else 'next', t['strength'] * 100, t['fire'] * 100,
                                                    t['ehp'] * 100, t['evasion'], t['armor'], t['resistance']) for r, t in enumerate(T)),
                  '- In the fight its evasion %+.0f, its armor and resistance x %.2f (fitted: admiral, formation, skills); our fire '
                  'spreads over its living fleets by their HP + shield^%.2f (0: evenly, 1: by size)' % (e['evd_bonus'], e['tough'], e['spread']),
                  '- What our guns meet: in its strong fleet evasion %.0f, armor %.0f, resistance %.0f; in the others evasion %.0f, '
                  'armor %.0f, resistance %.0f' % (mt['evasion'], mt['armor'], mt['resistance'], ot['evasion'], ot['armor'], ot['resistance']),
                  '- The planner\'s opponent (it doesn\'t wear down): %.0f%% of our damage on its strong fleet, as in these battles'
                  % (e['planner_mix'][0] * 100)]
    elif F.model == 'fleets':
        n = 5
        r = [e['rest_ratio'] ** j for j in range(n - 1)]
        split = [e['main_share']] + [(1 - e['main_share']) * v / sum(r) for v in r]
        mt, ot = e['main_target'], e['other_target']
        lines += ['- Its fleets (five): the strong one %.0f%% of its strength, the others %s; our fire spreads over its living '
                  'fleets by their size^%.2f (0: evenly, 1: by size)' % (split[0] * 100, ', '.join('%.0f%%' % (v * 100) for v in split[1:]),
                                                                       e['spread']),
                  '- What our guns meet: in its strong fleet evasion %.0f, armor %.0f, resistance %.0f; in the others evasion %.0f, '
                  'armor %.0f, resistance %.0f' % (mt['evasion'], mt['armor'], mt['resistance'], ot['evasion'], ot['armor'], ot['resistance']),
                  '- The planner\'s opponent (it doesn\'t wear down): %.0f%% of our damage on its strong fleet, as in these battles'
                  % (e['planner_mix'][0] * 100)]
    else:
        lines.append('- Evasion %.0f, armor %.0f, resistance %.0f' % (e['evasion'], e['armor'], e['resistance']))
    fm = lambda m: 'kinetic %.0f%%, laser %.0f%%, missile %.0f%%' % (m['kin'] * 100, m['beam'] * 100, m['mis'] * 100)
    mixed = [o for o in F.obs if o.get('fire_mix')]
    if F.fire_mix:
        lines.append('- Its fire by type: %s (the planner\'s opponent and the reports without a loadout: the average of %s, '
                     'from its ships\' weapons, each fleet by its share of the kills)' % (
                         fm(e['fire_mix']), '; '.join('%s %s' % (o['name'], fm(o['fire_mix'])) for o in mixed)))
    else:
        lines.append('- Its fire by type: %s (settings.json)' % fm(e['fire_mix']))
    lines += ['- %.0f%% of our hits land on targets without shields' % (e['unshielded_share'] * 100), '',
              'Its fire vs the average: each report\'s own fire level. At the common level: the battle with the average '
              'opponent of that strength, as the planner sees it.', '',
              '| Report | Weight | Opponent | Its fire vs the average | Result: report | model | at the common level | '
              'Opponent destroyed: report | model | at the common level | Fight: model |',
              '| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |']
    for k, (o, info) in enumerate(zip(F.obs, F.info)):
        c = common[k][1]
        lines.append('| %s | %.2f | %.2fM | %+.0f%% | %s | %s | %s | %.0f%% | %.0f%% | %.0f%% | %.0f s |' % (
            o['name'], F.weights[k], o['strength'], (math.exp(levels[k]) - 1) * 100, 'won' if o['won'] else 'lost',
            'won' if info['won'] else 'lost', 'won' if c['won'] else 'lost', o['destroyed'] * 100,
            (1 - info['enemy_left']) * 100, (1 - c['enemy_left']) * 100, info['end']))
    lines.append('')
    for k, (o, res, info) in enumerate(zip(F.obs, res_all, F.info)):
        tot = sum(r['damage'] for _, r in res.values()) or 1
        lines += ['## %s' % o['name'], '']
        if F.model == 'fleets':
            ends = ', '.join('%.0f s' % t if t is not None else 'not destroyed' for t in info['foe_end'])
            ff = info['foe_fire']
            kl = ''
            if o['kills']:
                kl = '; its strong fleet\'s share of its kills: report %.0f%%, model %.0f%%' % (
                    100 * max(o['kills'].values()) / sum(o['kills'].values()), 100 * ff[0] / (sum(ff) or 1))
            src = ' (from its loadout)' if o['foe_stats'] else ''
            lines += ['Its fleets%s, strongest first, destroyed at: %s%s.' % (src, ends, kl)]
            if o['log'] and o['log']['fell']:
                lines[-1] += ' Its weak fleets fell (round log, last hit): %s.' % ', '.join('%.0f s' % t for t in sorted(o['log']['fell']))
            lines.append('')
        lg = o['log']
        if lg:
            mu, mt_ = log_bins(F.records[k], len(lg['us']), lg['end'])
            sh = lambda v: [a / (sum(v) or 1) for a in v]
            lines += ['Round log against the model, per 30 s as a share of the fight (the log misses some hits):', '',
                      '| Seconds | Its fire on us: log | model | Our fire on it: log | model |', '| --- | --- | --- | --- | --- |']
            for b, (a1, a2, a3, a4) in enumerate(zip(sh(lg['us']), sh(mu), sh(lg['them']), sh(mt_))):
                lines.append('| %d-%d | %.0f%% | %.0f%% | %.0f%% | %.0f%% |' % (b * BIN, (b + 1) * BIN, a1 * 100, a2 * 100, a3 * 100, a4 * 100))
            lines.append('')
        lines += ['| Fleet | Life: report | model | Damage share: report | model |', '| --- | --- | --- | --- | --- |']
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
    return lines


# ------------------------------------------------------------------------------------------------ the prediction check
def predict(data, cal, names, out_dir, log=print, record=True):
    """Fight the reports `names` with the calibration `cal` at the common fire level: what it expected before seeing
    them. record: add them to data/predictions.json (once per report and calibration) and rewrite out/predictions.md.
    Returns the rows."""
    data.calibration = cal
    model = cal['enemy'].get('model', 'pool')
    F = Fitter(data, names, model)
    for o in F.obs:         # what the planner knows before the fight: the average opponent, not its loadout or its kills
        o['fire_mix'] = o['foe_stats'] = None
    if data.settings.get('use_ship_factors', True):
        F.factors = dict(cal.get('ship_factors', {}))
    e = enemy_params(data, None)
    rows = []
    for k, o in enumerate(F.obs):
        res, info = F.battle(k, e, 0.0)
        tot = sum(r['damage'] for _, r in res.values()) or 1.0
        rows.append({'report': o['name'], 'date': str(F.reports[k].get('date', ''))[:10], 'calibration': cal['fitted'],
                     'model': model, 'predicted': time.strftime('%Y-%m-%d %H:%M'),
                     'won': [info['won'], o['won']], 'destroyed': [round(1 - info['enemy_left'], 3), round(o['destroyed'], 3)],
                     'end_s': [round(info['end']), int(F.reports[k].get('duration_s') or 0) or None],
                     'loss': round(F.outcome_loss(o, res, info), 3),
                     'fleets': {str(f): {'damage': [round(res[f][1]['damage']), round(fo['damage'])],
                                         'share': [round(res[f][1]['damage'] / tot, 4), round(fo['dshare'], 4)],
                                         'life': [round(max(res[f][1]['life']) if res[f][1]['life'] else 0), fo['life']]}
                                for f, fo in sorted(o['fleets'].items())}})
    for r in rows:
        log('Predicted %s with the calibration of %s: %s (report: %s), %.0f%% of the opponent destroyed (report %.0f%%).' % (
            r['report'], r['calibration'], 'won' if r['won'][0] else 'lost', 'won' if r['won'][1] else 'lost',
            r['destroyed'][0] * 100, r['destroyed'][1] * 100))
    if record and rows:
        path = os.path.join(data.folder, 'predictions.json')
        doc = read_json(path) if os.path.exists(path) else {
            '_note': 'Written by calibrate (and predict): each fight report as the calibration before it expected it, at the '
                     'common fire level, against what the report shows. [model, report] pairs. out/predictions.md keeps the score.',
            'predictions': []}
        have = {(p['report'], p['calibration']) for p in doc['predictions']}
        doc['predictions'] += [r for r in rows if (r['report'], r['calibration']) not in have]
        write_json(path, doc)
        os.makedirs(out_dir, exist_ok=True)
        write_text(os.path.join(out_dir, 'predictions.md'), '\n'.join(
            ['# Predictions', '', 'Each fight report as the calibration before it expected it (at the common fire level, as '
             'the planner sees a fight: the average opponent, not that one\'s loadout or kills): the honest test of the model. calibrate adds the reports it hasn\'t seen before it '
             'fits them; `python nsa.py predict` does it without fitting.', ''] + prediction_lines(doc['predictions'])) + '\n')
        log('Kept in data/predictions.json; the score is in out/predictions.md.')
    return rows


def prediction_lines(rows):
    """The score of predictions: results right, opponent destroyed, each fleet's damage and life, then each report."""
    if not rows:
        return ['No predictions yet.']
    n = len(rows)
    right = sum(1 for r in rows if r['won'][0] == r['won'][1])
    dd = sum(abs(r['destroyed'][0] - r['destroyed'][1]) for r in rows) / n
    def typ(vals):
        v = sorted(abs(x) for x in vals)
        return (math.exp(v[len(v) // 2]) - 1) * 100 if v else 0.0
    def bias(vals):
        return (math.exp(sum(vals) / len(vals)) - 1) * 100 if vals else 0.0
    L = ['%d predictions: the result right in %d; the opponent destroyed off by %.0f points on average; outcome loss %.2f '
         'per report (the fit\'s measure, lower is better).' % (n, right, dd * 100, sum(r['loss'] for r in rows) / n), '',
         '| Fleet | Damage: typical miss | model against report | Life: typical miss | model against report |',
         '| --- | --- | --- | --- | --- |']
    for f in sorted({f for r in rows for f in r['fleets']}):
        dm = [math.log(max(r['fleets'][f]['damage'][0], 1) / max(r['fleets'][f]['damage'][1], 1)) for r in rows if f in r['fleets']]
        lf = [math.log(max(r['fleets'][f]['life'][0], 1) / max(r['fleets'][f]['life'][1], 1)) for r in rows if f in r['fleets']]
        L.append('| %s | %.0f%% | %+.0f%% | %.0f%% | %+.0f%% |' % (f, typ(dm), bias(dm), typ(lf), bias(lf)))
    L += ['', '| Report | Calibration | Model | Result: model | report | Destroyed: model | report | Fight: model | report | Loss |',
          '| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |']
    for r in rows:
        L.append('| %s | %s | %s | %s | %s | %.0f%% | %.0f%% | %s s | %s s | %.2f |' % (
            r['report'], r['calibration'], r['model'], 'won' if r['won'][0] else 'lost', 'won' if r['won'][1] else 'lost',
            r['destroyed'][0] * 100, r['destroyed'][1] * 100, r['end_s'][0], r['end_s'][1] or '?', r['loss']))
    return L


def predict_new(data, out_dir, log=print):
    """`python nsa.py predict`: the reports the calibration hasn't seen, as it expects them."""
    cal = data.calibration
    if not cal:
        log('No data/calibration.json: run calibrate first.'); return []
    stamp_setups(data, State(data), log)
    new = [r['name'] for _, r in used_reports(data) if r['name'] not in cal.get('reports', {})]
    if not new:
        log('Every fight report used for calibration is in the calibration of %s: nothing new to predict '
            '(out/predictions.md has the score so far).' % cal['fitted'])
        return []
    return predict(data, cal, new, out_dir, log)
