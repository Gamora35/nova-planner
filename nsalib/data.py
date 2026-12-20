"""Loading, validating and writing the planner's data files (data/*.json).

Every value the game shows on a ship's screen is computed from these files with the game's own rules (settings.json,
"stats"): hulls grow in a straight line from level 1, components count at their shown whole-number values, and the
percentages of research, class, hull research, enhancements and breakthroughs add up into one multiplier per stat.
"""
import copy, json, os, re, glob, math

SECTIONS = ('Engine', 'Wafer', 'Weapons', 'Armor', 'Units')
SIZES = ('L', 'M', 'S', 'W')           # W: a wafer (every legendary hull has one wafer slot)
ROWS = ('Front', 'Main', 'Rear', 'Flagship')
CLASSES = ('FF', 'DD', 'CL', 'BB', 'DN')
GUN_TYPE = {'GRG': 'beam', 'PL': 'beam', 'GC': 'kin', 'CG': 'kin', 'PM': 'mis', 'AM': 'mis'}
GUNS = ('beam', 'kin', 'mis')
ITEM_STATS = ('atk', 'cd', 'acu', 'sp', 'hp', 'shd', 'armor', 'wr', 'evd')


FIRST_STEP = 1e-3      # fleet_first: each fleet weighs this much of the one above it
SHIFT_TOL = 1e-4       # fleet_first: a fleet changing by less than 0.01% (the shared fight shifting) doesn't count


class DataError(Exception):
    pass


def fleet_first(settings):
    """settings.json fleet_first (on unless false): Fleet 1 strongest first, then the other fleets in order."""
    return settings.get('fleet_first', True)


def own_strength(settings):
    """With fleet_first, each fleet valued by its own strength (settings.json fleet_strength "own", the default): its
    damage with the other fleets as data/ has them, so a change in one fleet counts for that fleet alone (model.Evaluator)."""
    return fleet_first(settings) and settings.get('fleet_strength', 'own') == 'own'


def fleet_weights(settings, fleets):
    """{fleet: weight} for a change's gains (each fleet's as a share of its value now). With fleet_first each lower
    fleet weighs FIRST_STEP of the one above (1, 0.001, ...), so it only counts between changes that leave the fleets
    above it as they are; otherwise settings.json fleet_weights."""
    if fleet_first(settings):
        return {f: FIRST_STEP ** (f - 1) for f in fleets}
    return {f: float(settings['fleet_weights'][str(f)]) for f in fleets}


def weights_text(settings, fleets):
    """How fleet_weights() weighs the fleets, for the reports' headers."""
    if fleet_first(settings):
        return 'Fleet 1 first (settings.json fleet_first: a lower fleet only counts where the fleets above it stay as they are)'
    return 'settings.json fleet_weights (%s)' % ', '.join('F%d %g' % (f, float(settings['fleet_weights'][str(f)])) for f in sorted(fleets))


def top_change(before, after, base, tol=SHIFT_TOL):
    """fleet_first's verdict on a change: (the highest-ranked fleet whose value moves by tol or more of its base,
    that move as a share of the base), or (None, 0.0) if none does."""
    for f in sorted(before):
        d = (after[f] - before[f]) / base[f]
        if abs(d) >= tol:
            return f, d
    return None, 0.0


def recount(ref, after, base, tol=SHIFT_TOL):
    """fleet_first's reference after a kept change: each fleet's value as last counted. The highest-ranked fleet that
    moved by tol or more from ref, and the fleets below it, count from their new values; the fleets above it keep
    theirs, so their changes too small to count add up until they do (judged against the values of the last change,
    Fleet 1 could lose 0.009% a move, move after move)."""
    top, _ = top_change(ref, after, base, tol)
    return dict(ref) if top is None else {f: after[f] if f >= top else ref[f] for f in ref}


def read_json(path):
    try:
        with open(path, encoding='utf-8') as f:
            return json.load(f)
    except json.JSONDecodeError as e:
        raise DataError('%s: %s' % (os.path.basename(path), e))


def write_text(path, text):
    """Written whole or not at all (a Ctrl+C or a crash midway leaves the old file): a new file renamed over it, with
    the old one's permissions."""
    tmp = '%s.tmp%d' % (path, os.getpid())
    try:
        with open(tmp, 'w', encoding='utf-8') as f:
            f.write(text)
        if os.path.exists(path):
            os.chmod(tmp, os.stat(path).st_mode & 0o7777)
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.remove(tmp)
        raise


def to_json(obj, ind=0, width=118):
    """JSON with small objects and lists of numbers or words on one line, the rest one entry per line."""
    one = json.dumps(obj, ensure_ascii=False)
    if not isinstance(obj, (dict, list)) or len(one) + ind <= width:
        return one
    pad = ' ' * (ind + 1)
    if isinstance(obj, dict):
        parts = ['%s%s: %s' % (pad, json.dumps(k, ensure_ascii=False), to_json(v, ind + 1, width)) for k, v in obj.items()]
        return '{\n' + ',\n'.join(parts) + '\n' + ' ' * ind + '}'
    return '[\n' + ',\n'.join(pad + to_json(v, ind + 1, width) for v in obj) + '\n' + ' ' * ind + ']'


def write_json(path, obj):
    write_text(path, to_json(obj) + '\n')


SPARE_HULLS_NOTE = ('spare_hulls: every hull in no fleet and not destroyed (data/ships.json), to have them in view; '
                    'nsa.py writes it from ships.json each time a command has written data/, nothing reads it.')


def spare_hulls(ships_doc):
    """The hulls of a ships.json document in no fleet and not destroyed, one line each ("Caelum Lv1 #1: legendary DD,
    Lv1, 0/6 enhancements, leadership 54"): legendaries first, then by class (DN to FF), hull, level down."""
    rar = {'legendary': 0, 'epic': 1, 'rare': 2}
    cls = {c: i for i, c in enumerate(('DN', 'BB', 'CL', 'DD', 'FF'))}
    rows = []
    for r in ships_doc.get('ships', []):
        if r.get('fleet') or r.get('destroyed'):
            continue
        enh = [v for v in (r.get('enhancements') or {}).values() if isinstance(v, dict)]
        bits = ['%s %s' % (r.get('rarity') or '?', r.get('class') or '?'), 'Lv%s' % r.get('level')]
        if enh:
            bits.append('%d/%d enhancements' % (sum(1 for v in enh if v.get('enabled')), len(enh)))
        lead = r.get('leadership')
        bits.append('leadership %s' % (format(lead, 'g') if lead is not None else 'unknown'))
        if r.get('industrial'):
            bits.append('industrial')
        key = (rar.get(r.get('rarity'), 9), cls.get(r.get('class'), 9), r.get('hull') or r['name'], -(r.get('level') or 0), r['name'])
        rows.append((key, '%s: %s' % (r['name'], ', '.join(bits))))
    return [t for _, t in sorted(rows)]


