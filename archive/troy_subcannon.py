#!/usr/bin/env python3
"""Give Troy (every hull "Troy" in data/ships.json) its real Missile Subcannon, once.

Run it from the nsa_planner folder:  python3 archive/troy_subcannon.py   (or give another ships.json as the argument)
Missile Subcannon: a guaranteed subweapon strike of 70,000 + 5,090 per ship level missile damage after every 20 missile
attacks of the ship (until now modelled as 5% more missile hits); Enhance Missile Subcannon skill: every 9 attacks.
The old file is kept as ships.json.bak. Then run "python3 nsa.py calibrate": Troy's damage factor (4.0) comes down."""
import sys, os, json, shutil, collections
OD = collections.OrderedDict


def main():
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # the project folder, one up from archive/
    sys.path.insert(0, here)
    from nsalib.data import write_json
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, 'data', 'ships.json')
    doc = json.load(open(path, encoding='utf-8'), object_pairs_hook=OD)
    done = []
    for r in doc['ships']:
        if r.get('hull') != 'Troy':
            continue
        sk = (r.get('skills') or {}).get('Missile Subcannon')
        if sk is None or 'strike.mis' in sk:
            continue
        r['skills']['Missile Subcannon'] = OD([('strike.mis', 70000), ('strike_per_level.mis', 5090), ('strike_every.mis', 20),
            ('_note', 'guaranteed subweapon strike of 70,000 + 5,090 per ship level missile damage after every 20 missile '
                      'attacks of the ship (all missile slots counted together); damage bonuses count, attack bonuses not')])
        e = (r.get('enhancements') or {}).get('Enhance Missile Subcannon skill')
        if e is not None:
            r['enhancements']['Enhance Missile Subcannon skill'] = OD(
                [('enabled', e.get('enabled', False)), ('skill', 'Missile Subcannon'), ('strike_every.mis', 9)] +
                [(k, v) for k, v in e.items() if k == 'since'] +
                [('_note', 'a strike every 9 missile attacks instead of 20')])
        done.append(r['name'])
    if not done:
        sys.exit('%s: no Troy without the new Missile Subcannon: nothing to do.' % path)
    shutil.copy(path, path + '.bak')
    write_json(path, doc)
    print('%s: Missile Subcannon updated for %s (the old file is ships.json.bak).' % (path, ', '.join(done)))
    print('Now run "python3 nsa.py calibrate", then optimize.')


if __name__ == '__main__':
    main()
