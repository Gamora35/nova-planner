"""Upgrade planner: which item and hull levels to buy with the resources you have.

Every candidate is one item level (+1) or a hull level up to the next level or breakthrough (60, 65, 70, 75, at most
10 levels ahead). Its value is the fleet-weighted gain the fight simulation gives for it; its price is what it costs from
data/costs.json (item levels by size, times the factor of the item's score). With fleet_first (settings.json, on unless
false) the fleets go in order: Fleet 1's ships get every resource they can use with a gain for Fleet 1, best gain per
price first; a lower fleet's ship only what is left (what Fleet 1 can't use or afford), by its own fleet's gain, and
only where no higher fleet loses 0.01% or more, counted from that fleet's value at its own last pick (so small losses
add up). Free fits from the spares come first, whatever the fleet. With budgets, each pick is the best value per share
of the budgets it uses; after each pick the levels change, so later picks see it. A candidate is valued once per
line-up of its own fleet; the one about to be picked is valued again if another fleet has changed since, so the order
and the gains listed are those of the fleets as they are by then. Without budgets, items are ranked per Hyperfluid
(Fluid below level 10) and hulls per Hypercube (Cube Fiber below level 30), with the other resource converted at the
rates in settings.json.

With a Molten Alloy budget, converting a fitted item to a higher score (costs.json "conversion") is a candidate too: it
costs the alloy of the item's section (common alloy stands in for any), the new item starts at level 1, and the refund
of the old item's levels buys the new one up as far as it goes; what the refund leaves over goes back into the Fluid
and Hyperfluid budget (a negative cost).

A spare item that is at least as good as a fitted one of its kind in every stat once both are maxed, and better
maxed or better now (Uroda SG 10 for a fitted Uroda SG 3; a legendary for an epic: same level costs, more per level), is
a candidate too ("fit"): put it in as it is, levelled to where it first matches the fitted one, 3 levels past that, or
to the top, the fitted one going to spare. Each spare copy is kept for the fitted item it beats on the ship that counts most, and that fitted item
gets no more levels while it waits: Fluid in it would be lost when the spare one takes its place. settings.json
upgrades.fit_spares false turns this off.

A spare that trades with a fitted item of its kind (better in one stat, worse in another: Proteus QA 10 has more armor
and less HP than Ognyena NA 10, a legendary growing slower per level than an epic) is a candidate too, for every such
fitted item, levelled to the fitted one's level; the fight gain decides (Dec 6: Proteus QA for Ognyena NA on Nebula
Lv30 +0.43%, Hydra QA for Ciza NA on Sceptrum Lv33 +0.36%, both missed before). Its kind is the fitted one's (armor
plate for armor plate, shield unit for shield unit), so a tank keeps its defence. These don't hold the fitted item's
levels back; one of a higher score (a legendary for an epic) is offered levelled to the top too. A trade that loses
for its own fleet is not fought again in that run (trades are many, and most lose). settings.json upgrades.trade_fits
false turns them off.

A fit that only moves items about (just_moves: it buys no levels, both items have the same score, and it is a trade or
its item came off another ship earlier in the run) needs its fleet's settings.json min_gain, as a move between ships
does in optimize; a fit that buys levels, brings a higher score or puts in a strictly better spare needs none, since it
pays off through the levels after it. But levels bought back count as none (relevels): a stand-in of the same score
that starts below the level of the item it sends to the spares needs the min_gain too (Dec 24). With fleet1_keeps_defence and the replays, a fit on a Fleet 1 ship must leave
it at least as tough against the opponents' fire as at the start (Dec 13).

Packages (settings.json upgrades.packages, on unless false): one ship's level-ups bought together. A tank's worth
grows faster than its levels (each level only adds a few seconds of life, all of them together keep it alive to the
end, and its fleet's damage dealers fire as long), so single steps undervalue it. Per fielded ship: all its items +5
levels, all of them to the top, the defence items (armor, units, engine) to the top, the weapons to the top, the hull
to the top level, the hull +10 with the items +5, and the hull and all items to the top. A package is valued and priced
as a whole, like any candidate; picked, its parts are listed one by one with what each adds in that order.

With out/ship_ranks.json (python rank_ships.py), a hull level-up's gain is weighted by how the hull stands in the
ranking (settings.json upgrades.rank_favor), so Hypercube and Cube Fiber lean towards the hulls worth keeping. Item
level-ups, conversions, fits and packages with items in them go by the fleet gain alone. The gains reported stay the
unweighted ones.
"""
from .data import Item, item_label, fleet_first, fleet_weights, SHIFT_TOL

RES = ('fluid', 'hyperfluid', 'cube', 'hypercube',
       'alloy_weapons', 'alloy_engine', 'alloy_units', 'alloy_armor', 'alloy_common')
LABEL = {'fluid': 'Fluid', 'hyperfluid': 'Hyperfluid', 'cube': 'Cube Fiber', 'hypercube': 'Hypercube',
         'alloy_weapons': 'weapon alloy', 'alloy_engine': 'engine alloy', 'alloy_units': 'unit alloy',
         'alloy_armor': 'armor alloy', 'alloy_common': 'common alloy'}
ALLOY = {'Weapons': 'alloy_weapons', 'Engine': 'alloy_engine', 'Units': 'alloy_units', 'Armor': 'alloy_armor'}
COMMON = 'alloy_common'


def kind(t):
    """What an item does, for conversions that keep it: gun type, engine, shield, fire control, evasion, one resistance,
    armor plate or resistance plate (a rare by the stats it keeps under fixed)."""
    if t.section == 'Weapons':
        return t.gun
    if t.section == 'Engine':
        return 'engine'
    p = dict(t.fixed, **t.per_level)
    if t.section == 'Armor':
        return 'armor' if 'armor' in p else 'wr'
    for k in ('shd', 'acu', 'evd'):
        if k in p:
            return k
    wr = p.get('wr')
    if isinstance(wr, list):
        return 'wr%d' % max(range(3), key=lambda i: wr[i])
    return 'wr'


def climb_cost(data, t, a, b):
    """[Fluid, Hyperfluid] from level a to b, None where costs.json has no entry."""
    f = h = 0
    for n in range(a, b):
        c = data.item_cost(t, n)
        if not c:
            return None
        f += c[0]; h += c[1]
    return f, h


def next_score(conv, score):
    """The score an item of this score is promoted to (costs.json conversion "ladder", up to "open_to"), None at the
    top, off it or past what the server has opened."""
    lad = [s for s in conv.get('ladder', []) if conv.get('open_to') is None or s <= conv['open_to']]
    return lad[lad.index(score) + 1] if score in lad[:-1] else None