def with_spare_hulls(items_doc, ships_doc):
    """items_doc with its spare_hulls list (after the spares) from ships_doc, and the note that says what it is."""
    out = {k: v for k, v in items_doc.items() if k != "spare_hulls"}
    note = out.get('_note', '')
    if SPARE_HULLS_NOTE not in note:
        out['_note'] = (note + ' ' if note else '') + SPARE_HULLS_NOTE
    out['spare_hulls'] = spare_hulls(ships_doc)
    return out


def sync_spare_hulls(folder):
    """Write items.json's spare_hulls list from ships.json again (folder: a data folder), if it changed. True if written."""
    ip, sp = os.path.join(folder, 'items.json'), os.path.join(folder, 'ships.json')
    if not (os.path.exists(ip) and os.path.exists(sp)):
        return False
    inv = read_json(ip)
    new = with_spare_hulls(inv, read_json(sp))
    if to_json(new) == to_json(inv):
        return False
    write_json(ip, new)
    return True


def read_rounds(path):
    """A fight's round log (data/fights/rounds/<report>.txt): [(seconds, side, fleet, damage, absorbed)], side 'us'
    for damage our fleet received and 'them' for damage the opponent's fleet received. Lines starting with # are notes."""
    out = []
    with open(path, encoding='utf-8') as f:
        for k, line in enumerate(f, 1):
            p = line.split('#', 1)[0].split()
            if not p:
                continue
            if len(p) != 6 or p[2] not in ('us', 'them'):
                raise DataError('%s line %d: want "seconds clock us|them fleet damage absorbed"' % (os.path.basename(path), k))
            out.append((float(p[0]), p[2], int(p[3]), float(p[4]), float(p[5])))
    return sorted(out)


def parse_item(text):
    """'Phoebe GRG 15', 'Lupus FC 30 ×2', 'rare medium beam ×3', 'Thylacoleo Reactor' -> (name, level or None, count)."""
    p = text.strip()
    n = 1
    m = re.search(r'\s*(?:×|(?<=[\s\d])[xX])\s*(\d+)\s*$', p)    # an x counts after a space or a digit: not "Phoenix 15"
    if m:
        n = int(m.group(1)); p = p[:m.start()].strip()
    p = re.sub(r'\s*\([^)]*\)\s*$', '', p).strip()
    m = re.match(r'(.*?)\s+(\d+)$', p)
    if m and not p.lower().startswith('rare'):
        return m.group(1).strip(), int(m.group(2)), n
    return p, None, n


def item_label(name, level, count=1):
    s = name if level is None else '%s %d' % (name, level)
    return s + (' ×%d' % count if count > 1 else '')


# ------------------------------------------------------------------------------------------------ item catalog
class ItemType:
    """One item family. Stats at level L: the level-1 value × (1 + growth × (L - 1)), cut to a whole number as the game
    shows it; 'fixed' stats don't change with level; 'shown' replaces the rule where the game shows something else."""
    __slots__ = ('name', 'section', 'size', 'rarity', 'score', 'energy', 'gun', 'max_level', 'growth', 'per_level', 'fixed', 'shown',
                 'blueprint', 'cost_score', 'effects', 'overload', '_cache')

    def stats(self, level):
        key = level if self.growth else None
        st = self._cache.get(key)
        if st is not None:
            return st
        L = level or 1
        st = {k: 0.0 for k in ('atk', 'acu', 'hp', 'shd', 'armor', 'evd')}
        st['cd'] = 1.0; st['sp'] = 0.3; st['res'] = (0.0, 0.0, 0.0)
        raw = dict(self.fixed)
        for k, v in self.per_level.items():
            f = 1 + self.growth * (L - 1)
            raw[k] = [math.floor(x * f + 1e-4) for x in v] if isinstance(v, list) else math.floor(v * f + 1e-4)
        raw.update(self.shown.get(str(L), {}) if level else {})
        for k, v in raw.items():
            if k == 'wr':
                st['res'] = tuple(float(x) for x in v) if isinstance(v, list) else (float(v),) * 3
            else:
                st[k] = float(v)
        self._cache[key] = st
        return st


SCORE_BY_RARITY = {'epic': 80, 'legendary': 100}


def load_catalog(path, growth):
    cat = {}
    for n, r in read_json(path).items():
        if n.startswith('_'):
            continue
        t = ItemType()
        t.name, t.section, t.size, t.rarity = n, r['section'], r['size'], r['rarity']
        if t.section not in SECTIONS or t.size not in SIZES:
            raise DataError('item_catalog.json: %s has section %r size %r' % (n, t.section, t.size))
        t.energy = float(r.get('energy', 0))
        t.score = r.get('score', SCORE_BY_RARITY.get(t.rarity))      # higher is better; rares and reactors have none
        t.cost_score = r.get('cost_score', t.score)                   # the score whose level-up costs it pays
        t.per_level = r.get('per_level', {})
        t.fixed = r.get('fixed', {})
        t.shown = r.get('shown', {})
        t.growth = r.get('growth', growth.get(t.rarity, 0.0)) if t.per_level else 0.0   # an entry's own growth first
        t.max_level = r.get('max_level', 30) if t.rarity not in ('rare', 'reactor', 'wafer') else None
        t.effects = {k: float(v) for k, v in r.get('effects', {}).items()}     # a wafer's fight effects, in the skills' terms
        t.overload = {k: float(v) for k, v in r.get('overload', {}).items()}   # and its System Overload Impact
        t.blueprint = bool(r.get('blueprint'))                     # one you can make any number of (no levels)
        if t.blueprint and t.per_level:
            raise DataError('item_catalog.json: %s is a blueprint item, so it has no levels: put its stats under fixed' % n)
        t._cache = {}
        if t.section == 'Weapons':
            t.gun = r.get('gun') or ('beam' if ('beam' in n or 'laser' in n) else 'mis' if 'missile' in n else 'kin'
                                      if n.startswith('rare') else GUN_TYPE.get(n.split()[-1]))
        else:
            t.gun = None
        cat[n] = t
    return cat


