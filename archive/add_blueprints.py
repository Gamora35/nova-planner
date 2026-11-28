#!/usr/bin/env python3
"""Add the 17 rare items you can make from blueprints to data/item_catalog.json, once.

Run it from the nsa_planner folder:  python3 archive/add_blueprints.py   (or give another data folder as the argument)
- each gets "blueprint": true: the planner may fit any number of them (they have no levels), and plan.md lists the
  copies to make under "Blueprint items to make";
- energy (from you, Nov 4): weapons L/M/S 40/24/8, armor 30/18/6, units L 25; the other rares of those slot types get
  the same (they had my estimates 32/19 for armor and 27 for large units);
- rare medium missile: attack 1190 instead of 1610 (Byagoona's readout shows 849 DPS; with 1610 the model had 964);
- settings.json gets "blueprint_copies": 6 (how many copies beyond the rares of that slot type you hold the planner
  may place; plan.md says when it used them all).
- ships.json: Byagoona's check note about its DPS goes (the missile fixes it).
The old files are kept as *.bak. Running it again changes nothing."""
import sys, os, json, shutil, collections

OD = collections.OrderedDict
W = lambda gun, atk, cd, acu: {'gun': gun, 'fixed': OD([('atk', atk), ('cd', cd), ('acu', acu), ('sp', 0.15)])}
ENERGY = {('Weapons', 'L'): -40, ('Weapons', 'M'): -24, ('Weapons', 'S'): -8, ('Armor', 'L'): -30, ('Armor', 'M'): -18,
          ('Armor', 'S'): -6, ('Units', 'L'): -25}
OLD_ESTIMATE = {('Armor', 'L'): -32, ('Armor', 'M'): -19, ('Units', 'L'): -27}
BLUEPRINTS = [
    ('Caiman SG', 'Units', 'L', None, {'fixed': {'shd': 6940}}),
    ('Albatross NA', 'Armor', 'L', None, {'fixed': OD([('hp', 6040), ('wr', 38)])}),
    ('Metalegoceras NA', 'Armor', 'L', None, {'fixed': OD([('hp', 6040), ('armor', 81)])}),
    ('Sturgeon CG', 'Weapons', 'L', None, W('kin', 882, 2, 2880)),
    ('Storm Bat PE', 'Engine', 'L', 230, {'fixed': OD([('hp', 7250), ('evd', 2900)])}),
    ('Hedgehog NA', 'Armor', 'M', None, {'fixed': OD([('hp', 3480), ('wr', 22)])}),
    ('Slug NA', 'Armor', 'M', None, {'fixed': OD([('hp', 3480), ('armor', 46)])}),
    ('Sunbird PM', 'Weapons', 'M', None, W('mis', 1190, 6, 3800)),
    ('Unicorn PL', 'Weapons', 'M', None, W('beam', 465, 4, 7130)),
    ('Titmouse CG', 'Weapons', 'M', None, W('kin', 529, 2, 2700)),
    ('Iron Hedgehog PE', 'Engine', 'M', 160, {'fixed': OD([('hp', 4350), ('evd', 2780)])}),
    ('Rhinoceros NA', 'Armor', 'S', None, {'fixed': OD([('hp', 1110), ('wr', 7)])}),
    ('Hornbeam NA', 'Armor', 'S', None, {'fixed': OD([('hp', 1110), ('armor', 14)])}),
    ('Pangolin PM', 'Weapons', 'S', None, W('mis', 397, 6, 3690)),
    ('Evil Spirit PL', 'Weapons', 'S', None, W('beam', 155, 4, 6910)),
    ('Serval CG', 'Weapons', 'S', None, W('kin', 176, 2, 2530)),
    ('Flame Bird PE', 'Engine', 'S', 125, {'fixed': OD([('hp', 1450), ('evd', 2660)])}),
]
NOTE_ADD = (' blueprint: true marks a rare you can make any number of (the 17 from the blueprint list); the planner fits '
            'them where they are the best item and plan.md lists the copies to make.')


def main():
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # the project folder, one up from archive/
    sys.path.insert(0, here)
    from nsalib.data import write_json
    folder = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, 'data')
    cp, sp = os.path.join(folder, 'item_catalog.json'), os.path.join(folder, 'settings.json')
    cat = json.load(open(cp, encoding='utf-8'), object_pairs_hook=OD)
    added, changed = [], []
    for name, sec, size, energy, rest in BLUEPRINTS:
        e = OD([('section', sec), ('size', size), ('rarity', 'rare'), ('blueprint', True),
                ('energy', energy if energy is not None else ENERGY[(sec, size)])])
        e.update(rest)
        if name not in cat:
            added.append(name)
        elif json.dumps(cat[name], sort_keys=True) != json.dumps(e, sort_keys=True):
            changed.append(name)
        else:
            continue
        cat[name] = e
    for name, e in cat.items():
        if name.startswith('_') or e.get('rarity') != 'rare' or e.get('blueprint'):
            continue
        key = (e.get('section'), e.get('size'))
        if key in OLD_ESTIMATE and e.get('energy') == OLD_ESTIMATE[key]:
            e['energy'] = ENERGY[key]
            changed.append('%s (energy %d → %d)' % (name, OLD_ESTIMATE[key], ENERGY[key]))
    mm = cat.get('rare medium missile')
    if mm and mm.get('fixed', {}).get('atk') == 1610:
        mm['fixed']['atk'] = 1190
        changed.append('rare medium missile (attack 1610 → 1190)')
    if '_note' in cat and 'blueprint: true' not in cat['_note']:
        cat['_note'] += NOTE_ADD
    if added or changed:
        keys = sorted(k for k in cat if not k.startswith('_'))
        out = OD((k, v) for k, v in cat.items() if k.startswith('_'))
        out.update((k, cat[k]) for k in keys)
        shutil.copy(cp, cp + '.bak')
        write_json(cp, out)
    st = json.load(open(sp, encoding='utf-8'), object_pairs_hook=OD)
    if 'blueprint_copies' not in st:
        out = OD()
        for k, v in st.items():
            out[k] = v
            if k == 'rares_last':
                out['blueprint_copies'] = 6
        out.setdefault('blueprint_copies', 6)
        shutil.copy(sp, sp + '.bak')
        write_json(sp, out)
        print('settings.json: blueprint_copies 6 added.')
    hp = os.path.join(folder, 'ships.json')
    doc = json.load(open(hp, encoding='utf-8'), object_pairs_hook=OD)
    for r in doc['ships']:
        if r.get('name') == 'Byagoona' and str(r.get('check', '')).startswith('DPS 964 against 849'):
            del r['check']
            shutil.copy(hp, hp + '.bak')
            write_json(hp, doc)
            print('ships.json: Byagoona\'s check note removed (its DPS now matches the readout).')
            break
    if added:
        print('item_catalog.json: added %d blueprint items: %s.' % (len(added), ', '.join(added)))
    if changed:
        print('item_catalog.json: changed %s.' % ', '.join(changed))
    if not (added or changed):
        print('item_catalog.json already has the blueprint items: nothing to do.')
    else:
        print('Old files kept as *.bak. Run "python3 nsa.py check", then optimize.')


if __name__ == '__main__':
    main()
