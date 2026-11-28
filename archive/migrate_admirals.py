#!/usr/bin/env python3
"""Move the admirals' skills from data/effects.json (owner fleet:N) into data/admirals.json, once.

Run it from the nsa_planner folder:  python3 archive/migrate_admirals.py   (or give another data folder as the argument)
Each fleet in admirals.json gets
- "fleet_bonus": the bonus the in-fleet ship screen includes (the rows marked screen: true), e.g. {"armor_pct": 0.14};
- "skills": one entry per skill, by name, like a ship's skills in ships.json, plus its "level":
    "Safeguard": {"level": 4, "condition": "has:CL", "per_level": {"armor_pct": 0.015}}
  per_level is the value at the level written in the old note divided by that level (so it gives the same value now;
  whether the skill really grows in equal steps is a guess until you check its next level in the game). A skill
  without a level in the old note keeps its fixed value ("Damage skills": {"damage": 0.085}). A "with 9 ships" row
  becomes "times_with": {"ships>=9": 1.5} on the skill it multiplies.
Values stay exactly as they were: check, calibrate and the plan give the same numbers. The old files are kept as
*.bak. Running it again changes nothing."""
import sys, os, re, json, shutil, collections

OD = collections.OrderedDict
WORDS = {'armor_pct': 'armor', 'shd_pct': 'shield', 'res_pct': 'resistance', 'hp_pct': 'HP', 'attack': 'attack',
         'attack.beam': 'beam attack', 'attack.kin': 'kinetic attack', 'attack.mis': 'missile attack', 'damage': 'damage',
         'damage.beam': 'beam damage', 'damage.kin': 'kinetic damage', 'damage.mis': 'missile damage',
         'dmg_taken': 'damage taken', 'acu': 'accuracy', 'evd': 'evasion', 'final_damage': 'final damage'}
CLASS_WORD = {'FF': 'a frigate', 'DD': 'a destroyer', 'CL': 'a cruiser', 'BB': 'a battleship', 'DN': 'a dreadnought'}


def tidy(x):
    return float('%.6g' % x)


def say(stat, v):
    w = WORDS.get(stat, stat)
    if abs(v) < 5:
        return '%s %+g%%' % (w, tidy(v * 100))
    return '%s %+g' % (w, tidy(v))


def when(cond):
    out = []
    for c in [x.strip() for x in cond.split(',') if x.strip()]:
        if c.startswith('has:'):
            out.append('while the fleet has %s' % CLASS_WORD.get(c[4:], c[4:]))
        elif c.startswith('ships'):
            out.append('with ' + c[5:].replace('>=', '') + ' or more ships')
        else:
            out.append(c)
    return ', '.join(out)


def skill_name(note, admiral):
    """'Jane Safeguard (cruiser in fleet) lv 4' -> ('Safeguard', 4, 'cruiser in fleet')."""
    t = note.strip()
    if admiral and t.lower().startswith(admiral.lower() + ' '):
        t = t[len(admiral) + 1:]
    lv = None
    m = re.search(r'\s+lv\.?\s*(\d+)\s*$', t, re.I)
    if m:
        lv, t = int(m.group(1)), t[:m.start()]
    extra = ''
    m = re.search(r'\s*\(([^)]*)\)\s*$', t)
    if m:
        extra, t = m.group(1), t[:m.start()]
    t = t.strip() or 'skill'
    return t[0].upper() + t[1:], lv, extra