class Item:
    __slots__ = ('uid', 'type', 'level')

    def __init__(self, uid, itype, level):
        self.uid, self.type, self.level = uid, itype, level

    @property
    def name(self):
        return self.type.name

    @property
    def key(self):
        return (self.type.section, self.type.size)

    @property
    def energy(self):
        return self.type.energy

    @property
    def rare(self):
        return self.type.rarity == 'rare'

    def stats(self):
        return self.type.stats(self.level)

    def label(self):
        return item_label(self.type.name, self.level)

    def sig(self):
        return (self.type.name, self.level)


# ------------------------------------------------------------------------------------------------ ships
class Ship:
    def __init__(self, r, stats):
        self.name = r['name']
        self.hull = r.get('hull') or self.name
        self.cls = r['class']
        if self.cls not in CLASSES:
            raise DataError('ships.json: %s has class %r' % (self.name, self.cls))
        self.rarity = r.get('rarity', 'legendary')
        self.industrial = bool(r.get('industrial', False))
        self.level = int(r.get('level', 1))
        lead = r.get('leadership')
        self.leadership = float(lead) if lead is not None else 0.0
        self.slots = parse_slots(r['slots'])
        if self.rarity == 'legendary' and 'Wafer' not in r['slots']:
            self.slots['Wafer']['W'] = 1                 # the wafer slot in the engine section (Nov 20)
        wt = r.get('weapon_types')                       # e.g. ["mis"]: slots that take only these guns
        self.weapon_types = set(wt) if wt else None
        if self.weapon_types and not self.weapon_types <= set(GUNS):
            raise DataError('ships.json: %s weapon_types must be from %s' % (self.name, ', '.join(GUNS)))
        h = r.get('hull_lv1') or {}
        self.hull_lv1 = (float(h.get('hp', 0)), float(h.get('shd', 0)), float(h.get('armor', 0)), float(h.get('wr', 0)))
        share = stats['hull_lv1_share_of_lv60'][self.rarity]
        self.growth = (1 - share) / share / 59.0
        self.chips = {k: float(v) for k, v in (r.get('chips') or {}).items() if not k.startswith('_')}
        bad = [k for k in self.chips if k != 'shd' and k.split('.')[0] not in STAT_KEYS]
        if bad:
            raise DataError('ships.json: %s has chips %s (shd, or a fight stat such as dmg_taken)' % (self.name, ', '.join(bad)))
        # enhancements by name, each {"enabled": true/false, stat: value}; the model uses the sum of the enabled ones.
        # "promotes": NAME replaces that enhancement's values; "skill": NAME replaces values in that skill (skill_rows).
        # Entries without "enabled" count as enabled (older files); an old flat {stat: value} still reads.
        self.enh = {}
        self.skill_enh = {}                     # skill name -> {stat: value} from enabled "Enhance ... skill" entries
        self.enh_unmodelled = []                # enabled entries the model can't use (a note only)
        vals, promoted = {}, {}
        for nm, v in (r.get('enhancements') or {}).items():
            if nm.startswith('_'):
                continue
            if not isinstance(v, dict):
                vals[nm] = {nm: float(v)}; continue
            if not v.get('enabled', True):
                continue
            st = {k: float(x) for k, x in v.items() if not k.startswith('_') and k not in ('enabled', 'promotes', 'skill', 'since')}
            if v.get('skill'):
                self.skill_enh.setdefault(v['skill'], {}).update(st)
            elif v.get('promotes'):
                promoted[v['promotes']] = st
            elif st:
                vals[nm] = st
            else:
                self.enh_unmodelled.append(nm)
        for base_name, st in promoted.items():
            vals[base_name] = st                # the promoted value replaces the first one
        for st in vals.values():
            for k, x in st.items():
                self.enh[k] = self.enh.get(k, 0.0) + x
        self.adjust = {k: float(v) for k, v in (r.get('adjust') or {}).items() if not k.startswith('_')}
        b = r.get('base')
        self.base = {k: float(v) for k, v in b.items() if not k.startswith('_')} if b else None
        self.destroyed = bool(r.get('destroyed'))  # destroyed in the game: kept only so old fight reports can still be simulated
        self.usable = bool(self.base) and self.hull_lv1[0] > 0 and lead is not None
        self.ready = self.usable and not self.destroyed
        f = None if self.destroyed else r.get('fleet')
        self.start_fleet = int(f) if f else None
        self.start_pos = normalize_pos(r.get('position', '')) if f else None
        self.check = r.get('check', '')
        self.raw = r

    def hull_stats(self, level=None):
        """Primary HP, shield, armor and resistance of the hull at a level (the hull screen's values)."""
        L = self.level if level is None else level
        g = 1 + self.growth * (L - 1)
        return tuple(x * g for x in self.hull_lv1)


def parse_slots(spec):
    """{"Engine": "1M", "Weapons": "2L 2M 1S", ...} -> {section: {size: count}}."""
    out = {s: {z: 0 for z in SIZES} for s in SECTIONS}
    for sec, txt in spec.items():
        if sec not in out:
            raise DataError('unknown slot section %r' % sec)
        for n, z in re.findall(r'(\d*)([LMSW])', txt):
            out[sec][z] += int(n) if n else 1
    return out


def normalize_pos(p):
    p = (p or '').strip()
    if not p:
        return None
    if p.lower().startswith('flag'):
        return 'Flagship'
    m = re.match(r'(Front|Main|Rear)\s*(\d*)$', p, re.I)
    if not m:
        raise DataError('position %r: use Front N, Main N, Rear N or Flagship' % p)
    return '%s %d' % (m.group(1).capitalize(), int(m.group(2) or 1))