def targets(data, t):
    """The item types t converts into (costs.json "conversion"): the next score on the ladder, same section, size and
    kind, and for a weapon the one(s) with the cooldown closest to t's (closest_cd); only_from limits a new item to the
    items it names, not_targets leaves out items of a ladder score that come from elsewhere."""
    conv = data.costs.get('conversion')
    to = next_score(conv, t.score) if conv else None
    if to is None or t.blueprint:
        return []
    out = []
    for nt in data.catalog.values():
        if nt.score != to or nt.section != t.section or nt.size != t.size or not nt.growth \
                or nt.name in conv.get('not_targets', {}):
            continue
        if conv.get('same_kind', True) and kind(nt) != kind(t):
            continue
        only = conv.get('only_from', {}).get(nt.name)
        if only and t.name not in only:
            continue
        out.append(nt)
    if conv.get('closest_cd') and t.section == 'Weapons' and out:
        gap = lambda nt: abs(nt.fixed.get('cd', 0) - t.fixed.get('cd', 0))
        best = min(map(gap, out))
        out = [nt for nt in out if gap(nt) == best]
    return out


def conversions(data, state, ship, u, L):
    """('convert', ship, u, L, new level, cost, (old type, new type)) for each item u can become."""
    conv = data.costs.get('conversion')
    t = state.item(u).type
    found = targets(data, t)
    if not found:
        return []
    alloy = conv['alloy'].get(str(t.score), {}).get(t.section, {}).get(t.size)
    refund = climb_cost(data, t, 1, L)
    if not alloy or refund is None:
        return []
    top = data.settings['rules']['max_item_level']
    out = []
    for nt in found:
        if not data.gun_ok(ship, nt) or state.energy(ship) - t.energy + nt.energy < 0:
            continue
        L2, spent = 1, (0, 0)
        while L2 < min(top, nt.max_level or top):
            c = climb_cost(data, nt, 1, L2 + 1)
            if c is None or c[0] > refund[0] or c[1] > refund[1]:
                break
            L2, spent = L2 + 1, c
        cost = {ALLOY[t.section]: alloy, 'fluid': spent[0] - refund[0], 'hyperfluid': spent[1] - refund[1]}
        out.append(('convert', ship, u, L, L2, cost, (t, nt)))
    return out


def _vec(t, L):
    """What an item gives at level L, to compare two items of one kind: damage per second and accuracy for a gun, the
    other stats otherwise."""
    s = t.stats(L)
    if t.section == 'Weapons':
        return (s['atk'] / s['cd'], s['acu'])
    return (s['hp'], s['shd'], s['armor'], s['evd'], s['acu']) + tuple(s['res'])


def beats(data, x, a, y, L):
    """Item type x at level a is worth putting in place of y at level L: same section, size and kind, at least as good
    in every stat when both are maxed, and better maxed or better now."""
    if x.section != y.section or x.size != y.size or not x.growth or not y.growth or kind(x) != kind(y):
        return False
    top = data.settings['rules']['max_item_level']
    vx, vy = _vec(x, x.max_level or top), _vec(y, y.max_level or top)
    if any(p < q for p, q in zip(vx, vy)):
        return False
    return vx != vy or a > L


def trades(data, x, a, y, L):
    """Item type x, levelled from a to the level T = max(a, L), against y at level L: same section, size and kind,
    another item, better in some stat at T and worse in another (neither beats the other). T, or None."""
    if x is y or x.section != y.section or x.size != y.size or not x.growth or not y.growth or kind(x) != kind(y):
        return None
    T = max(a, L)
    if T > (x.max_level or data.settings['rules']['max_item_level']):
        return None
    vx, vy = _vec(x, T), _vec(y, L)
    up = any(p > q * (1 + 1e-9) for p, q in zip(vx, vy))
    down = any(p < q * (1 - 1e-9) for p, q in zip(vx, vy))
    return T if up and down else None


def fits(data, state, prio, moved=()):
    """Fit candidates for spare items that beat fitted ones, and the uids of the fitted items they are kept for (no
    levels for those meanwhile). Each spare copy goes to the beaten item on the ship with the highest prio (ship ->
    how much its gains count), the lowest level first. moved: spare uids that came off a ship earlier in the run (a
    copy that was spare from the start is offered first). Each is offered as it is, levelled to where it first
    matches the fitted one, 3 levels past that, and to the top (Dec 13: a legendary whose lead shows only further up
    is seen too). A fitted rare (no levels to compare) can be replaced by any spare
    epic or legendary of its section and size: those are candidates for every rare slot, and the fleet gain decides.
    Spares that trade with a fitted item (trades) are candidates for each such item, once per ship, item and level,
    with upgrades.trade_fits (on unless false); nothing is kept for them, and plan() drops one for the rest of the run
    once it loses for its own fleet."""
    top = data.settings['rules']['max_item_level']
    spare = {}
    for u in state.on['spare']:
        it = state.item(u)
        if not it.rare and it.type.growth and state.ilvl[u] is not None:
            spare.setdefault((it.type.name, state.ilvl[u]), []).append(u)
    for uids in spare.values():
        uids.sort(key=lambda u: u in moved)
    if not spare:
        return [], set()
    slots, rares = [], []
    for ship in state.place:
        if not data.ships[ship].ready:
            continue
        for u in state.on[ship]:
            it = state.item(u)
            if not it.rare and it.type.growth and state.ilvl[u] is not None:
                slots.append((ship, u, it.type, state.ilvl[u]))
            elif not it.type.growth:
                rares.append((ship, u, it.type, None))
    slots.sort(key=lambda z: (-prio.get(z[0], 0), z[3]))
    reserved, out = set(), []

    def offer(x, a, uid, z):
        ship, u, y, L = z
        vy = _vec(y, L)
        b = next((b for b in range(a, (x.max_level or top) + 1)
                  if all(p >= q for p, q in zip(_vec(x, b), vy))), a)
        for T in sorted({a, b, min(b + 3, x.max_level or top), x.max_level or top}):
            c = climb_cost(data, x, a, T)
            if c is not None:
                out.append(('fit', ship, u, a, T, {'fluid': c[0], 'hyperfluid': c[1]}, (uid, x, L)))

    def fits_in(x, z):
        return data.gun_ok(z[0], x) and state.energy(z[0]) - z[2].energy + x.energy >= 0
    for (name, a), uids in sorted(spare.items(), key=lambda kv: -kv[0][1]):
        x = data.catalog[name]
        ok = [z for z in slots if z[1] not in reserved and beats(data, x, a, z[2], z[3]) and fits_in(x, z)]
        for z in ok[:len(uids)]:
            reserved.add(z[1])
            offer(x, a, uids[0], z)
        for z in rares:
            if z[2].section == x.section and z[2].size == x.size and fits_in(x, z):
                offer(x, a, uids[0], z)
    if data.settings['upgrades'].get('trade_fits', True):
        for (name, a), uids in sorted(spare.items(), key=lambda kv: -kv[0][1]):
            x, seen = data.catalog[name], set()
            for z in slots:
                ship, u, y, L = z
                if u in reserved or (ship, y.name, L) in seen:
                    continue
                T = trades(data, x, a, y, L)
                if T is None or not fits_in(x, z):
                    continue
                seen.add((ship, y.name, L))
                # a higher score (a legendary for an epic) also to the top: it gains more per level from there on
                for T2 in sorted({T, x.max_level or top} if (x.score or 0) > (y.score or 0) else {T}):
                    c = climb_cost(data, x, a, T2)
                    if c is not None:
                        out.append(('fit', ship, u, a, T2, {'fluid': c[0], 'hyperfluid': c[1]}, (uids[0], x, L, 'trade')))
    return out, reserved


