#!/usr/bin/env python3
"""Skill corrections from your skill screenshots (Nov 5), written into data/ships.json once.

Run it from the nsa_planner folder:  python3 archive/update_skills.py   (or give another ships.json as the argument)
It changes only the skills and enhancements below, for every ship of that hull, and keeps each enhancement's
"enabled" (and "since") as you have them. The old file is kept as ships.json.bak. Running it again changes nothing.
- Troy: Missile Subcannon, a guaranteed strike of 70,000 + 5,090 per ship level missile damage every 20 missile attacks
  (enhanced: every 9); Interference Overdrive evasion +3% + 0.14% per ship level (enhanced: 6.5% + 0.4% per level).
- Argo: Laser Subcannon, a guaranteed strike of 28,000 + 2,090 per ship level laser damage every 28 laser attacks
  (enhanced: every 13); Enhance Neutron Ray as a proper enhancement (laser armor and resistance penetration +30%).
- Undead Zeus: Synced Volley every 18 s (not 20 s) at 310%.
- Agony Hecate: Enhance Energy Amplification +120% laser damage (not +150%).
- Vida, Dogoda: Advanced Ship Hull HP damage taken -19%, enhanced -38% (the ship screen; the enhancement page says -30%).
- Athena: Enhance Armor Render modelled (kinetic armor penetration +25%, resistance penetration +30%).
- Apollo-Indus: Unlock Specialized Defense modelled (fleet destroyers take 15% less damage from CL, BB and DN).
- Yz: Enhance Impaling Force modelled (+22% final damage for the fleet's frigates, destroyers and cruisers).
- Posvist: Enhanced Firepower +50% confirmed. Leshy: the enhanced Synced Volley value is unverified (it is off).
Then run "python3 nsa.py calibrate" before the next optimize."""
import sys, os, json, shutil, collections
OD = collections.OrderedDict


def skill(note, **stats):
    return OD(list(stats.items()) + [('_note', note)])


def enh(old, skill_name, note, **stats):
    old = old or {}
    out = OD([('enabled', old.get('enabled', False)), ('skill', skill_name)] + list(stats.items()))
    if old.get('since'):
        out['since'] = old['since']
    out['_note'] = note
    return out