def pos_row(p):
    return 'Flagship' if p == 'Flagship' else p.split()[0]


def pos_index(p):
    return 1 if p == 'Flagship' else int(p.split()[1])


# ------------------------------------------------------------------------------------------------ effects
STAT_KEYS = {'attack', 'damage', 'final_damage', 'acu', 'evd', 'evd_pct', 'hp_pct', 'shd_pct', 'armor_pct', 'res_pct', 'armor_pen',
             'res_pen', 'shield_pen', 'dmg_taken', 'dmg_taken_hp', 'dmg_taken_shd', 'dmg_taken_from', 'volley', 'extra_hits', 'mega_cannon',
             'damage_vs', 'damage_to_shield', 'damage_hp_shielded', 'strike', 'strike_per_level', 'strike_every', 'evd_pct_per_level',
             'no_attack', 'armor_per_res', 'true_dmg'}


class Effect:
    __slots__ = ('owner_kind', 'owner', 'kind', 'conds', 'flagship', 'target', 'stat', 'value', 'screen', 'note')


def skill_rows(ship):
    """A ship's skills and flagship skill from ships.json as effect rows (owner ship:NAME)."""
    rows = []
    for key, flag in (('skills', False), ('flagship_skill', True)):
        for name, entry in (ship.raw.get(key) or {}).items():
            if name.startswith('_') or not isinstance(entry, dict):
                continue
            cond = entry.get('condition', '')
            if flag:
                cond = 'flagship' + (',' + cond if cond else '')
            note = name + (': ' + entry['_note'] if entry.get('_note') else '')
            entry = dict(entry, **ship.skill_enh.get(name, {}))          # enabled "Enhance <skill>" entries
            for k, v in entry.items():
                if k in ('target', 'condition') or k.startswith('_'):
                    continue
                rows.append({'owner': 'ship:' + ship.name, 'kind': 'flagship' if flag else 'skill', 'condition': cond,
                             'target': entry.get('target', 'self'), 'stat': k, 'value': v, 'note': note,
                             '_src': 'ships.json, %s, %s %r' % (ship.name, key, name)})
    return rows


def parse_effects(rows, ship_names):
    out = []
    for i, r in enumerate(rows, 1):
        where = r.get('_src') or 'effects.json entry %d (%s)' % (i, r.get('note', ''))
        e = Effect()
        ow = r['owner']
        if ow == 'all':
            e.owner_kind, e.owner = 'all', None
        elif ow.startswith('fleet:'):
            e.owner_kind, e.owner = 'fleet', int(ow[6:])
        elif ow.startswith('ship:'):
            e.owner_kind, e.owner = 'ship', ow[5:]
            if e.owner not in ship_names:
                raise DataError('%s: unknown ship %r' % (where, e.owner))
        else:
            raise DataError('%s: owner must be all, fleet:N or ship:NAME' % where)
        e.kind = r.get('kind', '')
        e.flagship = False
        e.conds = []
        for c in [x.strip() for x in r.get('condition', '').split(',') if x.strip()]:
            if c == 'flagship':
                e.flagship = True
            elif c == 'shield_up':
                e.conds.append(('shield',))
            elif c.startswith('has:'):
                e.conds.append(('has', c[4:]))
            elif c.startswith('count:') or c.startswith('ships'):
                m = re.match(r'(?:count:(\w+)|ships)\s*(==|>=|<=|>|<)\s*(\d+)$', c)
                if not m:
                    raise DataError('%s: bad condition %r' % (where, c))
                e.conds.append(('count', m.group(1) or '*', m.group(2), int(m.group(3))))
            elif c.startswith('time'):                         # seconds since the fight began: time<12
                m = re.match(r'time\s*(<|>=)\s*(\d+(?:\.\d+)?)$', c)
                if not m:
                    raise DataError('%s: bad condition %r (time<N or time>=N)' % (where, c))
                e.conds.append(('time', m.group(1), float(m.group(2))))
            else:
                raise DataError('%s: unknown condition %r' % (where, c))
        e.target = r['target']
        if r['stat'].split('.')[0] not in STAT_KEYS:
            raise DataError('%s: unknown stat %r' % (where, r['stat']))
        e.stat = r['stat']
        e.value = float(r['value'])
        e.screen = bool(r.get('screen', False))
        e.note = r.get('note', '')
        out.append(e)
    return out


ADMIRAL_KEYS = {'level', 'max_level', 'condition', 'target', 'per_level', 'by_level', 'times_with'}


def admiral_skill_values(entry, where, extra_stats=()):
    """{stat: value} of an admiral skill (or fleet bonus) from admirals.json at its "level": fixed stats as written,
    "per_level" times the level, "by_level" the level's entry of each list. Level 0: not learned, nothing.
    research.json entries are read the same way (extra_stats: leadership)."""
    for k in entry:
        if not k.startswith('_') and k not in ADMIRAL_KEYS and k.split('.')[0] not in STAT_KEYS and k not in extra_stats:
            raise DataError('%s: unknown key %r' % (where, k))
    lv = entry.get('level')
    if lv is not None:
        lv = int(lv)
        top = entry.get('max_level')
        if lv < 0 or (top is not None and lv > int(top)):
            raise DataError('%s: level %d outside 0..%s' % (where, lv, top if top is not None else 'max'))
        if lv == 0:
            return {}
    elif entry.get('per_level') or entry.get('by_level'):
        raise DataError('%s: per_level and by_level need a "level"' % where)
    out = {k: float(v) for k, v in entry.items() if not k.startswith('_') and k not in ADMIRAL_KEYS}
    for k, v in (entry.get('per_level') or {}).items():
        if not k.startswith('_'):
            out[k] = out.get(k, 0.0) + float(v) * lv
    for k, v in (entry.get('by_level') or {}).items():
        if k.startswith('_'):
            continue
        if not isinstance(v, list) or lv > len(v) or v[lv - 1] is None:
            raise DataError('%s: by_level %s needs a list with the value at level %d (null for levels not known)' % (where, k, lv))
        out[k] = out.get(k, 0.0) + float(v[lv - 1])
    return out