def fluid_cap(data, t, a):
    """The highest level item type t reaches from level a with Fluid alone (the level after it costs Hyperfluid: 10 for
    the tables in costs.json now)."""
    top = min(data.settings['rules']['max_item_level'], t.max_level or data.settings['rules']['max_item_level'])
    L = a
    while L < top:
        c = data.item_cost(t, L)
        if not c or c[1] > 0:
            break
        L += 1
    return L


def moves(data, state, fleets):
    """--optimize: the item moves optimize's pool fill tries, each with the levels it may buy. For every slot of every
    fielded ship of `fleets` (its item, or an empty slot), every item kind free to take: the spares' highest copy, and
    above it the highest copy on a ship of a lower fleet of `fleets` and on another ship of the same fleet (the
    fleets above pick first and keep theirs). A spare of the fitted item's own kind is left to fits() (which also holds
    back the levels of an item a spare will replace). Each comes as it is, levelled as far as Fluid alone takes it, to
    the level of the item it replaces, and to the top; the budget decides which are affordable. From a ship it is a
    swap: the item it replaces goes onto that ship (both ships' guns and energy must fit; the rules of optimize are
    checked when it is valued). ('move', ship, u or None, a, T, cost, (v, its type, u's level, where v is))."""
    top = data.settings['rules']['max_item_level']
    spare_best, ship_best = {}, {}
    for loc, uids in state.on.items():
        if loc != 'spare' and (loc not in state.place or state.place[loc][0] not in fleets):
            continue                       # a frozen fleet's items stay; a benched hull holds nothing
        for v in uids:
            it = state.item(v)
            lv = state.ilvl[v]
            if loc == 'spare':
                b = spare_best.setdefault(it.key, {})
                if it.type.name not in b or (lv or 0) > (b[it.type.name][0] or 0):
                    b[it.type.name] = (lv, v)
            else:
                ship_best.setdefault(it.key, {}).setdefault(it.type.name, []).append((lv or 0, v, loc, state.place[loc][0]))
    for kinds in ship_best.values():
        for lst in kinds.values():
            lst.sort(key=lambda t: -t[0])
    out = []
    for ship, (f, _) in state.place.items():
        if f not in fleets or not data.ships[ship].ready:
            continue
        slots = [(u, state.item(u).key, state.item(u).type, state.ilvl[u]) for u in state.on[ship]]
        slots += [(None, tuple(k), None, None) for k in set(map(tuple, state.free_slots(ship)))]
        seen = set()
        for u, key, y, L in slots:
            sig = (y.name if y else None, L, key)
            if sig in seen:
                continue                   # the same item twice on a ship: once is enough
            seen.add(sig)
            offers = [(v, 'spare') for _, v in spare_best.get(key, {}).values()]
            for name, lst in ship_best.get(key, {}).items():
                best_spare = spare_best.get(key, {}).get(name)
                sp = (best_spare[0] or 0) if best_spare else -1     # a ship's copy only if higher than the spares'
                for pick in ([t for t in lst if t[3] > f and t[2] != ship][:1] + [t for t in lst if t[3] == f and t[2] != ship][:1]):
                    if pick[0] > sp:
                        offers.append((pick[1], pick[2]))
            for v, src in offers:
                xt, a = state.item(v).type, state.ilvl[v]
                if y is not None and xt.name == y.name and (a or 0) <= (L or 0):
                    continue                   # the same item, no higher: levelling the fitted one costs less
                if src == 'spare' and y is not None and xt.growth and y.growth and kind(xt) == kind(y):
                    continue                   # a spare of the fitted item's kind: fits()
                if not data.gun_ok(ship, xt) or state.energy(ship) - (y.energy if y else 0) + xt.energy < 0:
                    continue
                if src != 'spare' and y is not None and (not data.gun_ok(src, y) or
                                                          state.energy(src) - xt.energy + y.energy < 0):
                    continue
                if a is None or not xt.growth:
                    out.append(('move', ship, u, a, a, {}, (v, xt, L, src)))
                    continue
                tp = min(top, xt.max_level or top)
                for T in sorted({a, fluid_cap(data, xt, a), min(max(a, L or 0), tp), tp}):
                    c = climb_cost(data, xt, a, T)
                    if c is not None:
                        out.append(('move', ship, u, a, T, {'fluid': c[0], 'hyperfluid': c[1]}, (v, xt, L, src)))
    return out


def hull_fleets(state, hc):
    """The fleets an optimize hull move (Search.hull_candidates) changes."""
    if hc[0] == 'hswap':
        return {state.place[hc[1]][0], state.place[hc[2]][0]}
    if hc[0] == 'hmove':
        return {state.place[hc[1]][0], hc[2]}
    return {hc[2]}


def _hull_allowed(data, state, hc):
    """Search._hull_apply's checks (slot classes, leadership caps, free positions) without making the move: making it
    fills a hull from the bench, and candidates() runs every pick."""
    cap = lambda f: data.admirals[f]['leadership_cap']
    lead = lambda n: data.ships[n].leadership
    if hc[0] == 'hswap':
        a, b = hc[1], hc[2]
        (fa, pa), (fb, pb) = state.place[a], state.place[b]
        if not data.class_ok(fb, pb, data.ships[a].cls) or not data.class_ok(fa, pa, data.ships[b].cls):
            return False
        return fa == fb or (state.leadership(fa) - lead(a) + lead(b) <= cap(fa) and
                            state.leadership(fb) - lead(b) + lead(a) <= cap(fb))
    if hc[0] == 'hmove':
        a, f, p = hc[1:]
        if any(q == p for _, q in state.fleet(f)) or not data.class_ok(f, p, data.ships[a].cls):
            return False
        return state.place[a][0] == f or state.leadership(f) + lead(a) <= cap(f)
    b, f, p = hc[1], hc[2], hc[3]
    if not data.class_ok(f, p, data.ships[b].cls):
        return False
    occ = [n for n, q in state.fleet(f) if q == p]
    total = state.leadership(f) + lead(b)
    if hc[0] == 'hshift':
        q = hc[4]
        return bool(occ) and not any(x == q for _, x in state.fleet(f)) and \
            data.class_ok(f, q, data.ships[occ[0]].cls) and total <= cap(f)
    return total - (lead(occ[0]) if occ else 0) <= cap(f)


def hull_cost(data, s, L, T):
    """{'cube', 'hypercube'} for hull s from level L to T, or None where costs.json has no price."""
    cube = hyper = 0
    for n in range(L, T):
        c = data.costs['hull'][s.rarity][s.cls].get(str(n))
        if not c:
            return None
        cube += c[0]; hyper += c[1]
    return {'cube': cube, 'hypercube': hyper}


