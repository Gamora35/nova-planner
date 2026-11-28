#!/usr/bin/env python3
"""Move research and talents into data/research.json and give each admiral a level, once.

- settings.json stats.gun_research (attack per gun type, all ships) and stats.hull_research (per hull type) become
  research.json entries with their current totals ("value"): put in the level and per-level value as you read them in
  the game, and the totals follow.
- effects.json rows with owner all (talents, research) move to research.json's talents (kind talent) or research
  (in: fight).
- admirals.json: leadership_cap becomes the admiral's "level" (100 + 15 x level + the leadership from research.json).
  The level is worked out from the cap with the leadership research total given here (LEADERSHIP_RESEARCH): check it
  against the Admirals tab.

The numbers the planner uses stay the same. Old files are kept as *.bak.
"""
import os, shutil, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # the project folder, one up from archive/
sys.path.insert(0, HERE)
from nsalib.data import read_json, write_json

LEADERSHIP_BASE, LEADERSHIP_PER_LEVEL, LEADERSHIP_RESEARCH = 100, 15, 160
GUN_NAMES = {'beam': 'Beam attack', 'kin': 'Kinetic attack', 'mis': 'Missile attack'}


def main(folder):
    p = lambda n: os.path.join(folder, n)
    if os.path.exists(p('research.json')):
        sys.exit('data/research.json exists already: nothing to do.')
    settings, effects, admirals = read_json(p('settings.json')), read_json(p('effects.json')), read_json(p('admirals.json'))
    stats = settings['stats']
    weapons = {GUN_NAMES[g]: {'level': None, 'value': {'attack.' + g: v}, '_note': 'current total; put in level and per_level'}
               for g, v in stats.get('gun_research', {}).items()}
    for e in weapons.values():
        del e['level']
    hulls = {h: {'applies_to': h, 'value': dict(v), '_note': 'current total of this hull\'s research'}
             for h, v in stats.get('hull_research', {}).items()}
    talents, fight = {}, {}
    keep = []
    for r in effects['effects']:
        if r.get('owner') != 'all':
            keep.append(r); continue
        e = {r['stat']: r['value']}
        if r.get('target', 'all') != 'all':
            e['target'] = r['target']
        if r.get('condition'):
            e['condition'] = r['condition']
        name = r.get('note') or r['stat']
        name = name.replace(' (unique talent)', '')
        (talents if r.get('kind') == 'talent' else fight)[name] = e
    for e in fight.values():
        e['in'] = 'fight'
    research = {
        '_note': 'Research, talents and manuals, each at its level. An entry: "level" with "per_level" ({"hp_pct": 0.01} '
                 '= +1% per level) or "by_level" (the value at each level), or "value" for a total whose level isn\'t '
                 'known yet. "applies_to": all (default), a hull type, class:DD, or admirals (leadership). "in": screen '
                 '(shows on the ship screen and works as a multiplier: hp_pct, shd_pct, armor_pct, res_pct, attack, '
                 'attack.beam/kin/mis; the default for research) or fight (a combat bonus written like effects.json rows: '
                 'damage, final_damage, damage.beam, dmg_taken ...; the default for talents and manuals). General '
                 'HP/shield/armor/resistance/attack research is still inside settings.json stats.base (fitted to your '
                 'readouts): when you add it here, take the same amount off stats.base so it isn\'t counted twice. '
                 'python nsa.py bonuses lists everything with its totals.',
        'research': {
            'Weapons': weapons,
            'Hulls': hulls,
            'Fleet': {'Leadership': {'leadership': LEADERSHIP_RESEARCH, 'applies_to': 'admirals',
                                     '_note': 'all the leadership the admiral level doesn\'t give (research and any other '
                                              'source, worked out from your caps): split it into the real entries'}},
        },
        'talents': talents,
        'manuals': {'_note': 'none yet: add each manual like a talent'},
    }
    if fight:
        research['research']['Combat'] = fight
    levels = {}
    for f, adm in admirals['fleets'].items():
        cap = adm.get('leadership_cap')
        if cap is None:
            continue
        lv = (cap - LEADERSHIP_BASE - LEADERSHIP_RESEARCH) / LEADERSHIP_PER_LEVEL
        if lv != int(lv):
            sys.exit('fleet %s: cap %d isn\'t 100 + 15 x level + %d: set LEADERSHIP_RESEARCH in this script' % (f, cap, LEADERSHIP_RESEARCH))
        new = {}
        for k, v in adm.items():
            if k == 'leadership_cap':
                new['level'] = int(lv)
            else:
                new[k] = v
        admirals['fleets'][f] = new
        levels[f] = int(lv)
    admirals['leadership'] = {'base': LEADERSHIP_BASE, 'per_level': LEADERSHIP_PER_LEVEL,
                              '_note': 'leadership cap = base + per_level x the admiral\'s level + leadership from '
                                       'research.json + the fleet\'s leadership_bonus (optional)'}
    admirals['_note'] = admirals['_note'].replace(
        'leadership_cap (the Admirals tab value + 155 from research and the starting cap)',
        'level (the admiral\'s level: the leadership cap is worked out from it, see "leadership")')
    for n in ('settings.json', 'effects.json', 'admirals.json'):
        shutil.copy(p(n), p(n) + '.bak')
    stats.pop('gun_research', None); stats.pop('hull_research', None)
    settings['stats']['_note'] = settings['stats']['_note'].replace(
        ' + gun research', ' + weapon research').replace('hull research', 'research (research.json)')
    effects['effects'] = keep
    effects['_note'] = ('Bonuses in a fight that are neither a ship\'s, an admiral\'s, nor research, talents or manuals '
                        '(those are in research.json). Conditions: has:CL, count:DD==3, ships>=9, shield_up.')
    write_json(p('research.json'), research)
    write_json(p('settings.json'), settings)
    write_json(p('effects.json'), effects)
    write_json(p('admirals.json'), admirals)
    print('Wrote data/research.json (%d weapon, %d hull research entries, %d talents); admiral levels %s.' % (
        len(weapons), len(hulls), len(talents), ', '.join('fleet %s: %d' % kv for kv in sorted(levels.items()))))
    print('Old files kept as *.bak. Run "python3 nsa.py check": the numbers stay the same.')


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'data'))