def admiral_rows(admirals):
    """Fleet N's admiral fleet bonus and skills from admirals.json as effect rows (owner fleet:N). "fleet_bonus" is what
    the in-fleet ship screen includes (screen: true); each skill's target is the whole fleet unless it gives one, and
    "times_with": {"ships>=9": 1.5} adds the extra half of every stat while that condition holds ({"ships>=9":
    {"damage": 2}}: of those stats only)."""
    rows = []
    for f, adm in sorted(admirals.items()):
        name = adm.get('admiral', 'Fleet %d' % f)
        parts = [('fleet bonus', adm['fleet_bonus'], True)] if adm.get('fleet_bonus') else []
        parts += [(k, v, False) for k, v in (adm.get('skills') or {}).items() if not k.startswith('_') and isinstance(v, dict)]
        for sk, entry, scr in parts:
            where = 'admirals.json, fleet %d, %s' % (f, sk)
            vals = admiral_skill_values(entry, where)
            cond = entry.get('condition', '')
            lv = entry.get('level')
            note = '%s %s%s' % (name, sk, ' lv %d' % int(lv) if lv is not None else '')
            extra = []
            for c, x in (entry.get('times_with') or {}).items():
                if c.startswith('_'):
                    continue
                per = {k: float(y) for k, y in x.items() if not k.startswith('_')} if isinstance(x, dict) else None
                if per and set(per) - set(vals) and vals:
                    raise DataError('%s: times_with names %s, which the skill doesn\'t have' % (where, ', '.join(sorted(set(per) - set(vals)))))
                extra.append((c, float(x) if per is None else None, per))
            for stat, v in vals.items():
                row = {'owner': 'fleet:%d' % f, 'kind': 'admiral', 'condition': cond, 'target': entry.get('target', 'fleet'),
                       'stat': stat, 'value': v, 'note': note, '_src': where}
                if scr:
                    row['screen'] = True
                rows.append(row)
                for c, k, per in extra:
                    k = k if per is None else per.get(stat)
                    if k is None or k == 1.0:
                        continue
                    rows.append(dict(row, condition=(cond + ',' if cond else '') + c, value=v * (k - 1.0),
                                     note=note + ' (with ' + c + ')', screen=False))
    return rows


# what research.json bonuses can show on the ship screen: multipliers, and flat accuracy, evasion and resistance
SCREEN_STATS = {'hp_pct', 'shd_pct', 'armor_pct', 'res_pct', 'res_pct.kin', 'res_pct.beam', 'res_pct.mis', 'attack',
                'attack.beam', 'attack.kin', 'attack.mis', 'acu', 'evd', 'wr'}

# research.json stat names as the game writes them: name -> (model stat, factor). "%" names take percent (7.5 = +7.5%).
RESEARCH_STATS = {
    'HP %': ('hp_pct', 0.01), 'shield %': ('shd_pct', 0.01), 'armor %': ('armor_pct', 0.01),
    'resistance %': ('res_pct', 0.01), 'laser resistance %': ('res_pct.beam', 0.01),
    'kinetic resistance %': ('res_pct.kin', 0.01), 'missile resistance %': ('res_pct.mis', 0.01),
    'resistance': ('wr', 1), 'attack %': ('attack', 0.01), 'laser attack %': ('attack.beam', 0.01),
    'kinetic attack %': ('attack.kin', 0.01), 'missile attack %': ('attack.mis', 0.01),
    'accuracy': ('acu', 1), 'evasion': ('evd', 1),
    'damage %': ('damage', 0.01), 'laser damage %': ('damage.beam', 0.01), 'kinetic damage %': ('damage.kin', 0.01),
    'missile damage %': ('damage.mis', 0.01), 'final damage %': ('final_damage', 0.01),
    'damage taken %': ('dmg_taken', 0.01), 'HP damage taken %': ('dmg_taken_hp', 0.01),
    'shield damage taken %': ('dmg_taken_shd', 0.01), 'evasion %': ('evd_pct', 0.01),
    'armor penetration %': ('armor_pen', 0.01), 'resistance penetration %': ('res_pen', 0.01),
    'real damage %': ('true_dmg', 0.01), 'true damage %': ('true_dmg', 0.01),
    'leadership': ('leadership', 1),
}
_RESEARCH_LOWER = {k.lower(): v for k, v in RESEARCH_STATS.items()}


def research_stat(key):
    """(model stat, factor) for a research.json stat name ('laser attack %', 'damage vs CL %'); None for a model stat
    written as it is ('attack.beam')."""
    k = ' '.join(key.split()).lower()
    k = re.sub(r'^beam ', 'laser ', k)                     # the game says beam as often as laser
    if k in _RESEARCH_LOWER:
        return _RESEARCH_LOWER[k]
    m = re.match(r'(damage vs|damage taken from) (\w+) %$', k)
    if m and m.group(2).upper() in CLASSES:
        return ('damage_vs.' if m.group(1) == 'damage vs' else 'dmg_taken_from.') + m.group(2).upper(), 0.01
    return None