def hull_moves(data, state, fleets, search):
    """--optimize: optimize's hull moves (Search.hull_candidates) whose fleets are all in `fleets`: two fielded hulls
    trade places (rows in a fleet, or across fleets), a hull to an empty position, a benched hull into a position (the
    hull there to the bench, its items to the spares; the benched one gets the spares' best for its slots by their
    stats, as optimize fills it, its wafer slot left to the moves after), or into a position whose hull moves on to an
    empty one. A benched hull also comes levelled as far as Cube Fiber alone takes it (Lv30 with costs.json now) and to
    the level of the hull it replaces; the budget decides. ('ship', the hull moved, None, its level, its level after,
    cost, (the move, the highest fleet it changes, the fleets it changes))."""
    rules = data.settings['rules']
    top = rules['max_hull_level']
    out = []
    for hc in search.hull_candidates(state):
        touched = hull_fleets(state, hc)
        if not touched <= fleets or not _hull_allowed(data, state, hc):
            continue
        name = hc[1]
        s, L = data.ships[name], state.level[name]
        Ts = {L}
        if hc[0] in ('hin', 'hshift') and not s.industrial:
            T = L
            while T < top and (data.costs['hull'][s.rarity][s.cls].get(str(T)) or [0, 1])[1] == 0:
                T += 1
            Ts.add(T)
            occ = [n for n, q in state.fleet(hc[2]) if q == hc[3]]
            if occ and hc[0] == 'hin':
                Ts.add(min(state.level[occ[0]], top))
        info = (hc, min(touched), tuple(sorted(touched)))
        for T in sorted(t for t in Ts if t >= L):
            cost = hull_cost(data, s, L, T) if T > L else {}
            if cost is not None:
                out.append(('ship', name, None, L, T, cost, info))
    return out


def candidates(data, state, convert=False, prio=None, pkgs=False, moved=(), fleets=None, optimize=False,
               search=None):
    """prio (ship -> weight): with it, spare items that beat fitted ones are candidates too (fits). pkgs: the packages
    too. moved: as fits(). fleets: only the ships of these fleets get candidates (None: all). optimize: optimize's
    item moves with their levels too (moves()); search (a Search): its hull moves too (hull_moves())."""
    rules = data.settings['rules']
    out, reserved = fits(data, state, prio, moved) if prio is not None else ([], set())
    if optimize:
        out += moves(data, state, set(fleets) if fleets else set(data.admirals))
    if optimize and search is not None:
        out += hull_moves(data, state, set(fleets) if fleets else set(data.admirals), search)
    for ship, (f, p) in state.place.items():
        s = data.ships[ship]
        if not s.ready:
            continue
        for u in state.on[ship]:
            it = state.item(u)
            t = it.type
            if it.rare or t.rarity == 'reactor' or state.ilvl[u] is None or u in reserved:
                continue
            L = state.ilvl[u]
            if convert:
                out += conversions(data, state, ship, u, L)
            top = min(rules['max_item_level'], t.max_level or rules['max_item_level'])
            c = data.item_cost(t, L)
            if L >= top or not c:
                continue
            out.append(('item', ship, u, L, L + 1, {'fluid': c[0], 'hyperfluid': c[1]}))
        if s.industrial:
            continue
        L = state.level[ship]
        if L >= rules['max_hull_level']:
            continue
        targets = {L + 1} | {b for b in rules['breakthrough_levels'] if L + 1 < b <= L + 10}
        for T in sorted(targets):
            cube = hyper = 0
            ok = True
            for n in range(L, T):
                c = data.costs['hull'][s.rarity][s.cls].get(str(n))
                if not c:
                    ok = False; break
                cube += c[0]; hyper += c[1]
            if ok:
                out.append(('hull', ship, None, L, T, {'cube': cube, 'hypercube': hyper}))
    if pkgs:
        out += packages(data, state, reserved)
    if fleets:
        out = [c for c in out if c[0] == 'ship' or state.place[c[1]][0] in fleets]
    return out


PKG_SECTIONS = {'items': None, 'defence': ('Armor', 'Units', 'Engine'), 'weapons': ('Weapons',)}


def packages(data, state, reserved=()):
    """('pkg', ship, None, 0, 0, cost, parts, label) per fielded ship: the bundles of the module docstring. parts are
    'item' and 'hull' candidates; packages of fewer than two parts are left out (a single step is a candidate already)."""
    rules = data.settings['rules']
    out = []
    for ship, (f, p) in state.place.items():
        s = data.ships[ship]
        if not s.ready:
            continue
        def items(step, secs):
            parts = []
            for u in state.on[ship]:
                it = state.item(u); t = it.type; L = state.ilvl[u]
                if it.rare or t.rarity == 'reactor' or L is None or u in reserved or (secs and t.section not in secs):
                    continue
                top = min(rules['max_item_level'], t.max_level or rules['max_item_level'])
                T = top if step is None else min(top, L + step)
                c = climb_cost(data, t, L, T) if T > L else None
                if c:
                    parts.append(('item', ship, u, L, T, {'fluid': c[0], 'hyperfluid': c[1]}))
            return parts
        def hull(T):
            L = state.level[ship]
            T = min(T, rules['max_hull_level'])
            if s.industrial or T <= L:
                return []
            cube = hyper = 0
            for n in range(L, T):
                c = data.costs['hull'][s.rarity][s.cls].get(str(n))
                if not c:
                    return []
                cube += c[0]; hyper += c[1]
            return [('hull', ship, None, L, T, {'cube': cube, 'hypercube': hyper})]
        top_hull = rules['max_hull_level']
        bundles = [('items +5', items(5, None)), ('items to the top', items(None, None)),
                   ('defence items to the top', items(None, PKG_SECTIONS['defence'])),
                   ('weapons to the top', items(None, PKG_SECTIONS['weapons'])),
                   ('hull to %d' % top_hull, hull(top_hull)),
                   ('hull +10, items +5', hull(state.level[ship] + 10) + items(5, None)),
                   ('hull to %d, items to the top' % top_hull, hull(top_hull) + items(None, None))]
        seen = set()
        for label, parts in bundles:
            sig = tuple((q[0], q[2], q[4]) for q in parts)
            if not parts or sig in seen or (len(parts) < 2 and not (parts[0][0] == 'hull' and parts[0][4] - parts[0][3] > 10)):
                continue
            seen.add(sig)
            cost = {}
            for q in parts:
                for r, v in q[5].items():
                    cost[r] = cost.get(r, 0) + v
            out.append(('pkg', ship, None, 0, 0, cost, parts, '%s: %s' % (ship, label)))
    return out


F1_TOL = 1e-6          # fleet1_keeps_defence: how much less tough a Fleet 1 ship may get (rounding; search.F1_TOL)


def just_moves(x, y, bought, trade, moved):
    """A fit that only moves items about: it buys no levels (bought: the levels it buys), the spare x and the fitted y
    have the same score, and x trades with y (better in one stat, worse in another) or came off another ship earlier in
    the run (moved). Such a fit needs its fleet's min_gain, as a move between ships does in optimize (Dec 13: 33 of the
    morning's 59 fits were such, lines 8-12 handing Dione CG and Enceladus CG between Puck and Athena for +0.02-0.03%,
    after optimize had placed them). A fit that buys levels, brings a higher score or puts in a spare strictly better
    than the fitted item needs no minimum: what it is worth grows with the levels after it (zero-gain promotions)."""
    return bought <= 0 and (x.score or 0) == (y.score or 0) and (trade or moved)


