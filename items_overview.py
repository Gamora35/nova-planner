#!/usr/bin/env python3
"""What ship items the game has, slot type by slot type, against what you hold: every item of data/item_catalog.json
from rate 80 up with its stats at its top level, where it comes from (data/item_wiki.json, from the wiki tables in
allItems.md) and how many you have (data/items.json); then the promotion ladder of costs.json and the Molten Alloy it
takes to promote the items fitted in Fleets 1-3 to the top.

    python items_overview.py        writes out/items_overview.md
"""
import os, sys, time
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from nsalib.data import Data, read_json, SECTIONS as ALL_SECTIONS

SECTIONS = tuple(s for s in ALL_SECTIONS if s != 'Wafer')     # wafers: no levels, no promotions
from nsalib.state import State
from nsalib.upgrades import kind

GUN = {'kin': 'Kinetic', 'beam': 'Laser', 'mis': 'Missile'}
KIND = {'engine': 'Engines', 'armor': 'Armor plates', 'wr': 'Resistance plates', 'shd': 'Shield generators',
        'acu': 'Fire control (accuracy)', 'evd': 'Evasion (general defense)', 'wr0': 'Anti-kinetic', 'wr1': 'Anti-laser',
        'wr2': 'Anti-missile'}
SIZE = {'S': 'small', 'M': 'medium', 'L': 'large'}


def group(t):
    if t.section == 'Weapons':
        return GUN[t.gun] + ' weapons'
    return KIND.get(kind(t), kind(t))


def show(t):
    """The item's stats at its top level, the way the ship screen counts them."""
    st = t.stats(t.max_level)
    if t.section == 'Weapons':
        return '%s/s (%s every %g s), acc %s, pen %d%%' % (f(st['atk'] / st['cd']), f(st['atk']), st['cd'], f(st['acu']),
                                                         round(st['sp'] * 100))
    out = []
    for k, w in (('hp', 'HP'), ('shd', 'shield'), ('armor', 'armor'), ('acu', 'acc'), ('evd', 'evasion')):
        if st[k] and not (k == 'evd' and t.section == 'Engine'):
            out.append('%s %s' % (w, f(st[k])))
    r = st['res']
    if any(r):
        out.append('res %s' % ('/'.join(f(x) for x in r) if len(set(r)) > 1 else f(r[0])))
    if t.section == 'Engine':
        out.append('evasion %s' % f(st['evd']))
    return ', '.join(out)


def f(x):
    return '{:,.0f}'.format(x)


def main():
    d = Data(os.path.join(HERE, 'data'))
    st = State(d)
    raw = read_json(os.path.join(HERE, 'data', 'item_catalog.json'))
    wiki = {e.get('in_catalog'): e for e in read_json(os.path.join(HERE, 'data', 'item_wiki.json'))['items'] if e.get('in_catalog')}
    conv = d.costs.get('conversion', {})
    ladder = conv.get('ladder', [])
    have = defaultdict(list)
    for it in d.items:
        if it.uid not in d.virtual:
            have[it.name].append(it.level)
    rows = defaultdict(list)
    for t in d.catalog.values():
        if t.rarity in ('rare', 'reactor', 'wafer') or (t.score or 0) < 80:
            continue
        rows[(SECTIONS.index(t.section), group(t), t.size)].append(t)
    L = ['# Ship items: what the game has', '',
         'Made %s from data/item_catalog.json, data/item_wiki.json (the wiki tables of allItems.md) and data/items.json: '
         'run `python items_overview.py` again after either changes.' % time.strftime('%Y-%m-%d %H:%M'), '',
         'Each table is one slot type, best rate first, every item from rate 80 up with its stats at its top level '
         '(level 30). **Rate** is the item score; promotions go up the ladder %s. **You** is how many you hold and their levels. '
         '~ marks an item the wiki gave one value per stat for, without saying the level (guessed). * marks an item skill '
         'the planner doesn\'t model. Rate 65 (blue, levels to 20) and manufactured items (rate 23 and below) are in '
         'data/item_wiki.json only, as are the X-size items and weapon arrays.' % ' → '.join(map(str, ladder)), '']
    L += alloy_section(d, st, conv, ladder)
    sec = None
    for key in sorted(rows):
        s, g, z = key
        if SECTIONS[s] != sec:
            sec = SECTIONS[s]
            L += ['## %s' % sec, '']
        L += ['### %s, %s' % (g, SIZE[z]), '', '| Rate | Item | At top level | Energy | Where from | You |', '|---|---|---|---|---|---|']
        for t in sorted(rows[key], key=lambda t: (-t.score, t.name)):
            r = raw[t.name]
            w = wiki.get(t.name, {})
            mark = ('~' if '_note' in r else '') + ('*' if r.get('skill') else '')
            lv = sorted(x for x in have.get(t.name, []) if x is not None)
            you = ('%d (Lv %s)' % (len(lv), lv[0] if lv[0] == lv[-1] else '%d–%d' % (lv[0], lv[-1]))) if lv else ''
            src = (w.get('source') or r.get('source') or '').replace('|', '/')
            if r.get('skill'):
                src = (src + '; ' if src else '') + r['skill'].replace(' (not modelled)', '')
            L.append('| %s | %s | %s | %s | %s | %s |' % (t.score, t.name + mark, show(t), f(abs(t.energy)), src, you))
        L.append('')
    p = os.path.join(HERE, 'out', 'items_overview.md')
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='utf-8').write('\n'.join(L))
    print('Wrote %s' % p)