class Research:
    """data/research.json: every account-wide bonus by its game name, in the parts the game has (SECTIONS); a part may
    hold groups (a research tab, a manual) of entries. An entry gives its stats as the game shows them ("laser attack %":
    7.5 = +7.5%; RESEARCH_STATS), or as model stats ("attack.beam": 0.075). The stats are the entry's total now; "level"
    (and "max_level") is optional, for you; with "per_level" or "by_level" the total follows from the level instead.
    "ships": the hull types it is for (default all), or "applies_to": "class:DD", "rarity:legendary" (a list for
    several), "admirals" for leadership. An entry with only ship-screen stats (SCREEN_STATS) works on the ship screen, the others in a fight like
    effects.json rows ("target" and "condition" as there); "in": "screen" or "fight" says it. "enabled": false switches
    it off. A title: its stats are the unlocked bonus, "equipped bonus" counts while "equipped" is true. Older files
    (lower-case research/talents/manuals, "value") still read."""

    KEYS = ADMIRAL_KEYS | {'applies_to', 'ships', 'in', 'value', 'max', 'enabled', 'equipped', 'equipped bonus',
            'step', 'requires', 'lab_limit'}       # the last three: for research-order only
    # part of the file (lower case) -> (its name, entry kind)
    SECTIONS = {'research': ('Research', 'research'), 'alliance research': ('Alliance research', 'alliance research'),
                'alliance buffs': ('Alliance buffs', 'alliance buff'), 'base buildings': ('Base buildings', 'building'),
                'faction': ('Faction', 'faction'), 'manuals': ('Manuals', 'manual'), 'talents': ('Talents', 'talent'),
                'titles': ('Titles', 'title')}

    @staticmethod
    def _model(entry, where):
        """The entry with game stat names turned into model stats (also inside per_level, by_level, value and
        equipped bonus)."""
        def conv(d, top):
            out = {}
            for k, v in d.items():
                if k.startswith('_') or (top and k in Research.KEYS):
                    out[k] = conv(v, False) if top and k in ('per_level', 'by_level', 'value', 'equipped bonus') and isinstance(v, dict) else v
                    continue
                r = research_stat(k)
                if r is None:
                    if k.split('.')[0] not in STAT_KEYS and k not in SCREEN_STATS and k != 'leadership':
                        raise DataError('%s: unknown stat %r: use one of %s, "damage vs CL %%", "damage taken from BB %%" '
                                        '(the list is in README.md, "research.json")' % (where, k, ', '.join(RESEARCH_STATS)))
                    out[k] = v
                    continue
                stat, f = r
                out[stat] = [None if x is None else x * f for x in v] if isinstance(v, list) else v * f
            return out
        return conv(entry, True)

    @classmethod
    def _is_group(cls, v):
        """A dict of entries (a research tab, a manual) rather than an entry."""
        if not isinstance(v, dict):
            return False
        keys = [k for k in v if not k.startswith('_')]
        return bool(keys) and all(isinstance(v[k], dict) and k not in cls.KEYS for k in keys)

    def __init__(self, doc):
        self.entries = []
        parts = {k.lower(): v for k, v in doc.items() if not k.startswith('_')}
        bad = set(parts) - set(self.SECTIONS)
        if bad:
            raise DataError('research.json: unknown part %s: the parts are %s' % (
                ', '.join(repr(k) for k in sorted(bad)), ', '.join(n for n, _ in self.SECTIONS.values())))
        for sec, (title, kind) in self.SECTIONS.items():
            items = parts.get(sec) or {}
            if not isinstance(items, dict):
                raise DataError('research.json, %s: give its entries as {"name": {...}}' % title)
            loose = {k: v for k, v in items.items() if not k.startswith('_') and not self._is_group(v)}
            groups = [(title, loose)] if loose else []
            groups += [(g, v) for g, v in items.items() if not g.startswith('_') and self._is_group(v)]
            for group, entries in groups:
                for name, entry in entries.items():
                    if name.startswith('_') or not isinstance(entry, dict):
                        continue
                    where = 'research.json, %s, %s' % (group if group == title else title + ', ' + group, name)
                    entry = self._model(entry, where)
                    self._add(kind, group, name, entry, where)
                    if kind == 'title' and entry.get('equipped bonus'):
                        on = dict(entry['equipped bonus'], enabled=bool(entry.get('equipped')) and entry.get('enabled', True) is not False)
                        for k in ('in', 'target', 'condition'):
                            if k in entry and k not in on:
                                on[k] = entry[k]
                        self._add(kind, group, name + ' (equipped)', on, where + ' (equipped bonus)')

    def _add(self, kind, group, name, entry, where):
        core = {k: v for k, v in entry.items()
                if k not in ('applies_to', 'ships', 'in', 'value', 'max', 'enabled', 'equipped', 'equipped bonus',
                             'step', 'requires', 'lab_limit')}
        vals = admiral_skill_values(core, where, extra_stats=('leadership',) + tuple(SCREEN_STATS))
        for k, v in (entry.get('value') or {}).items():
            if not k.startswith('_'):
                vals[k] = vals.get(k, 0.0) + float(v)
        off = entry.get('enabled', True) is False
        on_screen = set(vals) <= SCREEN_STATS | {'leadership'}
        if 'in' not in entry and not on_screen and set(vals) & SCREEN_STATS:
            raise DataError('%s: %s show on the ship screen, %s only in a fight: make two entries' % (
                where, ', '.join(sorted(set(vals) & SCREEN_STATS)), ', '.join(sorted(set(vals) - SCREEN_STATS - {'leadership'}))))
        where_in = entry.get('in') or ('screen' if on_screen else 'fight')
        if where_in not in ('screen', 'fight'):
            raise DataError('%s: "in" must be screen or fight' % where)
        if where_in == 'screen':
            bad = set(vals) - SCREEN_STATS - {'leadership'}
            if bad:
                raise DataError('%s: %s don\'t show on the ship screen: put "in": "fight" (or use %s)' % (
                    where, ', '.join(sorted(bad)), ', '.join(sorted(SCREEN_STATS))))
        to = entry.get('ships') or entry.get('applies_to') or ('admirals' if set(vals) == {'leadership'} else
                                                               name if group.lower() == 'hulls' else 'all')
        to = [to] if isinstance(to, str) else list(to)
        if where_in == 'fight' and to != ['all'] and 'target' not in entry:
            raise DataError('%s: a fight bonus for some ships only: give its "target" as in effects.json' % where)
        self.entries.append({'kind': kind, 'group': group, 'name': name, 'level': entry.get('level'),
                             'max': entry.get('max_level'), 'in': where_in, 'applies_to': to,
                             'values': {} if off else vals, 'given': vals, 'raw': entry, 'off': off})

    def screen(self, hull, cls, rarity=''):
        """Ship-screen bonuses for a hull type: the all-ship ones, its class's, its rarity's and its own."""
        out = {}
        for e in self.entries:
            if e['in'] == 'screen' and set(e['applies_to']) & {'all', hull, 'class:' + cls, 'rarity:' + rarity}:
                for k, v in e['values'].items():
                    if k != 'leadership':
                        out[k] = out.get(k, 0.0) + v
        return out

    def leadership(self):
        return sum(e['values'].get('leadership', 0.0) for e in self.entries)

    def fight_rows(self):
        rows = []
        for e in self.entries:
            if e['in'] != 'fight':
                continue
            for k, v in e['values'].items():
                rows.append({'owner': 'all', 'kind': e['kind'], 'condition': e['raw'].get('condition', ''),
                             'target': e['raw'].get('target', 'all'), 'stat': k, 'value': v,
                             'note': '%s (%s%s)' % (e['name'], e['kind'], ' lv %d' % e['level'] if e['level'] is not None else ''),
                             '_src': 'research.json, %s, %s' % (e['group'], e['name'])})
        return rows