def relevels(x, y, a, T, L):
    """A fit, or a move from the spares, that levels x (from a to T) to stand in for y at level L of the same score,
    while y goes to the spares with its levels: x starts below L, so the Fluid first buys back levels y already has.
    It needs its fleet's min_gain, as just_moves does (Dec 24: 41 of the Dec 22 list's 436 lines, 115k of its 239k
    Fluid, re-levelled an epic or legendary of the same score for +0.001-0.56%: Morskoy Tsar CG 1 -> 10 for Chernebog
    CG 10 six times on Tigris Lv30 and the Vidas, Triton NA for Lelia NA four times; the Dec 13 list had swapped
    Chernebog CG in for Morskoy Tsar CG on the same ships the same way). A higher score (a legendary for an epic) is
    not this: the zero-gain promotion rule holds for it."""
    return a is not None and T is not None and T > a and a < (L or 0) and (x.score or 0) == (y.score or 0)


def _apply(state, c, back=False, was=None, search=None):
    """Make candidate c on the state, or take it back (back; was: what making it returned). Returns {uid: the Item a
    conversion replaced}: taking it back puts that same Item back, so trying a conversion leaves data.items as it was.
    A hull move ('ship') needs the Search (search) and returns {'rec': its undo record, 'benched': [(uid, the hull to
    the bench it came off)]}, or None if it isn't allowed now."""
    if c[0] == 'pkg':
        out = {}
        for q in (reversed(c[6]) if back else c[6]):
            out.update(_apply(state, q, back, was))
        return out
    what, ship, u, a, b = c[:5]
    v = a if back else b
    if what == 'ship':                          # levelled first: the fill sees the hull's energy at its new level
        if back:
            for x, n in reversed(was['benched']):
                state.move_item(x, n)
            search._undo_hull(state, was['rec'])
            state.level[ship] = a
            return {}
        state.level[ship] = b
        rec = search._hull_apply(state, c[6][0], wafers=False)
        if rec is None:
            state.level[ship] = a
            return None
        benched = []
        for n in rec[1]:                        # a hull gone to the bench holds nothing: its items to the spares
            if n not in state.place:
                for x in list(state.on[n]):
                    state.move_item(x, 'spare')
                    benched.append((x, n))
        return {'rec': rec, 'benched': benched}
    if what == 'move':                        # v in (to level b), u out to where v was (a swap with a ship)
        x, src = c[6][0], c[6][3]
        if back:
            state.ilvl[x] = a
            state.move_item(x, src)
            if u is not None:
                state.move_item(u, ship)
        else:
            if u is not None:
                state.move_item(u, src)
            state.move_item(x, ship)
            state.ilvl[x] = b
    elif what == 'fit':
        x = c[6][0]
        state.move_item(x, 'spare' if back else ship)
        state.move_item(u, ship if back else 'spare')
        state.ilvl[x] = v
    elif what == 'convert':
        old, new = c[6]
        replaced = state.data.items[u]
        state.data.items[u] = ((was or {}).get(u) or Item(u, old, v)) if back else Item(u, new, v)
        state.ilvl[u] = v
        return {} if back else {u: replaced}
    elif what == 'item':
        state.ilvl[u] = v
    else:
        state.level[ship] = v
    return {}


def _affordable(cost, left):
    for r, v in cost.items():
        if v <= 0:
            continue
        have = left.get(r, 0) + (left.get(COMMON, 0) if r in ALLOY.values() else 0)
        if v > have + 1e-9:
            return False
    return True


def _price(cost, budget):
    """Share of the budgets a candidate uses; a refund (negative cost) doesn't lower it. A resource you gave no budget
    for but got back from conversions counts as if the budget were 1."""
    p = 0.0
    for r, v in cost.items():
        if v <= 0:
            continue
        p += v / max(budget.get(r, 0) + (budget.get(COMMON, 0) if r in ALLOY.values() else 0), 1)
    return p


def _spend(cost, left):
    for r, v in cost.items():
        if r in ALLOY.values() and v > 0:
            own = min(v, max(left.get(r, 0), 0))
            left[r] = left.get(r, 0) - own
            left[COMMON] = left.get(COMMON, 0) - (v - own)
        else:
            left[r] = left.get(r, 0) - v


def hull_weights(data, ranks):
    """Ship name -> factor on its candidates' gain, from the hull standings of out/ship_ranks.json."""
    up = data.settings['upgrades']
    favor = float(up.get('rank_favor', 0.0)) if ranks else 0.0
    low = float(up.get('rank_unranked', 0.1))
    return {n: 1 + 2 * favor * (ranks.get(s.hull, {}).get('standing', low) - 0.5) for n, s in data.ships.items()}


def replay(data, state, L):
    """Put a line of out/upgrades.json into the state (not the data files). False if its ship has no such item."""
    if L['kind'] == 'hull':
        state.level[L['ship']] = L['to']
        return True
    if L['kind'] == 'ship':                     # the hulls to their places (to the bench: items to the spares), the fill
        for n, v in L['places'].items():
            if v is None:
                state.place.pop(n, None)
                for x in list(state.on[n]):
                    state.move_item(x, 'spare')
            else:
                state.place[n] = tuple(v)
        state.level[L['ship']] = L['to']
        for name, lv in L.get('filled', []):
            x = next((x for x in state.on['spare'] if state.item(x).type.name == name and state.ilvl[x] == lv), None)
            if x is None:
                return False
            state.move_item(x, L['ship'])
        return True
    for u in state.on[L['ship']]:
        if state.item(u).type.name == L['item'] and state.ilvl[u] == L['from']:
            if L['kind'] == 'convert':
                data.items[u] = Item(u, data.catalog[L['into']], L['to'])
            state.ilvl[u] = L['to']
            return True
    return False


def value_context(data, ev, state, base, optimize=False):
    """What valuing a candidate needs besides the state: the fleet weights and bases, the Fleet 1 toughness at the start
    (fleet1_keeps_defence with the replays) and, for --optimize's moves, a Search for optimize's rules (from `state`,
    the fleets the plan starts from)."""
    st = data.settings
    fleets = sorted(data.admirals)
    tough = ev.replay if ev.replay is not None and st.get('fleet1_keeps_defence', True) else None
    tough0 = {}
    if tough is not None:
        for n, (h, _) in state.place.items():
            v = tough.tough(state, n) if h == fleets[0] else None
            if v:
                tough0[n] = v
    search = None
    if optimize:
        from .search import Search
        search = Search(data, ev, state.copy())
    return {'W': fleet_weights(st, fleets), 'base': base, 'tough': tough, 'tough0': tough0, 'search': search,
            'first': fleets[0]}