def main():
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # the project folder, one up from archive/
    sys.path.insert(0, here)
    from nsalib.data import write_json
    folder = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, 'data')
    ap, ep = os.path.join(folder, 'admirals.json'), os.path.join(folder, 'effects.json')
    adoc = json.load(open(ap, encoding='utf-8'), object_pairs_hook=OD)
    edoc = json.load(open(ep, encoding='utf-8'), object_pairs_hook=OD)
    keep, moved = [], OD()
    for r in edoc['effects']:
        ow = str(r.get('owner', ''))
        if ow.startswith('fleet:') and ow[6:] in adoc['fleets']:
            moved.setdefault(ow[6:], []).append(r)
        else:
            keep.append(r)
    if not moved:
        print('effects.json has no admiral rows (owner fleet:N): nothing to do.')
        return
    report = []
    for f, rows in moved.items():
        adm = adoc['fleets'][f]
        if adm.get('skills') or adm.get('fleet_bonus'):
            sys.exit('admirals.json fleet %s already has skills: move the rest of effects.json\'s fleet:%s rows by hand.' % (f, f))
        name = adm.get('admiral', '')
        bonus, skills = OD(), OD()
        times = []
        for r in rows:
            cond = r.get('condition', '') or ''
            if r.get('screen') and not cond:
                bonus[r['stat']] = r['value']
                continue
            if 'ships>=9' in cond.replace(' ', '') and re.search(r'with 9 ships', r.get('note', ''), re.I):
                times.append(r)
                continue
            sk, lv, extra = skill_name(r.get('note', ''), name)
            e = skills.get(sk)
            if e is None:
                e = skills[sk] = OD()
                if lv is not None:
                    e['level'] = lv
                if cond:
                    e['condition'] = cond
                if r.get('target', 'fleet') != 'fleet':
                    e['target'] = r['target']
            elif e.get('condition', '') != cond or e.get('level') != lv:
                sk = '%s (%s)' % (sk, r['stat'])
                e = skills[sk] = OD([('level', lv)] if lv is not None else [])
                if cond:
                    e['condition'] = cond
            if lv:
                e.setdefault('per_level', OD())[r['stat']] = tidy(r['value'] / lv)
            else:
                e[r['stat']] = r['value']
            words = say(r['stat'], r['value'])
            bits = [words + (' at level %d' % lv if lv else '')]
            if cond:
                bits.append(when(cond))
            if extra and not cond:
                bits.append(extra)
            n = '; '.join(bits)
            if lv:
                n += '. Per level assumed equal steps (%s / %d): put the game\'s values per level in by_level ' \
                     'instead of per_level if they differ' % (words.split(' ')[-1], lv)
            elif not cond:
                n += '. No level known: if it is several skills together, split it into one entry per skill with its level'
            e['_note'] = (e['_note'] + ' · ' + n) if '_note' in e else n
        for r in times:                        # "x1.5 with 9 ships": the skill it multiplies gets times_with
            base_cond = ','.join(c for c in (r.get('condition', '') or '').replace(' ', '').split(',') if c and c != 'ships>=9')
            hit = None
            for sk, e in skills.items():
                v = (e.get('per_level') or {}).get(r['stat'])
                v = v * e['level'] if v is not None else e.get(r['stat'])
                if v and e.get('condition', '') == base_cond:
                    hit = (sk, e, v)
                    break
            if hit is None:
                sk, _, _ = skill_name(r.get('note', ''), name)
                skills[sk] = OD([('condition', r.get('condition', '')), (r['stat'], r['value']), ('_note', r.get('note', ''))])
                continue
            sk, e, v = hit
            k = tidy(1 + r['value'] / v)
            e['times_with'] = OD([('ships>=9', k)])
            e['_note'] = e.pop('_note') + ' · x%g with 9 ships (times_with)' % k
        out = OD()
        for key, val in adm.items():
            out[key] = val
            if key == 'leadership_cap':
                if bonus:
                    out['fleet_bonus'] = bonus
                out['skills'] = skills
        if bonus and 'fleet_bonus' not in out:
            out['fleet_bonus'] = bonus
        out.setdefault('skills', skills)
        adoc['fleets'][f] = out
        report.append('fleet %s (%s): %s%d skills' % (f, name or '?', 'fleet bonus, ' if bonus else '', len(skills)))
    adoc['_note'] = ('Per fleet: the admiral, leadership_cap (the Admirals tab value + 155 from research and the starting '
                     'cap), fleet_bonus (what the in-fleet ship screen includes), skills (what the admiral\'s skills do in '
                     'a fight, like a ship\'s skills in ships.json, with their level: fixed stats as written, per_level '
                     'times the level, by_level a list with the value at each level; level 0 = not learned; target is '
                     'the whole fleet unless given, condition as for ship skills, times_with {"ships>=9": 1.5} multiplies '
                     'the effect while that holds), the classes each formation slot takes (left to right), the row '
                     'bonus per Formation Perks level and the current row levels. When you level a skill or a row, '
                     'change its level here.')
    edoc['effects'] = keep
    if '_note' in edoc:
        edoc['_note'] = ('Bonuses in a fight that are neither a ship\'s nor an admiral\'s: research and talents for all ships '
                         '(owner all). Ship skills are in ships.json, admiral skills in admirals.json. Conditions: has:CL, '
                         'count:DD==3, ships>=9, shield_up.')
    shutil.copy(ap, ap + '.bak')
    shutil.copy(ep, ep + '.bak')
    write_json(ap, adoc)
    write_json(ep, edoc)
    print('Moved the admiral rows of effects.json into admirals.json: ' + '; '.join(report) + '.')
    print('Old files kept as admirals.json.bak and effects.json.bak. Run "python3 nsa.py check": the numbers stay the same.')


if __name__ == '__main__':
    main()