def alloy_section(d, st, conv, ladder):
    """The ladder's alloy per step, and what promoting the items fitted in Fleets 1-3 would take: as far as the server
    has opened (costs.json open_to) and to the top."""
    al = conv.get('alloy', {})
    top = conv.get('open_to')
    out = ['## Promotion ladder', '', 'Molten Alloy per promotion (costs.json `conversion`); the Fluid and Hyperfluid in the '
           'item come back, the alloy doesn\'t.', '', '| From → to | ' + ' | '.join('%s S / M / L' % s for s in SECTIONS) + ' |',
           '|---|' + '---|' * len(SECTIONS)]
    for a, b in zip(ladder, ladder[1:]):
        cells = []
        for s in SECTIONS:
            c = al.get(str(a), {}).get(s, {})
            cells.append(' / '.join(str(c.get(z, '–')) for z in 'SML'))
        out.append('| %d → %d%s | %s |' % (a, b, '' if top is None or b <= top else ' (closed)', ' | '.join(cells)))
    if top is not None:
        out += ['', 'Your server opens promotions up to %d now (costs.json `open_to`); the closed steps are listed for when '
                'they open.' % top]
    out += ['']
    steps = [(None, 'to the top of the ladder')]
    if top is not None and top < ladder[-1]:
        steps.insert(0, (top, 'as far as %d (open now)' % top))
    for upto, what in steps:
        need, n = need_alloy(st, al, ladder, upto)
        out.append('Promoting the %d items fitted in Fleets 1-3 that can still go up, %s, takes about **%s alloy**: %s.'
                   % (n, what, f(sum(need.values())), ', '.join('%s %s' % (s, f(need[s])) for s in SECTIONS if need[s])))
        out.append('')
    return out


def need_alloy(st, al, ladder, upto):
    """The alloy per section to promote the ladder items fitted in Fleets 1-3 as far as upto (None: the top), and how
    many items that is."""
    need, count = defaultdict(int), 0
    for fleet in (1, 2, 3):
        for ship, _ in st.fleet(fleet):
            for u in st.on[ship]:
                t = st.item(u).type
                if t.score not in ladder:
                    continue
                i = ladder.index(t.score)
                paid = 0
                for a, b in zip(ladder[i:], ladder[i + 1:]):
                    c = al.get(str(a), {}).get(t.section, {}).get(t.size)
                    if c is None or upto is not None and b > upto:
                        break
                    paid += c
                need[t.section] += paid
                count += paid > 0
    return need, count


if __name__ == '__main__':
    main()