def _move_rules_ok(search, state, ships, rare_before):
    """optimize's rules after a move touching `ships`: energy and gun types, tanks keep their defence, Fleet 1 keeps its
    defence and its better copies, and rares last (only where the move breaks it: a ship that held a rare against the
    rule before keeps it)."""
    for s in ships:
        if s not in state.place:
            continue
        if not search.energy_ok(state, s) or search.tank_violation(state, s):
            return False
        if search.rare_violation(state, s) and not rare_before.get(s):
            return False
    return not (search.f1_short(state, 1) or search.f1_down(state, 1))


def value_of(data, ev, state, c, f, ctx):
    """Candidate c's (gain for its own fleet f, weighted gain, change of each fleet's value, ok) from the state now.
    ok: a fit or a move that sends a Fleet 1 ship's item out of Fleet 1 leaves the ship at least as tough against the
    opponents' fire as at the start, and a move keeps optimize's rules (_move_rules_ok)."""
    W, base, tough, tough0, search = ctx['W'], ctx['base'], ctx['tough'], ctx['tough0'], ctx['search']
    b0 = ev.battle(state)
    if c[0] == 'ship':                          # a hull move: optimize's rules on every ship of the fleets it changes;
        touched = c[6][2]                       # rares last only on the hull moved (a benched one: its items are picked)
        r0 = search.rare_violation(state, c[1])
        was = _apply(state, c, search=search)
        if was is None:
            return 0.0, 0.0, {g: 0.0 for g in b0}, False
        b1 = ev.battle(state)
        ships = [n for n, (h, _) in state.place.items() if h in touched]
        ok = _move_rules_ok(search, state, ships, {n: n != c[1] or r0 for n in ships})
        _apply(state, c, back=True, was=was, search=search)
        return (b1[f] / b0[f] - 1, sum(W[g] * (b1[g] - b0[g]) / base[g] for g in b0 if g in W),
                {g: b1[g] - b0[g] for g in b0}, ok)
    ships = (c[1], c[6][3]) if c[0] == 'move' else (c[1],)
    rb = {s: search.rare_violation(state, s) for s in ships if s in state.place} if c[0] == 'move' and search else {}
    was = _apply(state, c)
    b1 = ev.battle(state)
    ok = True
    leaves = c[0] == 'fit' or (c[0] == 'move' and (c[6][3] == 'spare' or state.place.get(c[6][3], (0,))[0] != ctx['first']))
    if leaves and c[1] in tough0:
        t = tough.tough(state, c[1])
        ok = t is None or t >= tough0[c[1]] * (1 - F1_TOL)
    if ok and c[0] == 'move' and search is not None:
        ok = _move_rules_ok(search, state, ships, rb)
    _apply(state, c, back=True, was=was)
    return (b1[f] / b0[f] - 1, sum(W[g] * (b1[g] - b0[g]) / base[g] for g in b0 if g in W),
            {g: b1[g] - b0[g] for g in b0}, ok)


_VW = {}


def _vinit(folder, dump0, base, optimize):
    import signal
    signal.signal(signal.SIGINT, signal.SIG_IGN)        # Ctrl+C is the main process's: it stops these
    from .data import Data
    from .state import State
    from .model import Evaluator
    from .search import load_dump
    d = Data(folder)
    ev = Evaluator(d)
    st0 = State(d)
    load_dump(st0, dump0)
    _VW.update(d=d, ev=ev, ctx=value_context(d, ev, st0, base, optimize))


def _vjob(job):
    from .state import State
    from .search import load_dump
    dmp, types, items = job
    d, ev, ctx = _VW['d'], _VW['ev'], _VW['ctx']
    for u, name in types.items():                      # conversions picked so far (plan() replaces data.items[u])
        if d.items[u].type.name != name:
            d.items[u] = Item(u, d.catalog[name], dmp['ilvl'][u])
    state = State(d)
    load_dump(state, dmp)
    return [(i, value_of(d, ev, state, c, f, ctx)) for i, c, f in items]


class Valuer:
    """plan()'s candidates valued on `workers` processes: before each pick, every candidate not valued for the line-ups
    now, in parallel (one by one they take hours: after a pick every candidate of that fleet is valued again). lazy N:
    a candidate valued for an earlier line-up of its fleet keeps that value, marked out of date, so plan() values it
    again only if it comes out best; the N best of those (by that value) and every candidate never valued are valued
    now; every `full_every` picks all of them are. lazy 0: the same list as one by one."""

    def __init__(self, data, state, base, optimize, workers, lazy=0, full_every=10):
        import multiprocessing as mp
        from .search import dump
        self.workers, self.lazy, self.full_every = workers, lazy, max(1, full_every)
        self.calls, self.stale, self.types = 0, {}, {}
        self.pool = mp.get_context('spawn').Pool(workers, _vinit, (data.folder, dump(state), dict(base), optimize))

    def __call__(self, cands, cache, at, state):
        from .search import dump
        self.calls += 1
        for k, v in cache.items():
            if k[:-1] not in self.stale or k[-1] >= self.stale[k[:-1]][0]:
                self.stale[k[:-1]] = (k[-1], v)
        miss, seen = [], set()
        for i, (c, kinds, price, f, key) in enumerate(cands):
            if key not in cache and key not in seen:
                seen.add(key)
                miss.append((i, c, f))
        if not miss:
            return
        full = self.lazy <= 0 or self.calls % self.full_every == 0
        now_, old = [], []
        for m in miss:
            (old if not full and cands[m[0]][4][:-1] in self.stale else now_).append(m)
        if old:
            def rank(m):
                price, f, key = cands[m[0]][2:5]
                return (0 if price <= 1e-9 else f, -(self.stale[key[:-1]][1][0] / max(price, 1e-12)))
            old.sort(key=rank)
            now_ += old[:self.lazy]
            for m in old[self.lazy:]:
                g, wg, delta, _, ok = self.stale[cands[m[0]][4][:-1]][1]
                cache[cands[m[0]][4]] = (g, wg, delta, None, ok)      # out of date: valued again if it comes out best
        if not now_:
            return
        n = self.workers * 3
        dmp = dump(state)
        jobs = [(dmp, dict(self.types), now_[k::n]) for k in range(n) if now_[k::n]]
        for res in self.pool.imap_unordered(_vjob, jobs):
            for i, (g, wg, delta, ok) in res:
                cache[cands[i][4]] = (g, wg, delta, at, ok)

    def close(self):
        self.pool.terminate()


def plan(data, ev, state, budget=None, max_steps=200, which='both', log=None, ranks=None, spent=(), base=None,
         fleets=None, optimize=False, workers=0, lazy=0, full_every=10, hulls=True):
    """spent: costs already paid out of the budget (lines kept from an earlier list); base: each fleet's value the
    gains are weighed against (default: now; for kept lines, the value before them, so the order stays the same).
    fleets: only these fleets' ships get candidates (the others stay as they are). optimize: optimize's item moves with
    their levels too (moves()), and with hulls its hull moves (hull_moves()). workers > 1: candidates valued on that
    many processes, lazy and full_every as Valuer."""
    try:
        valuer = None
        if workers and workers > 1:
            b = base or {f: max(ev.fleet_value(state, f), 1e-9) for f in data.admirals}
            valuer = Valuer(data, state, b, optimize, workers, lazy, full_every)
        return _plan(data, ev, state, budget, max_steps, which, log, ranks, spent, base, fleets, optimize, valuer,
                     hulls)
    finally:
        if valuer is not None:
            valuer.close()