def fix(r):
    """The changes for one ship row; returns a list of what changed."""
    h = r.get('hull'); sk = r.setdefault('skills', OD()); en = r.setdefault('enhancements', OD())
    done = []

    def set_skill(name, new):
        if sk.get(name) != new:
            sk[name] = new; done.append('skill ' + name)

    def set_enh(name, new):
        if en.get(name) != new:
            en[name] = new; done.append('enhancement ' + name)

    def d(stats):                       # dotted stat names (strike.mis) go in as a dict
        return stats

    if h == 'Troy':
        set_skill('Missile Subcannon', skill('guaranteed subweapon strike of 70,000 + 5,090 per ship level missile damage after '
                                             'every 20 missile attacks of the ship (all missile slots counted together); damage '
                                             'bonuses count, attack bonuses not', **d({'strike.mis': 70000, 'strike_per_level.mis': 5090,
                                                                                    'strike_every.mis': 20})))
        set_enh('Enhance Missile Subcannon skill', enh(en.get('Enhance Missile Subcannon skill'), 'Missile Subcannon',
                                                       'a strike every 9 missile attacks instead of 20', **d({'strike_every.mis': 9})))
        set_skill('Interference Overdrive', skill('evasion +3% + 0.14% per ship level in combat', evd_pct=0.03, evd_pct_per_level=0.0014))
        set_enh('Enhance Interference Overdrive skill', enh(en.get('Enhance Interference Overdrive skill'), 'Interference Overdrive',
                                                            'evasion +6.5% + 0.4% per ship level in combat', evd_pct=0.065,
                                                            evd_pct_per_level=0.004))
    if h == 'Argo':
        set_skill('Laser Subcannon', skill('guaranteed subweapon strike of 28,000 + 2,090 per ship level laser damage after every '
                                           '28 laser attacks of the ship (all laser slots counted together); damage bonuses count, '
                                           'attack bonuses not', **d({'strike.beam': 28000, 'strike_per_level.beam': 2090,
                                                                       'strike_every.beam': 28})))
        set_enh('Enhance Laser Subcannon skill', enh(en.get('Enhance Laser Subcannon skill'), 'Laser Subcannon',
                                                     'a strike every 13 laser attacks instead of 28', **d({'strike_every.beam': 13})))
        if 'Enhance Neutron Ray' in en:
            set_enh('Enhance Neutron Ray', enh(en.get('Enhance Neutron Ray'), 'Neutron Ray',
                                               'laser armor and resistance penetration +30% in combat',
                                               **d({'armor_pen.beam': 0.3, 'res_pen.beam': 0.3})))
    if h == 'Undead Zeus':
        old = sk.get('Synced Volley') or {}
        set_skill('Synced Volley', skill('extra strike with all weapons every 18 s at 310% of weapon damage', volley=round(3.1 / 18, 4)))
        if 'Enhance Synced Volley skill' in en:
            set_enh('Enhance Synced Volley skill', enh(en['Enhance Synced Volley skill'], 'Synced Volley',
                                                       'every 9 s instead of 18 s (from the enhancement page)', volley=round(3.1 / 9, 4)))
    if h == 'Agony Hecate':
        set_enh('Enhance Energy Amplification skill', enh(en.get('Enhance Energy Amplification skill'), 'Energy Amplification',
                                                          'laser damage +50% → +120% in combat', **d({'damage.beam': 1.2})))
    if h in ('Vida', 'Dogoda'):
        set_skill('Advanced Ship Hull', skill('HP damage taken -19% in combat', dmg_taken_hp=-0.19))
        set_enh('Enhance Advanced Ship Hull skill', enh(en.get('Enhance Advanced Ship Hull skill'), 'Advanced Ship Hull',
                                                        'HP damage taken -19% → -38% in combat (the ship screen; the enhancement '
                                                        'page says -30%)', dmg_taken_hp=-0.38))
    if h == 'Athena' and 'Enhance Armor Render' in en:
        set_enh('Enhance Armor Render', enh(en['Enhance Armor Render'], 'Armor Render',
                                            'kinetic armor penetration +25% and resistance penetration +30% in combat',
                                            **d({'armor_pen.kin': 0.25, 'res_pen.kin': 0.3})))
    if h == 'Apollo-Indus' and 'Unlock Specialized Defense skill' in en:
        set_skill('Specialized Defense', OD([('target', 'fleet:DD'), ('_note', 'unlocked by its enhancement')]))
        set_enh('Unlock Specialized Defense skill', enh(en['Unlock Specialized Defense skill'], 'Specialized Defense',
                                                        "the fleet's destroyers take 15% less damage from cruisers, battleships "
                                                        'and dreadnoughts', **d({'dmg_taken_from.CL': -0.15, 'dmg_taken_from.BB': -0.15,
                                                                                 'dmg_taken_from.DN': -0.15})))
    if h == 'Yz' and 'Enhance Impaling Force' in en:
        set_skill('Impaling Force, fleet part', OD([('target', 'fleet:FF/DD/CL'), ('_note', 'with its enhancement')]))
        set_enh('Enhance Impaling Force', enh(en['Enhance Impaling Force'], 'Impaling Force, fleet part',
                                              'armor penetration +28% (as now) and +22% final damage for the fleet\'s frigates, '
                                              'destroyers and cruisers', final_damage=0.22))
    if h == 'Posvist':
        e = en.get('Enhance Enhanced Firepower skill')
        if e and e.get('_note', '').endswith(' ?'):
            e['_note'] = 'Damage +25% → +50% in combat (confirmed Nov 5)'; done.append('note Enhanced Firepower')
    if h == 'Leshy':
        e = en.get('Enhance Synced Volley skill')
        if e and 'unverified' not in e.get('_note', ''):
            e['_note'] = 'value unverified: check the enhancement page before switching it on (the skill is 90% every 24 s)'
            done.append('note Synced Volley')
    return done


def main():
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # the project folder, one up from archive/
    sys.path.insert(0, here)
    from nsalib.data import write_json
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, 'data', 'ships.json')
    doc = json.load(open(path, encoding='utf-8'), object_pairs_hook=OD)
    out = []
    for r in doc['ships']:
        ch = fix(r)
        if ch:
            out.append('%s: %s' % (r['name'], ', '.join(ch)))
    if not out:
        sys.exit('%s already has these skills: nothing to do.' % path)
    shutil.copy(path, path + '.bak')
    write_json(path, doc)
    print('\n'.join(out))
    print('%s updated (the old file is ships.json.bak). Now run "python3 nsa.py calibrate", then optimize.' % path)


if __name__ == '__main__':
    main()