def admirals_at(admirals, levels):
    """A copy of admirals.json's fleets with a fight report's row and skill levels ({fleet: {"row_levels": {...},
    "skills": {name: level}}}); the same dict when nothing differs."""
    out, changed = {}, False
    for f, adm in admirals.items():
        lv = levels.get(str(f)) or levels.get(f)
        if not lv:
            out[f] = adm
            continue
        a = copy.deepcopy(adm)
        if lv.get('row_levels') and lv['row_levels'] != adm.get('row_levels'):
            a['row_levels'] = dict(lv['row_levels']); changed = True
        for sk, l in (lv.get('skills') or {}).items():
            e = sk == 'fleet bonus' and a.get('fleet_bonus') or (a.get('skills') or {}).get(sk)
            if isinstance(e, dict) and e.get('level') is not None and int(e['level']) != int(l):
                e['level'] = int(l); changed = True
        out[f] = a
    return out if changed else admirals


def admiral_levels(admirals):
    """{fleet: {"row_levels": ..., "skills": {name: level}}} now, for a fight report's setup."""
    out = {}
    for f, adm in sorted(admirals.items()):
        sk = {}
        if isinstance(adm.get('fleet_bonus'), dict) and adm['fleet_bonus'].get('level') is not None:
            sk['fleet bonus'] = int(adm['fleet_bonus']['level'])
        for k, v in (adm.get('skills') or {}).items():
            if not k.startswith('_') and isinstance(v, dict) and v.get('level') is not None:
                sk[k] = int(v['level'])
        out[str(f)] = {'row_levels': dict(adm.get('row_levels', {})), 'skills': sk}
    return out


def all_effect_rows(effect_rows, admirals, ships):
    """effects.json's rows, the admirals' skills and the ships' skills, as one list."""
    rows = list(effect_rows) + admiral_rows(admirals)
    for s in ships:
        rows += skill_rows(s)
    return rows


def enabled_names(ship):
    """The ship's enhancements switched on in ships.json."""
    return [k for k, v in (ship.raw.get('enhancements') or {}).items()
            if not k.startswith('_') and isinstance(v, dict) and v.get('enabled', True)]


def with_enhancements(ship, on, stats):
    """A copy of ship with exactly the enhancements named in `on` switched on: for a fight report or readout taken before
    one was switched on."""
    if set(on) == set(enabled_names(ship)):
        return ship
    row = copy.deepcopy(ship.raw)
    for k, v in (row.get('enhancements') or {}).items():
        if isinstance(v, dict) and not k.startswith('_'):
            v['enabled'] = k in on
    return type(ship)(row, stats)