def _plan(data, ev, state, budget, max_steps, which, log, ranks, spent, base, fleets, optimize, valuer, hulls=True):
    st = data.settings
    weight = hull_weights(data, ranks or {})
    first = fleet_first(st)
    W = fleet_weights(st, sorted(data.admirals))
    base = base or {f: max(ev.fleet_value(state, f), 1e-9) for f in data.admirals}
    fph = float(st['upgrades'].get('fluid_per_hyperfluid', 4.0))
    cph = float(st['upgrades'].get('cube_per_hypercube', 8.0))
    left = dict(budget) if budget else None
    for cost in spent:
        _spend(cost, left)
    convert = bool(budget) and which != 'hull' and any(budget.get(r) for r in list(ALLOY.values()) + [COMMON])
    prio = {n: W[p[0]] for n, p in state.place.items()} \
        if which != 'hull' and st['upgrades'].get('fit_spares', True) else None
    pkgs = bool(st['upgrades'].get('packages', True))
    def price_of(c):
        if c[0] == 'pkg':
            return sum(price_of(q) for q in c[6])
        cost = c[5]
        if c[0] in ('item', 'fit', 'move'):
            return cost.get('hyperfluid', 0) + cost.get('fluid', 0) / fph
        return cost.get('hypercube', 0) + cost.get('cube', 0) / cph
    all_fleets = sorted(data.admirals)                 # `fleets`: the ones --fleets lets change (None: all)
    now = lambda: tuple(ev.lineup_id(state, h) for h in all_fleets)
    TH = {f: float(st.get('min_gain', {}).get(str(f), 0.0)) for f in all_fleets}   # optimize's, for just_moves
    THH = {f: float(st.get('min_gain_hull_move', {}).get(str(f), 0.0)) for f in all_fleets}   # and for hull moves
    ctx = value_context(data, ev, state, base, optimize)
    hsearch = ctx['search'] if hulls else None
    def value(c, f):
        """c's gain for its own fleet and weighted, what it changes in each fleet's value, from the state now; the
        line-ups then; and whether it keeps the rules (value_of)."""
        g, wg, delta, ok = value_of(data, ev, state, c, f, ctx)
        return g, wg, delta, now(), ok
    # fleet_first: a higher fleet may lose less than 0.01% for a lower one's pick, counted from its value when it last
    # had a pick (or at the start), so those small losses add up
    ref = dict(ev.battle(state))
    picks = []
    cache = {}
    came_off = {}                             # uid -> the ship a fit took it off (it waits in spare for a later fit)
    dead = set()                              # trade fits that lost for their own fleet: not fought again
    trade = lambda c: c[0] == 'fit' and c[6][3:] == ('trade',)
    for step in range(max_steps):
        if prio is not None:
            prio = {n: W[p[0]] for n, p in state.place.items()}
        cands = []
        for c in candidates(data, state, convert, prio, pkgs, came_off, fleets, optimize, hsearch):
            kinds = {q[0] for q in c[6]} if c[0] == 'pkg' else {c[0]}
            if which != 'both' and kinds != {which} and not (which == 'item' and kinds <= {'item', 'convert', 'fit'}):
                continue
            cost = c[5]
            if left is not None:
                if not _affordable(cost, left):
                    continue
                price = _price(cost, budget)
            else:
                price = price_of(c)
            if price <= 0:
                if c[0] not in ('fit', 'move', 'ship'):
                    continue
                price = 1e-9                    # free: before anything that costs
            f = c[6][1] if c[0] == 'ship' else state.place[c[1]][0]
            key = (c[0], c[1], c[2], c[3], c[4], c[6][1].name if c[0] in ('convert', 'fit') else
                   (c[6][0], c[6][3]) if c[0] == 'move' else c[6][0] if c[0] == 'ship' else
                   tuple((q[0], q[2], q[3], q[4]) for q in c[6]) if c[0] == 'pkg' else None,
                   tuple(ev.lineup_id(state, h) for h in c[6][2]) if c[0] == 'ship' else ev.lineup_id(state, f))
            if trade(c) and key[:-1] in dead:
                continue
            cands.append((c, kinds, price, f, key))
        at, cur = now(), ev.battle(state)
        if valuer is not None:
            valuer(cands, cache, at, state)
        while True:
            best = None
            for c, kinds, price, f, key in cands:
                if key not in cache:            # valued once per line-up of its own fleet (the winner again below)
                    cache[key] = value(c, f)
                g, wg, delta, _, ok = cache[key]
                if trade(c) and (g if first else wg) <= 0:
                    dead.add(key[:-1])
                if not ok:
                    continue
                if c[0] == 'fit' and (just_moves(c[6][1], state.item(c[2]).type, c[4] - c[3], trade(c),
                                                 c[6][0] in came_off) or
                                      relevels(c[6][1], state.item(c[2]).type, c[3], c[4], c[6][2])) and g < TH[f]:
                    continue
                if c[0] == 'move' and c[2] is not None and c[6][3] == 'spare' and \
                        relevels(c[6][1], state.item(c[2]).type, c[3], c[4], c[6][2]) and g < TH[f]:
                    continue                    # levels bought back on a stand-in of the same score
                if c[0] == 'move' and c[4] == c[3] and (c[6][3] != 'spare' or c[6][0] in came_off) and g < TH[f]:
                    continue                    # a move between ships that buys nothing: optimize's min_gain
                if c[0] == 'ship' and c[4] == c[3] and g < THH[f]:
                    continue                    # a hull move that buys no levels: optimize's min_gain_hull_move
                fav = weight[c[1]] if kinds == {'hull'} else 1.0      # the ranking steers hull level-ups only
                if first:                       # by fleet (free fits first), then its own fleet's gain per price
                    if g <= 0 or any((cur[h] + delta[h] - ref[h]) / base[h] <= -SHIFT_TOL for h in ref if h < f):
                        continue
                    ratio = (-(0 if price <= 1e-9 else f), g * fav / price)
                else:
                    if wg <= 0:
                        continue
                    ratio = wg * fav / price
                if best is None or ratio > best[0]:
                    best = (ratio, c, g, wg, f, key)
            if best is None or cache[best[5]][3] == at:
                break
            cache[best[5]] = value(best[1], best[4])   # valued before another fleet changed: again, then choose again
        if best is None:
            break
        _, c, g, wg, f, _ = best
        if c[0] == 'pkg':                       # its parts one by one, each with what it adds after the ones before
            if left is not None:
                _spend(c[5], left)
            for q in c[6]:
                b0 = ev.battle(state)
                t0 = state.item(q[2]).type if q[2] is not None else None
                _apply(state, q)
                b1 = ev.battle(state)
                picks.append({'kind': q[0], 'ship': q[1], 'item': t0.name if t0 else None, 'score': t0.score if t0 else None,
                              'into': None, 'from': q[3], 'to': q[4], 'cost': dict(q[5]), 'fleet': f,
                              'gain': b1[f] / b0[f] - 1, 'wgain': sum(W[h] * (b1[h] - b0[h]) / base[h] for h in b0 if h in W),
                              'package': c[7]})
                if log:
                    log('  %s' % line(picks[-1]))
            b1 = ev.battle(state)
            ref = {h: b1[h] if h >= f else ref[h] for h in ref}
            continue
        before = state.item(c[2]).type if c[2] is not None else None
        was = _apply(state, c, search=hsearch)
        b1 = ev.battle(state)
        ref = {h: b1[h] if h >= f else ref[h] for h in ref}
        if left is not None:
            _spend(c[5], left)
        p = {'kind': c[0], 'ship': c[1], 'item': before.name if before else None,
             'score': before.score if before else None, 'into': c[6][1].name if c[0] == 'convert' else None,
             'from': c[3], 'to': c[4], 'cost': dict(c[5]), 'fleet': f, 'gain': g, 'wgain': wg}
        if c[0] == 'fit':
            p.update(item=c[6][1].name, score=c[6][1].score, out=before.name, out_level=c[6][2],
                     src=came_off.pop(c[6][0], None), trade=trade(c))
            came_off[c[2]] = c[1]
        elif c[0] == 'move':
            src = c[6][3]
            p.update(item=c[6][1].name, score=c[6][1].score, out=before.name if before else None, out_level=c[6][2],
                     src=None if src == 'spare' else src)
            if src == 'spare':
                came_off.pop(c[6][0], None)
                if c[2] is not None:
                    came_off[c[2]] = c[1]
        elif c[0] == 'ship':
            rec, item = was['rec'], lambda x: [state.item(x).type.name, state.ilvl[x]]
            benched = {}
            for x, n in was['benched']:
                benched.setdefault(n, []).append(item(x))
            for x, _ in rec[2]:
                came_off.pop(x, None)
            p.update(move=c[6][0][0], places={n: list(state.place[n]) if n in state.place else None for n in rec[1]},
                     was={n: list(v) if v else None for n, v in rec[1].items()},
                     filled=[item(x) for x, _ in rec[2]], benched=benched,
                     others={h: b1[h] / cur[h] - 1 for h in c[6][2] if h != f})
        elif c[0] == 'convert' and valuer is not None:
            valuer.types[c[2]] = c[6][1].name
        picks.append(p)
        if log:
            log('  %s' % line(picks[-1]))
    return picks


