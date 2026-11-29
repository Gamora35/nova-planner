"""Ship names that tell copies of one hull apart by their level: "Ophion Lv42" and "Ophion Lv43", "Lam Lv30 #1" and
"Lam Lv30 #2" when two share a level; a hull you hold one of keeps the hull's name. sync() renames the ships whose
level moved on, in every file that names ships: data/ships.json, items.json, readouts.json, the fight reports' setups,
calibration.json's ship factors, and out/'s plan, plan moves, upgrades and computer plan files (what apply-plan,
apply-upgrades and apply-computers read). Hull names (ships.json "hull", computers.json, research.json,
out/ship_ranks.json) stay."""
import glob, json, os, re

from .data import read_json, write_json

SUFFIX = re.compile(r' #(\d+)$')


def level_names(rows):
    """{old name: new name} for the ships of ships.json rows whose name doesn't match the rule. Destroyed ones keep
    theirs (old fight reports go by it). Copies sharing a level keep their order: a name's #k first, then the hull's
    plain name, then the name."""
    live = {}
    for r in rows:
        if not r.get('destroyed'):
            live.setdefault(r.get('hull') or r['name'], []).append(r)
    taken = {r['name'] for r in rows if r.get('destroyed')}
    out = {}
    for hull, rs in live.items():
        if len(rs) == 1:
            want = {rs[0]['name']: hull}
        else:
            want = {}
            by = {}
            for r in rs:
                by.setdefault(int(r.get('level', 1)), []).append(r)
            for lv, grp in by.items():
                def key(r):
                    m = SUFFIX.search(r['name'])
                    return (int(m.group(1)) if m else 0 if r['name'] == hull else 99, r['name'])
                grp.sort(key=key)
                for k, r in enumerate(grp, 1):
                    want[r['name']] = '%s Lv%d%s' % (hull, lv, ' #%d' % k if len(grp) > 1 else '')
        for a, b in want.items():
            if b in taken:
                b += ' (live)'
            if a != b:
                out[a] = b
    return out


def _keys(d, m):
    return {m.get(k, k): v for k, v in d.items()}


def rename(data_dir, out_dir, m):
    """Apply {old: new} to every file that names ships; returns the files changed."""
    if not m:
        return []
    done = []
    def edit(path, fn, raw=False):
        if not os.path.exists(path):
            return
        doc = read_json(path)
        before = json.dumps(doc, sort_keys=True)
        fn(doc)
        if json.dumps(doc, sort_keys=True) != before:
            if raw:
                with open(path, 'w', encoding='utf-8') as f:
                    json.dump(doc, f)
            else:
                write_json(path, doc)
            done.append(path)
    def ships(doc):
        for r in doc.get('ships', []):
            r.setdefault('hull', r['name'])
            r['name'] = m.get(r['name'], r['name'])
    def items(doc):
        doc['ships'] = _keys(doc.get('ships', {}), m)
    def readouts(doc):
        for r in doc.get('readouts', []):
            r['ship'] = m.get(r.get('ship'), r.get('ship'))
    def fight(doc):
        for k, v in list((doc.get('setup') or {}).items()):
            if isinstance(v, dict):
                doc['setup'][k] = _keys(v, m)
    def plan(doc):
        for k in ('level', 'place'):
            if k in doc:
                doc[k] = _keys(doc[k], m)
        if 'loc' in doc:
            doc['loc'] = {u: m.get(l, l) for u, l in doc['loc'].items()}
    def upgrades(doc):
        for L in doc.get('lines', []):
            for k in ('ship', 'src'):           # src: the ship a fit took its item off
                if L.get(k) in m:
                    L[k] = m[L[k]]
    def moves(doc):
        for h in doc.get('hulls', []):
            h['ship'] = m.get(h['ship'], h['ship'])
        for x in doc.get('items', []):          # a ship, 'spare' or 'make'
            x['from'], x['to'] = m.get(x['from'], x['from']), m.get(x['to'], x['to'])
    def computers(doc):
        for L in doc.get('lines', []):
            L['ship'] = m.get(L.get('ship'), L.get('ship'))
            if L.get('destroy'):
                L['destroy'] = [m.get(n, n) for n in L['destroy']]
    def calibration(doc):
        if doc.get('ship_factors'):
            doc['ship_factors'] = _keys(doc['ship_factors'], m)
    edit(os.path.join(data_dir, 'ships.json'), ships)
    edit(os.path.join(data_dir, 'items.json'), items)
    edit(os.path.join(data_dir, 'readouts.json'), readouts)
    edit(os.path.join(data_dir, 'calibration.json'), calibration)
    for p in sorted(glob.glob(os.path.join(data_dir, 'fights', '*.json'))):
        edit(p, fight)
    edit(os.path.join(out_dir, 'plan.json'), plan, raw=True)
    edit(os.path.join(out_dir, 'plan_ships.json'), ships)
    edit(os.path.join(out_dir, 'plan_items.json'), items)
    edit(os.path.join(out_dir, 'plan_moves.json'), moves)
    edit(os.path.join(out_dir, 'upgrades.json'), upgrades)
    edit(os.path.join(out_dir, 'computer_plan.json'), computers)
    return done


def sync(data_dir, out_dir, log=print):
    """Rename the ships whose names no longer match their levels; returns {old: new}."""
    m = level_names(read_json(os.path.join(data_dir, 'ships.json'))['ships'])
    if m:
        rename(data_dir, out_dir, m)
        log('Renamed to match their levels: ' + ', '.join('%s → %s' % kv for kv in sorted(m.items())))
    return m