# ------------------------------------------------------------------------------------------------ everything
class Data:
    def __init__(self, folder):
        self.folder = folder
        p = lambda n: os.path.join(folder, n)
        self.settings = read_json(p('settings.json'))
        self.stats = self.settings['stats']
        self.catalog = load_catalog(p('item_catalog.json'), self.stats['item_growth_per_level'])
        self.ships = {}
        for r in read_json(p('ships.json'))['ships']:
            s = Ship(r, self.stats)
            if s.name in self.ships:
                raise DataError('ships.json: %s listed twice' % s.name)
            self.ships[s.name] = s
        for s in self.ships.values():
            have = set((s.raw.get('skills') or {})) | set((s.raw.get('flagship_skill') or {}))
            for sk in s.skill_enh:
                if sk not in have:
                    raise DataError('ships.json, %s: an enabled enhancement changes the skill %r, which it does not have' % (s.name, sk))
        adoc = read_json(p('admirals.json'))
        self.admirals_doc = adoc
        self.admirals = {int(k): v for k, v in adoc['fleets'].items()}
        self.costs = read_json(p('costs.json'))
        rows = list(read_json(p('effects.json'))['effects'])
        rp = p('research.json')
        self.research_path = rp
        self.research = Research(read_json(rp)) if os.path.exists(rp) else None
        self.stats.setdefault('gun_research', {})
        self._hr = {}
        if self.research:
            self.stats['gun_research'] = {}     # weapon research is in research.json (all-ship attack.beam/kin/mis)
            rows += self.research.fight_rows()
        rule = adoc.get('leadership') or {}
        self.leadership_parts = {}
        for f, adm in self.admirals.items():
            if adm.get('level') is None:
                continue
            parts = [('base', float(rule.get('base', 100))), ('admiral level %d x %g' % (int(adm['level']), float(rule.get('per_level', 15))),
                                                              float(rule.get('per_level', 15)) * int(adm['level']))]
            if self.research and self.research.leadership():
                parts.append(('research', self.research.leadership()))
            if rule.get('other'):
                parts.append(('not from research', float(rule['other'])))
            if adm.get('leadership_bonus'):
                parts.append(('other', float(adm['leadership_bonus'])))
            self.leadership_parts[f] = parts
            adm['leadership_cap'] = int(round(sum(v for _, v in parts)))
        for f, adm in self.admirals.items():
            if 'leadership_cap' not in adm:
                raise DataError('admirals.json fleet %d: give the admiral\'s "level" (or a leadership_cap)' % f)
        for f, adm in self.admirals.items():
            if (adm.get('skills') or adm.get('fleet_bonus')) and any(r.get('owner') == 'fleet:%d' % f for r in rows):
                raise DataError('fleet %d: its admiral\'s skills are in admirals.json and effects.json (owner fleet:%d) both: '
                                'keep one (archive/migrate_admirals.py moves them to admirals.json)' % (f, f))
        self.effect_rows = rows                 # effects.json alone (calibrate rebuilds the rest per fight report)
        self.effects = parse_effects(all_effect_rows(rows, self.admirals, self.ships.values()), set(self.ships))
        self.items = []
        self.start_loc = {}
        uid = 0
        inv = read_json(p('items.json'))
        for loc, lst in list(inv.get('ships', {}).items()) + [('spare', inv.get('spare', []))]:
            if loc != 'spare' and loc not in self.ships:
                raise DataError('items.json: unknown ship %r' % loc)
            if loc != 'spare' and self.ships[loc].destroyed and lst:
                raise DataError('items.json: %s is destroyed but still has items: move them to spare' % loc)
            for txt in lst:
                n, lv, cnt = parse_item(txt)
                if n not in self.catalog:
                    raise DataError('items.json (%s): %r is not in item_catalog.json' % (loc, txt))
                t = self.catalog[n]
                if t.growth and lv is None:
                    raise DataError('items.json (%s): %r needs a level' % (loc, txt))
                for _ in range(cnt):
                    self.items.append(Item(uid, t, lv if t.growth else None))
                    self.start_loc[uid] = loc
                    uid += 1
        self.n_real = uid
        self.virtual = set()                    # copies of blueprint items, made only if a plan fits them
        self._add_blueprint_copies()
        rp = p('readouts.json')
        self.readouts = read_json(rp).get('readouts', []) if os.path.exists(rp) else []
        self.fight_files = sorted(glob.glob(p('fights/*.json')))
        self.fights = [read_json(fp) for fp in self.fight_files]
        self.rounds = {}                        # report name -> its round log, where data/fights/rounds/ has one
        self.loadouts = {}                      # report name -> the opponent's fleets, where data/fights/loadouts/ has them
        for fp, rep in zip(self.fight_files, self.fights):
            stem = os.path.splitext(os.path.basename(fp))[0]
            rp_ = os.path.join(folder, 'fights', 'rounds', stem + '.txt')
            if os.path.exists(rp_):
                self.rounds[rep.get('name', '')] = read_rounds(rp_)
            lp = os.path.join(folder, 'fights', 'loadouts', stem + '.json')
            if os.path.exists(lp):
                self.loadouts[rep.get('name', '')] = read_json(lp)
        cp = p('calibration.json')
        self.calibration = read_json(cp) if os.path.exists(cp) else None
        self.mtime = max(os.path.getmtime(x) for x in glob.glob(p('*')) if os.path.isfile(x))

    def _add_blueprint_copies(self):
        """Copies of each blueprint item in the spares, as many as the rares of its slot type you hold now plus
        blueprint_copies (settings.json), at most the slots of that type on the ready hulls: so the search can fit one
        wherever it is the best item, and plan.md says how many to make."""
        extra = int(self.settings.get('blueprint_copies', 6))
        slots, rares, real = {}, {}, {}
        for s in self.ships.values():
            if s.ready:
                for sec in SECTIONS:
                    for z in SIZES:
                        slots[(sec, z)] = slots.get((sec, z), 0) + s.slots[sec][z]
        for it in self.items:
            if it.type.rarity == 'rare':
                rares[it.key] = rares.get(it.key, 0) + 1
            if it.type.blueprint and self.start_loc[it.uid] == 'spare':
                real[it.type.name] = real.get(it.type.name, 0) + 1
        self.blueprint_copies = {}
        for t in self.catalog.values():
            if not t.blueprint:
                continue
            key = (t.section, t.size)
            n = max(0, min(slots.get(key, 0), rares.get(key, 0) + extra) - real.get(t.name, 0))
            self.blueprint_copies[t.name] = n + real.get(t.name, 0)
            for _ in range(n):
                uid = len(self.items)
                self.items.append(Item(uid, t, None))
                self.start_loc[uid] = 'spare'
                self.virtual.add(uid)

    def gun_ok(self, ship, itype):
        """False for a weapon the ship's slots don't take (weapon_types in ships.json)."""
        s = self.ships[ship] if isinstance(ship, str) else ship
        return itype.section != 'Weapons' or not s.weapon_types or itype.gun in s.weapon_types

    def item_cost(self, itype, level):
        """[Fluid, Hyperfluid] for one level up from `level`, by the item's cost_score (its score unless the catalog says
        otherwise): that score's own table where costs.json has one for that size (item_by_score), otherwise the size's
        table times the score's factor (item_score_factor, 1 if not listed).
        None where the table has no entry."""
        own = self.costs.get('item_by_score', {}).get(str(itype.cost_score), {}).get(itype.size)
        if own is not None:
            c = own.get(str(level))
            return [int(x) for x in c] if c else None
        c = self.costs['item'][itype.size].get(str(level))
        if not c:
            return None
        k = float(self.costs.get('item_score_factor', {}).get(str(itype.cost_score), 1.0))
        return [int(round(x * k)) for x in c]

    def set_research(self, doc):
        """Another research.json in place of the file's (research-order tries levels on a copy)."""
        self.research = Research(doc)
        self._hr = {}
        self.effect_rows = [r for r in self.effect_rows if not str(r.get('_src', '')).startswith('research.json')]
        self.effect_rows += self.research.fight_rows()
        self.effects = parse_effects(all_effect_rows(self.effect_rows, self.admirals, self.ships.values()), set(self.ships))

    def hull_research(self, ship):
        """Ship-screen research bonuses of a hull: research.json's all-ship, class and hull entries (settings.json
        stats.hull_research in older data folders)."""
        if not self.research:
            return self.stats.get('hull_research', {}).get(ship.hull, {})
        key = (ship.hull, ship.cls, ship.rarity)
        if key not in self._hr:
            self._hr[key] = self.research.screen(ship.hull, ship.cls, ship.rarity)
        return self._hr[key]

    # admiral slot rules
    def slot_classes(self, fleet, pos):
        row = pos_row(pos)
        lst = self.admirals[fleet]['slots'].get(row, [])
        i = pos_index(pos)
        if i < 1 or i > len(lst):
            return None
        return lst[i - 1]

    def class_ok(self, fleet, pos, cls):
        a = self.slot_classes(fleet, pos)
        return a is not None and (a == 'any' or cls in a.split('/'))

    def positions(self, fleet):
        out = []
        for row in ROWS:
            for i in range(len(self.admirals[fleet]['slots'].get(row, []))):
                out.append('Flagship' if row == 'Flagship' else '%s %d' % (row, i + 1))
        return out

    def leadership_cap(self, fleet):
        return self.admirals[fleet]['leadership_cap']