def amounts(cost):
    """'150 weapon alloy, 117 Fluid back'"""
    return ', '.join('%s %s%s' % (format(abs(round(v)), ','), LABEL[r], ' back' if v < 0 else '')
                     for r, v in cost.items() if round(v))


def move_out(p):
    """What a move puts in the item's place: 'Perun PL 10, which goes to Kaunuzoth' (a swap with a ship), 'Mokosh SG 10'
    (to the spares) or 'an empty slot'."""
    if not p.get('out'):
        return 'an empty slot'
    out = item_label(p['out'], p.get('out_level'))
    return '%s, which goes to %s' % (out, p['src']) if p.get('src') else out


def _where(v):
    return 'Fleet %d %s' % tuple(v) if v else 'the bench'


def ship_text(p):
    """A hull move of upgrades --optimize: 'Troy (Fleet 2 Front 1) and Lura (Fleet 3 Main 2) trade places', 'Grim
    Eclipse 1 → 30 from the bench to Fleet 3 Front 1, for Ophion Lv30, which goes to the bench (its items to the
    spares); it takes Proteus QA 10, Leo GC 10 from the spares'."""
    n, was, now = p['ship'], p['was'], p['places']
    lv = ' %d → %d' % (p['from'], p['to']) if p['to'] != p['from'] else ''
    others = [x for x in was if x != n]
    if p['move'] == 'hswap':
        o = others[0]
        return '%s%s (%s) and %s (%s) trade places' % (n, lv, _where(was[n]), o, _where(was[o]))
    if p['move'] == 'hmove':
        return '%s%s from %s to %s' % (n, lv, _where(was[n]), _where(now[n]))
    t = '%s%s from the bench to %s' % (n, lv, _where(now[n]))
    for o in others:
        if now.get(o):
            t += ', %s moves on to %s' % (o, now[o][1])
        else:
            t += ', for %s, which goes to the bench%s' % (o, ' (its items to the spares)' if p.get('benched', {}).get(o) else '')
    if p.get('filled'):
        t += '; it takes %s from the spares' % ', '.join(item_label(x, l) for x, l in p['filled'])
    return t


def line(p):
    if p['kind'] == 'ship':
        gains = ', '.join('Fleet %d %+.2f%%' % (h, g * 100) for h, g in
                          [(p['fleet'], p['gain'])] + sorted((int(h), g) for h, g in (p.get('others') or {}).items()))
        return '%s (hull move): %s (%s)' % (ship_text(p), gains, amounts(p['cost']) or 'free')
    if p['kind'] == 'fit':
        what = '%s %s %d%s from %s, for %s (fit)' % (p['ship'], p['item'], p['from'],
                                                        ' → %d' % p['to'] if p['to'] != p['from'] else '',
                                                        p.get('src') or 'spare', item_label(p['out'], p['out_level']))
    elif p['kind'] == 'move':
        what = '%s %s from %s, for %s (move)' % (p['ship'], item_label(p['item'], p['from']) if p['from'] == p['to'] else
                                                 '%s → %d' % (item_label(p['item'], p['from']), p['to']),
                                                 p.get('src') or 'spare', move_out(p))
    elif p['kind'] == 'convert':
        what = '%s %s %d → %s %d (convert)' % (p['ship'], p['item'], p['from'], p['into'], p['to'])
    elif p['kind'] == 'item':
        what = '%s %s %d → %d' % (p['ship'], p['item'], p['from'], p['to']) + (' (score %s)' % p['score'] if p.get('score') else '')
    else:
        what = '%s %d → %d' % (p['ship'], p['from'], p['to'])
    return '%s: Fleet %d %+.2f%% (%s)%s' % (what, p['fleet'], p['gain'] * 100, amounts(p['cost']) or 'free',
                                          ' [package %s]' % p['package'] if p.get('package') else '')


def merge(picks):
    """Consecutive picks of the same item or hull become one line."""
    out = []
    for p in picks:
        q = out[-1] if out else None
        if q and q['kind'] == p['kind'] and p['kind'] in ('item', 'hull') and q['ship'] == p['ship'] \
                and q['item'] == p['item'] and q['to'] == p['from'] and q.get('package') == p.get('package'):
            q['to'] = p['to']
            q['gain'] = (1 + q['gain']) * (1 + p['gain']) - 1
            q['wgain'] += p['wgain']
            for r, v in p['cost'].items():
                q['cost'][r] = q['cost'].get(r, 0) + v
        else:
            out.append({k: (dict(v) if isinstance(v, dict) else v) for k, v in p.items()})
    return out
