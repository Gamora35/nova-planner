"""The search for better fittings and line-ups.

Moves it tries:
- swap two items of the same section and size between any two ships, or with the spares (items on benched hulls count
  as spares);
- put a spare item into an empty slot;
- swap two hulls' positions (within a fleet or between fleets, flagship included), move a hull to an empty position,
  bring a benched hull into a position (the one there goes to the bench), or shift a hull into an empty position of its
  fleet so a benched one can take its place. Items travel with their hull; a hull arriving without items is filled
  from the spares.

Every move must keep slot sizes, energy, leadership caps and the classes each admiral slot takes. Tanks keep their
defence (tanks_keep_defence, on unless false; the user, Dec 6): a ship in the front row holds at least as many
defensive items of each section and size as it had at the start (defensive(): armor, engines, units without accuracy,
defending wafers), so it trades defence for defence but never for fire control or a damage wafer. The replays' fights
end too soon for a tank to die (Dec 6: Fleet 1 lost no ship in them, while Crescent died in 5 of the 8 reports and
Hunter in 6), so the fight alone would sell a tank's defence for a little more damage. Fleet 1 keeps its defence too
(fleet1_keeps_defence, on unless false; the user, Dec 9): a Fleet 1 ship one of whose items (as data/ has them) now sits
outside Fleet 1, on a lower fleet's ship, in the spares or on the bench, must be at least as tough against the
opponents' fire (duel.Planner.tough) as it is now; and once any item of Fleet 1 sits outside it (not on its own hull
gone to another fleet), every Fleet 1 ship must. Counted by the item's first ship, so an item can't leave through
another Fleet 1 ship (Hunter to Pyxis to Mycenae), and no other Fleet 1 ship can make up for it: the Dec 9 23:14 plan
gave Hunter's Cycad AKS 22 to Mycenae for a 15 and Kthaw'keth's White Elm QA 24 to Hunter (Hunter +1%, Kthaw'keth
-5%); the 01:40 one gave Crescent's Damage Boost wafer to Mycenae for a Guided Shield Break, whose overload cuts
Crescent's shield 25%, and Kthaw'keth's Mensa ALS 15 to Crescent (Kthaw'keth -0.46%). With nothing gone, moves within
Fleet 1 are free. While an item of Fleet 1 sits outside it, no Fleet 1 ship may hold a lower level of the same item
(f1_down, Dec 14): the better copy in its place costs Fleet 1 nothing, and the 16:51 plan gave Crescent's Chirico QA 15
to Agony Hecate for its QA 10 (Fleet 1 -0.010%, too little to count; Crescent still tougher than at the start through a
Ficus ALS 20). The Dec 9 plan gave Zeus's
Horologium QA 13, Argo Lv80 #1's Hydra QA 25, Kthaw'keth Lv70's White Elm QA 24, Hunter's Cycad AKS 22 and
Mechanical's Sculptor QA 13 to Fleet 2 for weaker ones: worth 0-0.025% each to Fleet 1 in the replays, where every
Fleet 1 ship lives to the end, while those ships died in 5-8 of the 9 fights since Nov 28. With fleet_first (on
unless false in settings.json) the fleets count in order: a move is kept when the highest-ranked fleet it changes by
0.01% or more gains, and a fleet gains at least its min_gain (min_gain_hull_move for hull moves), whatever the fleets
below lose; so Fleet 1 takes the items and hulls that make it stronger from Fleets 2-5. "Changes" counts from each
fleet's value as last counted (State.ref, data.recount), not from the move before: changes too small to count add up,
so Fleet 1 can't lose 0.009% a move, move after move. Otherwise a move is kept when the fleets it touches gain by
fleet_weights, the touched fleet it helps most gains at least that fleet's min_gain, and, with protect_higher_fleets,
no higher-ranked fleet loses. With protect_own_strength (on by default, and only with protect_higher_fleets), a fleet
whose own strength (its damage with the other fleets as at the start) drops while a lower-ranked fleet's rises needs
the lower fleets to gain at least the damage it loses (Fleet 1 at 10x Fleet 2: Fleet 1 -1% needs Fleet 2 +10%), so
Fleet 1 can't give its tanks' armor to Fleets 2-3 just because they would then soak fire for it longer; it holds for
every move and for every kick-and-climb trial. Rares last: a rare stays fitted only if no epic or legendary of that
section and size is spare or energy is short even with a spare reactor in place of a unit. A hull brought in without
items gets the spares that score best by their stats (as refits rank them); the fight judges the move.

The ship ranking (out/ship_ranks.json) plays no part here: fittings and line-ups go by the simulated damage alone, and
the ranking only steers which hulls upgrades levels.

Refits (settings.json refits, on unless false): at each point where no single move helps, every fielded ship is
offered the best items for a whole section at once (armor, units, weapons, armor+units+engine, everything) from the
spares and from lower-ranked fleets, judged together: a tank gains little from one better plate, and much from a full
set that keeps it alive to the end. Then the two best refits of different ships in one fleet are tried together, since
a tank that lives longer also lets its fleet's damage dealers fire longer. "Best" is by the items' stats (each as a
share of the best item of that slot size); the fight simulation judges the result like any move.

pool_fill() (optimize runs it first): Fleet 1 picks first from all the items, then Fleet 2 from what is left, and so
on; each slot of a fleet is judged against the best level of every item kind free to take, and each slot's best is
kept in turn, the biggest gain first (pool_candidates, FillJudge for the workers).

hill_climb() runs until no move helps (from the current fleets that takes hours; Search.report gets the state so far
every REPORT_EVERY s). Workers climbing from the same fleets split the first pass between them (part). explore_worker()
then keeps kicking the result with a few random moves and climbing again, keeping the best: that is the part that runs
as long as you let it. prune() undoes the changes that are worth little before a plan is written, as long as no fleet
ends up its min_gain or more below the plan in all; then better_copies() puts Fleet 1's better copies back (f1_repair)
and gives a fleet ship the spares' higher level of an item it holds lower, Fleet 1 first (no fight: same item, same
slot).
"""
import random, time, zlib
from .data import fleet_first, fleet_weights, top_change, recount, SHIFT_TOL
from .model import LRU

EPS = 1e-12
REPORT_EVERY = 300  # s: how often a climb that keeps moves sends its state so far (Search.report)
LOSS_TOL = 1e-4     # protect_higher_fleets: a higher fleet losing less than 0.01% (the shared fight shifting) doesn't count
F1_TOL = 1e-6      # fleet1_keeps_defence: how much less tough a Fleet 1 ship may get (rounding)
TOUGH_GAIN = 0.002  # a move no fight counts is kept if it makes a tank this much tougher against the opponents' fire


# ---------------------------------------------------------------- tanks keep their defence (tanks_keep_defence)
DEF_WAFER = ('armor_pct', 'shd_pct', 'res_pct', 'hp_pct')     # a wafer's effects that defend (raised); dmg_taken*: lowered


def defensive(t):
    """An item that defends: armor and engines; a unit without accuracy (resistance, shield, HP, evasion, a reactor);
    a wafer whose effect is armor, shield, resistance, HP or damage taken. Weapons, fire control (accuracy) and damage
    wafers attack; a wafer with no fight effect (maintenance, command) is neither."""
    if t.section in ('Armor', 'Engine'):
        return True
    if t.section == 'Units':
        return 'acu' not in t.per_level and 'acu' not in t.fixed
    if t.section == 'Wafer':
        return any((k in DEF_WAFER and v > 0) or (k.startswith('dmg_taken') and v < 0) for k, v in t.effects.items())
    return False


def is_tank(state, ship):
    p = state.place.get(ship)
    return p is not None and p[1].startswith('Front')


def tank_floor(start):
    """{ship: {(section, size): its defensive items at the start}}: what a ship in the front row keeps at least."""
    fl = {}
    for n, uids in start.on.items():
        if n == 'spare':
            continue
        for u in uids:
            it = start.item(u)
            if defensive(it.type):
                k = fl.setdefault(n, {})
                k[it.key] = k.get(it.key, 0) + 1
    return fl


def tank_short(state, ship, floor):
    """[(section, size, short by)] where ship, in the front row, holds fewer defensive items than floor gives it."""
    fl = floor.get(ship)
    if not fl or not is_tank(state, ship):
        return []
    have = {}
    for u in state.on[ship]:
        it = state.item(u)
        if defensive(it.type):
            have[it.key] = have.get(it.key, 0) + 1
    return [(k[0], k[1], n - have.get(k, 0)) for k, n in sorted(fl.items()) if have.get(k, 0) < n]


def tank_breaks(data, start, state):
    """['Crescent: 1 defensive Units M short', ...]: the tanks of state with less defence than at start (tanks_keep_defence;
    [] with it off)."""
    if not data.settings.get('tanks_keep_defence', True):
        return []
    fl = tank_floor(start)
    return ['%s: %d defensive %s %s short' % (n, k, s, z) for n in sorted(state.place)
            for s, z, k in tank_short(state, n, fl)]


class Search:
    def __init__(self, data, ev, start, rng=None):
        self.data, self.ev, self.start = data, ev, start
        st = data.settings
        self.fleets = sorted(data.admirals)
        self.first = fleet_first(st)
        self.W = fleet_weights(st, self.fleets)
        self.TH = {f: float(st['min_gain'][str(f)]) for f in self.fleets}
        self.THH = {f: float(st['min_gain_hull_move'][str(f)]) for f in self.fleets}
        self.protect = st.get('protect_higher_fleets', True)
        self.own_rule = self.protect and st.get('protect_own_strength', True)
        self._own = LRU(40000)
        self.rares_last = st.get('rares_last', True)
        self.tank_floor = tank_floor(start) if st.get('tanks_keep_defence', True) else {}
        # tanks' toughness against what the opponents shoot (duel.threat_of): with the replays and tank_toughness
        self.planner = ev.replay if st.get('tank_toughness', True) else None
        # fleet1_keeps_defence: each Fleet 1 ship's items and toughness at the start (needs the replays' fire)
        self.f1_items, self.f1_tough = {}, {}
        self.tough_of = ev.replay
        if st.get('fleet1_keeps_defence', True) and ev.replay is not None:
            for n, (f, _) in start.place.items():
                v = ev.replay.tough(start, n) if f == self.fleets[0] else None
                if v:
                    self.f1_items[n], self.f1_tough[n] = tuple(start.on[n]), v
        # (item, its first ship) of Fleet 1's items: one of them outside Fleet 1 binds every Fleet 1 ship
        self.f1_all = tuple((u, n) for n, uids in self.f1_items.items() for u in uids)
        # (item, its first ship) of all of Fleet 1, for f1_down (no fight needed, so with or without the replays)
        self.f1_start = tuple((u, n) for n, (f, _) in start.place.items() if f == self.fleets[0] for u in start.on[n]) \
            if st.get('fleet1_keeps_defence', True) else ()
        self.base = {f: max(ev.fleet_value(start, f), 1e-9) for f in self.fleets}
        self.rng = rng or random.Random(1)
        self.accepted = 0
        self.report, self._reported = None, time.time()   # report(state): every REPORT_EVERY s of a climb that keeps moves
        self.kept = None                                  # kept(state): after every move a climb keeps

    # ---------------------------------------------------------------- objective
    def fv(self, state, f):
        """Fleet f's value for the search: its simulated damage."""
        return self.ev.fleet_value(state, f)

    def own(self, state, f):
        """Fleet f's own strength: its damage with the other fleets as at the start (cached by its line-up)."""
        if self.ev.own_mode:                        # the same thing, as the fleets' values are (Evaluator.strengths)
            return max(self.ev.strengths(state)[f], 1e-9)
        k = (f, self.ev.lineup_id(state, f))
        v = self._own.get(k)
        if v is None:
            v = self._own[k] = max(self.ev.own_value(state, f, self.start), 1e-9)
        return v

    def owns(self, state):
        return {f: self.own(state, f) for f in self.fleets}

    def value(self, state):
        """{fleet: value}; with protect_own_strength also 'own': {fleet: own strength}. For the state before a move (its
        own strengths are cached); after the move score() will do, _judge works them out only if it gets that far."""
        self.ev.anchor(state)                 # the replays measure clearly worse moves from here (Evaluator.anchor)
        v = self.score(state)
        if self.own_rule:
            v['own'] = self.owns(state)
        return v

    def objective(self, state):
        return self.weighted(self.score(state))

    def score(self, state):
        """{fleet: value}: what better() compares. With fleet_first each fleet's own strength (Evaluator.strengths: a
        move in one fleet changes no other fleet's score), else the shared fight (one look-up for all fleets)."""
        b = self.ev.battle(state)
        return {f: b[f] for f in self.fleets}

    def weighted(self, sc):
        return sum(self.W[f] * sc[f] / self.base[f] for f in self.fleets)

    def better(self, a, b):
        """Is score b better than a? fleet_first: the highest-ranked fleet that moves by 0.01% or more from a gains (a:
        the values as last counted, recount(), so changes too small to count add up); otherwise the weighted sum rises
        by more than 1e-7."""
        if self.first:
            f, d = top_change(a, b, self.base)
            return f is not None and d > 0
        return self.weighted(b) > self.weighted(a) + 1e-7

    def recount(self, ref, sc):
        """What better() compares the next score with, once sc is kept: fleet_first's reference (data.recount), else sc."""
        return recount(ref, sc, self.base) if self.first else dict(sc)

    def _kept(self, state, after):
        """A move on state is kept, its scores `after`: fleet_first's reference counts it."""
        if self.first:
            state.ref = recount(state.ref or after, after, self.base)

    @staticmethod
    def own_lost(a, b):
        """A fleet's own strength drops while a lower-ranked fleet's rises (it gave items or hulls away), and the lower
        fleets gain less damage than it loses: with Fleet 1 at 10x Fleet 2, Fleet 1 -1% needs Fleet 2 +10%. The shared
        fight can score such a move as a gain for the higher fleet too (the lower one soaks fire for it longer), which
        strips Fleet 1's tanks to turn Fleets 2-3 into tanks."""
        g = {f: b[f] / a[f] - 1 for f in a}
        gave = any(g[f] < -LOSS_TOL and any(g[h] > 1e-6 for h in g if h > f) for f in g)
        return gave and sum(b.values()) < sum(a.values())

    def _judge(self, before, after, fleets, state, hull=False, free=False):
        """before/after: value() of every fleet (a move in one fleet changes the shared fight a little for all).
        fleets: the ones whose line-up the move changes; the fleet it helps most is one of them (the shared fight shifts
        Fleet 1's score a little when Fleet 4 gets stronger, and by Fleet 1's weight that would outrank Fleet 4's own
        gain and hold it to Fleet 1's min_gain). free: a spare goes in (one action, no other ship gives anything up),
        so no min_gain; a higher fleet is still protected. state: as after the move, for its own strengths (worked out
        last: they take a fight per changed fleet). Returns weighted gain if the move is kept, else None.
        fleet_first: the highest-ranked fleet the move changes by 0.01% or more from state.ref (the values as last
        counted) must gain, and the move must give it or a touched fleet its min_gain."""
        fl = self.fleets
        if self.first:
            if not fleets:
                return None
            ref = state.ref or before
            top, d = top_change({f: ref[f] for f in fl}, {f: after[f] for f in fl}, self.base)
            if top is None or d <= 0:
                return None
            th = self.THH if hull else self.TH
            if not free and not any((after[f] - before[f]) / self.base[f] >= th[f] for f in set(fleets) | {top}):
                return None
            if 'own' in before and self.own_lost(before['own'], self.owns(state)):
                return None
            return self.W[top] * d
        g = {f: after[f] / before[f] - 1 if before[f] > 0 else (1.0 if after[f] > 0 else 0.0) for f in fl}
        wg = sum(self.W[f] * (after[f] - before[f]) / self.base[f] for f in fl)
        if wg <= EPS or not fleets:
            return None
        r = max(fleets, key=lambda f: self.W[f] * g[f])
        if not free and g[r] < (self.THH if hull else self.TH)[r]:
            return None
        if self.protect and any(f < r and g[f] < -LOSS_TOL for f in g):
            return None
        if 'own' in before and self.own_lost(before['own'], self.owns(state)):
            return None
        return wg

    def trial_ok(self, before, after):
        """A kick-and-climb trial is kept only if no fleet's own strength went to a lower-ranked one
        (protect_own_strength: the kicks are random moves no rule judged, with fleet_first too) and, with
        protect_higher_fleets and without fleet_first (whose better() ranks the fleets), no fleet loses while a
        lower-ranked fleet gains: without this a plan could trade Fleet 3 for Fleet 4."""
        if self.own_rule and self.own_lost(self.owns(before), self.owns(after)):
            return False
        if not self.protect or self.first:
            return True
        a, b = self.score(before), self.score(after)
        g = {f: b[f] / max(a[f], 1e-9) - 1 for f in self.fleets}
        return not any(g[f] < -LOSS_TOL and any(g[h] > 1e-6 for h in self.fleets if h > f) for f in self.fleets)

    # ---------------------------------------------------------------- helpers
    def in_fleet(self, state, ship):
        return ship in state.place

    def spare_like(self, state, loc):
        return loc == 'spare' or loc not in state.place

    def energy_ok(self, state, ship):
        """Energy left (for a ship in a fleet) and every weapon of a type its slots take."""
        if ship in self.data.ships and self.data.ships[ship].weapon_types and \
                not all(self.data.gun_ok(ship, state.item(u).type) for u in state.on[ship]):
            return False
        return not self.in_fleet(state, ship) or state.energy(ship) >= 0

    def fits(self, state, ship, key):
        """Room for one more item of key (section, size) on ship."""
        sec, z = key
        return sum(1 for u in state.on[ship] if state.item(u).key == key) < self.data.ships[ship].slots[sec][z]

    def rare_violation(self, state, ship):
        """True if ship holds a rare while a spare non-rare of that slot type would fit its energy (and keep a tank's
        defence)."""
        if not self.rares_last or not self.in_fleet(state, ship):
            return False
        e = state.energy(ship)
        for u in state.on[ship]:
            it = state.item(u)
            if not it.rare:
                continue
            for loc, uids in state.on.items():
                if not self.spare_like(state, loc):
                    continue
                for v in uids:
                    x = state.item(v)
                    if x.key == it.key and not x.rare and x.type.rarity != 'reactor' and e - it.energy + x.energy >= 0 \
                            and self.data.gun_ok(ship, x.type) and self.tank_change_ok(state, ship, u, v):
                        return True
        return False

    def tank_violation(self, state, ship):
        """ship sits in the front row with fewer defensive items of some section and size than it had at the start
        (tanks_keep_defence): a tank trades defence only for defence, never for guns, fire control or a damage wafer."""
        return bool(self.tank_floor) and bool(tank_short(state, ship, self.tank_floor))

    def tank_change_ok(self, state, ship, out_u=None, in_v=None, adj=None):
        """For picking candidates (bad() has the last word): taking out_u off ship and putting in_v on (either None)
        doesn't leave a tank below its defence. adj: {key: change} from moves picked already for the same ship."""
        fl = self.tank_floor.get(ship)
        if not fl or not is_tank(state, ship):
            return True
        delta = {}
        for x, sign in ((out_u, -1), (in_v, 1)):
            if x is not None and defensive(state.item(x).type):
                k = state.item(x).key
                delta[k] = delta.get(k, 0) + sign
        for k, dd in delta.items():
            if dd >= 0 or not fl.get(k):
                continue
            have = sum(1 for w in state.on[ship] if state.item(w).key == k and defensive(state.item(w).type))
            if have + (adj or {}).get(k, 0) + dd < fl[k]:
                return False
        return True

    def bad(self, state, ship):
        """ship breaks a fitting rule: rares last, tanks keep their defence, or (any ship) Fleet 1 keeps its defence and
        its better copies."""
        return self.rare_violation(state, ship) or self.tank_violation(state, ship) or bool(self.f1_short(state, 1)) \
            or bool(self.f1_down(state, 1))

    def f1_down(self, state, most=None):
        """fleet1_keeps_defence, by copies: [(Fleet 1 ship, its weaker copy, the better copy outside)] while an item of
        Fleet 1 (by its first ship, not on its own hull gone to another fleet) sits outside Fleet 1, on a lower fleet's
        ship, in the spares or on the bench, and a ship of Fleet 1 holds a lower level of the same item; at most `most`.
        The better copy in the weaker one's place costs Fleet 1 nothing (same item: same slot, energy, gun type, rarity
        and defence), so Fleet 1 never pays a lower fleet this way, however little the fight sees: the Dec 14 plan gave
        Crescent's Chirico QA 15 to Agony Hecate for its QA 10 (Fleet 1 -0.010%, below the 0.01% that counts; Crescent
        3.7% less tough, though still tougher than at the start through a Ficus ALS 20) for Fleet 2 +0.41%."""
        if not self.f1_start:
            return []
        top = self.fleets[0]
        best = {}                                   # item name -> (level, uid) of the best copy gone from Fleet 1
        for u, n in self.f1_start:
            l = state.loc[u]
            if l == n or (state.place.get(l) or (None,))[0] == top or state.ilvl[u] is None:
                continue
            k = state.item(u).type.name
            if state.ilvl[u] > best.get(k, (-1,))[0]:
                best[k] = (state.ilvl[u], u)
        out = []
        if not best:
            return out
        for n, (f, _) in state.place.items():
            if f != top:
                continue
            for v in state.on[n]:
                b = best.get(state.item(v).type.name)
                if b and state.ilvl[v] is not None and state.ilvl[v] < b[0]:
                    out.append((n, v, b[1]))
                    if most and len(out) >= most:
                        return out
        return out

    def f1_repair(self, state):
        """f1_down's better copies back into Fleet 1, each in the place of the weaker copy (which goes where the better
        one was), until none is left: for a plan made before the rule (out/plan.json) and before a plan is written. The
        better copy goes back to its first ship if that holds a lower copy (Crescent's QA 15 back to Crescent, not to
        Mechanical), else in place of the lowest copy in Fleet 1. Returns [(ship, uid in, uid out)]."""
        done = []
        while True:
            d = self.f1_down(state)
            if not d:
                return done
            u = d[0][2]
            opts = [(n, v) for n, v, w in d if w == u]
            n, v = min([x for x in opts if x[0] == self.start.loc[u]] or opts, key=lambda x: state.ilvl[x[1]])
            state.swap_items(u, v)
            if self.rare_violation(state, n) or self.tank_violation(state, n) or self.f1_short(state, 1):
                state.swap_items(u, v)              # can't happen (same item, higher level); never loop on it
                return done
            done.append((n, u, v))

    def better_copies(self, state):
        """Before a plan is written: f1_repair, then a fleet ship that holds a lower level of an item the spares or the
        bench hold higher takes the higher copy, Fleet 1 first, each ship's lowest copy first. Same item, same slot: no
        other ship or fleet changes, so no fight is needed; a swap that breaks a rule is undone. The search's late finds
        and prune leave such gaps: the Dec 14 plan sent a Svetovid PL 11 and a Callisto AMS 11 to the spares while Fleet
        4-5 ships took or kept a 10. Returns [(ship, uid in, uid out)]."""
        done = self.f1_repair(state)
        for f in self.fleets:
            for n in sorted((n for n, p in state.place.items() if p[0] == f), key=lambda n: state.place[n]):
                for v in sorted(state.on[n], key=lambda v: state.ilvl[v] or 0):
                    lv = state.ilvl[v]
                    if lv is None or state.loc[v] != n:
                        continue
                    name = state.item(v).type.name
                    cand = [u for loc, uids in state.on.items() if self.spare_like(state, loc) for u in uids
                            if state.item(u).type.name == name and (state.ilvl[u] or 0) > lv]
                    if not cand:
                        continue
                    u = max(cand, key=lambda u: state.ilvl[u])
                    state.swap_items(u, v)
                    if self.bad(state, n):
                        state.swap_items(u, v)
                    else:
                        done.append((n, u, v))
        return done

    def f1_short(self, state, most=None):
        """fleet1_keeps_defence: [(ship, toughness now, at the start)] of the Fleet 1 ships (as at the start, and still
        in Fleet 1) less tough than at the start while any item of Fleet 1 (not on its own hull gone to another fleet)
        sits outside Fleet 1; at most `most` of them. Checked over all of Fleet 1 whichever ship a move touches, so an
        item can't leave through another Fleet 1 ship and no other Fleet 1 ship can make up for one that left."""
        out = []
        if not self.f1_items:
            return out
        top = self.fleets[0]
        gone = lambda u: (state.place.get(state.loc[u]) or (None,))[0] != top
        if not any(gone(u) and state.loc[u] != n for u, n in self.f1_all):
            return out
        for n in self.f1_items:
            p = state.place.get(n)
            if p is None or p[0] != top:
                continue
            w = self.tough_of.tough(state, n)
            if w is not None and w < self.f1_tough[n] * (1 - F1_TOL):
                out.append((n, w, self.f1_tough[n]))
                if most and len(out) >= most:
                    break
        return out

    def _tanks_before(self, state, locs):
        """{tank: its toughness} of the front-row ships among locs, before a move (_tougher)."""
        if not self.planner:
            return {}
        out = {}
        for l in locs:
            if l != 'spare' and is_tank(state, l):
                v = self.planner.tough(state, l)
                if v:
                    out[l] = v
        return out

    def _tougher(self, state, before, after, tb):
        """tank_toughness: a move the fight turned down, but that costs no fleet anything that counts (none loses 0.01%
        or more from what was last counted; a gain too small for min_gain is fine), makes a tank it touches TOUGH_GAIN
        or more tougher against the opponents' fire (duel.Planner.threat: their mix of kinetic, laser and missile by
        what their fleets really destroyed, accuracy and shield penetration) and no tank it touches less tough. The
        replays end before tanks die, so the fight alone can't tell a resistance unit of the type they shoot from one
        of a type the tank already has plenty of (the user, Dec 6). It never pays a tank's toughness with damage."""
        if not tb:
            return False
        ref = state.ref or before
        if any((after[f] - ref[f]) / self.base[f] <= -SHIFT_TOL for f in self.fleets):
            return False
        up = False
        for n, v in tb.items():
            w = self.planner.tough(state, n) if is_tank(state, n) else None
            if w is None or w < v * (1 - 1e-9):
                return False
            up = up or w >= v * (1 + TOUGH_GAIN)
        return up

    # ---------------------------------------------------------------- item moves
    def item_candidates(self, state):
        """(uid on a fleet ship, other uid) pairs and (fleet ship, key, uid for an empty slot), deduplicated: a swap of
        two fleet ships' items comes once, not from each side."""
        by_key = {}
        for loc, uids in state.on.items():
            spare = self.spare_like(state, loc)
            for u in uids:
                it = state.item(u)
                sig = ('spare' if spare else loc, it.type.name, state.ilvl[u])
                by_key.setdefault(it.key, {}).setdefault(sig, u)
        cands, pairs = [], set()
        for ship, (f, p) in state.place.items():
            if not self.data.ships[ship].ready:
                continue
            seen = set()
            for u in state.on[ship]:
                it = state.item(u)
                mine = (it.type.name, state.ilvl[u])
                if mine in seen:
                    continue
                seen.add(mine)
                for sig, v in by_key.get(it.key, {}).items():
                    if sig[0] == ship or sig[1:] == mine or (min(u, v), max(u, v)) in pairs:
                        continue
                    pairs.add((min(u, v), max(u, v)))
                    cands.append(('swap', u, v))
            for key in set(state.free_slots(ship)):
                key = tuple(key)
                for sig, v in by_key.get(key, {}).items():
                    if sig[0] != ship:
                        cands.append(('fill', ship, v))
        return cands

    def try_item(self, state, c, apply=True):
        """Evaluate one item move; keep it if it passes. Returns weighted gain or None."""
        d = self.data
        if c[0] == 'swap':
            _, a, b = c
            la, lb = state.loc[a], state.loc[b]
            if la == lb:
                return None
            touched = [l for l in (la, lb) if l != 'spare']
            fleets = {state.place[l][0] for l in touched if l in state.place}
            if not fleets:
                return None
            tb = self._tanks_before(state, touched)
            before = self.value(state)                         # every fleet: they share one fight
            state.swap_items(a, b)
            ok = all(self.energy_ok(state, l) for l in touched) and not any(self.bad(state, l) for l in touched)
            wg = None
            if ok:
                after = self.score(state)
                wg = self._judge(before, after, fleets, state, free=self.spare_like(state, la) or self.spare_like(state, lb))
                if wg is None and self._tougher(state, before, after, tb):
                    wg = 0.0
            if wg is None or not apply:
                state.swap_items(a, b)
            else:
                self._kept(state, after)
            return wg
        if c[0] == 'fill':
            _, ship, v = c
            src = state.loc[v]
            key = state.item(v).key
            if src == ship or not self.fits(state, ship, key):
                return None
            fleets = {state.place[l][0] for l in (ship, src) if l in state.place}
            tb = self._tanks_before(state, (ship, src))
            before = self.value(state)
            state.move_item(v, ship)
            ok = self.energy_ok(state, ship) and not self.bad(state, ship) and not (src in state.place and self.bad(state, src))
            wg = None
            if ok:
                after = self.score(state)
                wg = self._judge(before, after, fleets, state, free=self.spare_like(state, src))
                if wg is None and self._tougher(state, before, after, tb):
                    wg = 0.0
            if wg is None or not apply:
                state.move_item(v, src)
            else:
                self._kept(state, after)
            return wg

    # ---------------------------------------------------------------- hull moves
    def bench_tries(self, state):
        """The benched hulls worth bringing into a fleet: all of them that hold items, and of the empty copies of one
        hull only those no other empty copy beats (as high a level, its enhancements among the other's, leadership no
        higher): the beaten one can't do better anywhere. Dec 20 put 52 spare Lv1 copies on the bench (Nebula x7 ...);
        this keeps them from multiplying the hull moves tried."""
        d = self.data
        ready = [b for b in state.bench() if d.ships[b].ready]
        empty = [b for b in ready if not state.on.get(b)]
        on = lambda b: {k for k, v in (d.ships[b].raw.get('enhancements') or {}).items() if isinstance(v, dict) and v.get('enabled')}

        def beats(c, b):
            sc, sb = d.ships[c], d.ships[b]
            return (sc.hull == sb.hull and sc.level >= sb.level and on(c) >= on(b) and sc.leadership <= sb.leadership
                    and (sc.level, len(on(c)), b) > (sb.level, len(on(b)), c))      # of equal copies the first name stays
        return [b for b in ready if state.on.get(b) or not any(beats(c, b) for c in empty if c != b)]

    def hull_candidates(self, state):
        d = self.data
        cands = []
        placed = [n for n in state.place if d.ships[n].ready]
        for i, a in enumerate(placed):
            for b in placed[i + 1:]:
                cands.append(('hswap', a, b))
        for f in self.fleets:
            taken = {p for _, p in state.fleet(f)}
            empty = [p for p in d.positions(f) if p not in taken]
            for p in empty:
                for a in placed:
                    cands.append(('hmove', a, f, p))
            for b in self.bench_tries(state):
                for p in d.positions(f):
                    cands.append(('hin', b, f, p))
                    if p in taken:
                        for q in empty:
                            cands.append(('hshift', b, f, p, q))
        return cands

    def _hull_apply(self, state, c, wafers=True):
        """Apply a hull move; returns an undo record, or None if not allowed. wafers False: a hull brought in from the
        bench gets no wafer from the fill (upgrades --optimize: a wafer is chosen by fights, one per spare wafer; its
        moves fill the slot after)."""
        d = self.data
        cap = lambda f: d.admirals[f]['leadership_cap']
        if c[0] == 'hswap':
            _, a, b = c
            (fa, pa), (fb, pb) = state.place[a], state.place[b]
            if not d.class_ok(fb, pb, d.ships[a].cls) or not d.class_ok(fa, pa, d.ships[b].cls):
                return None
            if fa != fb:
                la, lb = d.ships[a].leadership, d.ships[b].leadership
                if state.leadership(fa) - la + lb > cap(fa) or state.leadership(fb) - lb + la > cap(fb):
                    return None
            state.place[a], state.place[b] = (fb, pb), (fa, pa)
            return ('place', {a: (fa, pa), b: (fb, pb)}, [], {fa, fb})
        if c[0] == 'hmove':
            _, a, f, p = c
            if any(q == p for _, q in state.fleet(f)) or not d.class_ok(f, p, d.ships[a].cls):
                return None
            fa, pa = state.place[a]
            if fa != f and state.leadership(f) + d.ships[a].leadership > cap(f):
                return None
            state.place[a] = (f, p)
            return ('place', {a: (fa, pa)}, [], {fa, f})
        if c[0] in ('hin', 'hshift'):
            b, f, p = c[1], c[2], c[3]
            if not d.class_ok(f, p, d.ships[b].cls):
                return None
            occ = [n for n, q in state.fleet(f) if q == p]
            old = {b: None}
            lead = state.leadership(f) + d.ships[b].leadership
            if c[0] == 'hshift':
                q = c[4]
                if not occ or any(x == q for _, x in state.fleet(f)) or not d.class_ok(f, q, d.ships[occ[0]].cls):
                    return None
                if lead > cap(f):
                    return None
                old[occ[0]] = (f, p)
                state.place[occ[0]] = (f, q)
            else:
                if occ:
                    lead -= d.ships[occ[0]].leadership
                    old[occ[0]] = (f, p)
                    del state.place[occ[0]]
                if lead > cap(f):
                    for n, v in old.items():
                        if v: state.place[n] = v
                    return None
            state.place[b] = (f, p)
            filled = self._fill_from_spares(state, b, wafers) if not state.on[b] else []
            return ('place', old, filled, {f})
        return None

    def _undo_hull(self, state, rec):
        _, old, filled, _ = rec
        for v in reversed(filled):
            state.move_item(v[0], v[1])
        for n, v in old.items():
            if v is None:
                state.place.pop(n, None)
            else:
                state.place[n] = v

    def _fill_from_spares(self, state, ship, wafers=True):
        """Greedy: for each free slot the spare that scores best by its stats (non-rares first; each stat as a share of
        the best item of that slot type, as refits rank them), so bringing a hull in takes one fight, not one per spare
        and slot. Wafers last and by the fight: their worth hangs on the guns, and there are few of them."""
        moved = []
        f = state.place[ship][0]
        score = self._item_scores(state)
        slots = [tuple(k) for k in sorted(state.free_slots(ship), key=lambda k: k[0] == 'Wafer') if wafers or k[0] != 'Wafer']
        for i, key in enumerate(slots):
            best = None
            seen = set()
            short = dict(((s, z), n) for s, z, n in tank_short(state, ship, self.tank_floor)).get(key, 0)
            must_defend = short > 0 and short >= slots[i:].count(key)   # a tank: the free slots left must hold defence
            for loc, uids in list(state.on.items()):
                if not self.spare_like(state, loc) or loc == ship:
                    continue
                for v in uids:
                    it = state.item(v)
                    sig = (it.type.name, state.ilvl[v])
                    if it.key != key or sig in seen or not self.data.gun_ok(ship, it.type) or \
                            (must_defend and not defensive(it.type)):
                        continue
                    seen.add(sig)
                    state.move_item(v, ship)
                    if state.energy(ship) >= 0:
                        worth = self.fv(state, f) if key[0] == 'Wafer' else score.get(v, 0.0)
                        val = (0 if it.rare else 1, worth, it.type.score or 0)
                        if best is None or val > best[0]:
                            best = (val, v, loc)
                    state.move_item(v, loc)
            if best:
                state.move_item(best[1], ship)
                moved.append((best[1], best[2]))
        return moved

    def try_hull(self, state, c, apply=True):
        snap = self.value(state)
        rec = self._hull_apply(state, c)
        if rec is None:
            return None
        if any(self.bad(state, x) for f in rec[3] for x, _ in state.fleet(f)):
            self._undo_hull(state, rec); return None
        after = self.score(state)
        wg = self._judge(snap, after, rec[3], state, hull=True)
        if wg is None or not apply:
            self._undo_hull(state, rec)
        else:
            self._kept(state, after)
        return wg

    # ---------------------------------------------------------------- passes
    def enforce_rares(self, state, log=None):
        """Replace every fitted rare that has a spare epic/legendary option (with a spare reactor if energy is short)."""
        if not self.rares_last:
            return []
        done = []
        while True:
            best = None
            base_obj = self.objective(state)
            for ship in list(state.place):
                for u in list(state.on[ship]):
                    it = state.item(u)
                    if not it.rare:
                        continue
                    for opt in self._rare_options(state, ship, u):
                        self._do_rare(state, ship, u, opt)
                        o = self.objective(state)
                        self._undo_rare(state, ship, u, opt)
                        if best is None or o > best[0]:
                            best = (o, ship, u, opt)
            if best is None:
                break
            o, ship, u, opt = best
            self._do_rare(state, ship, u, opt)
            done.append((ship, state.item(u).label(), state.item(opt[0]).label(), opt[1] is not None, o - base_obj))
            if log:
                log('  rares last: %s: %s -> %s%s' % (ship, state.item(u).label(), state.item(opt[0]).label(),
                                                       ' (with %s for %s)' % (state.item(opt[2]).label(), state.item(opt[1]).label()) if opt[1] is not None else ''))
        return done

    def _rare_options(self, state, ship, u):
        it = state.item(u)
        e = state.energy(ship) - it.energy
        out = []; seen = set()
        spares = [(loc, v) for loc, uids in state.on.items() if self.spare_like(state, loc) for v in uids]
        reactors = [(loc, v) for loc, v in spares if state.item(v).type.rarity == 'reactor']
        for loc, v in spares:
            x = state.item(v)
            if x.key != it.key or x.rare or x.type.rarity == 'reactor' or not self.data.gun_ok(ship, x.type) \
                    or not self.tank_change_ok(state, ship, u, v):
                continue
            sig = (x.type.name, state.ilvl[v])
            if sig in seen:
                continue
            seen.add(sig)
            if e + x.energy >= 0:
                out.append((v, None, None)); continue
            for w in state.on[ship]:
                y = state.item(w)
                if w == u or y.type.section != 'Units' or y.type.rarity == 'reactor':
                    continue
                for _, r in reactors:
                    rx = state.item(r)
                    if rx.type.size == y.type.size and e + x.energy - y.energy + rx.energy >= 0:
                        out.append((v, w, r)); break
        return out

    def _do_rare(self, state, ship, u, opt):
        v, w, r = opt
        state.swap_items(u, v)
        if w is not None:
            state.swap_items(w, r)

    def _undo_rare(self, state, ship, u, opt):
        v, w, r = opt
        if w is not None:
            state.swap_items(w, r)
        state.swap_items(u, v)

    # ---------------------------------------------------------------- refits
    REFIT_GROUPS = (('armor', ('Armor',)), ('units', ('Units',)), ('weapons', ('Weapons',)),
                    ('defence', ('Armor', 'Units', 'Engine')), ('everything', ('Armor', 'Units', 'Engine', 'Weapons')))

    def _item_scores(self, state):
        """uid -> what the item gives now, each stat as a share of the best item of its section and size."""
        from .upgrades import _vec
        vec = {u: _vec(state.item(u).type, state.ilvl[u]) for u in state.loc if state.item(u).type.section != 'Wafer'}
        hi = {}
        for u, v in vec.items():
            k = state.item(u).key
            h = hi.setdefault(k, [0.0] * len(v))
            for i, x in enumerate(v):
                h[i] = max(h[i], x)
        return {u: sum(x / h if h else 0.0 for x, h in zip(v, hi[state.item(u).key])) for u, v in vec.items()}

    def refit_candidates(self, state):
        """('refit', ship, group, moves): moves are ('swap', u, v, home of v, ship) or ('fill', ship, v, home of v), the best
        item from the spares or a lower-ranked fleet for each slot of the group, where it scores higher."""
        if not self.data.settings.get('refits', True):
            return []
        score = self._item_scores(state)
        donors = {}
        for loc, uids in state.on.items():
            rank = 99 if self.spare_like(state, loc) else state.place[loc][0]
            for u in uids:
                if state.item(u).type.section != 'Wafer':
                    donors.setdefault(state.item(u).key, []).append((score.get(u, 0.0), rank, u))
        for v in donors.values():
            v.sort(reverse=True)
        out = []
        for ship, (f, p) in state.place.items():
            if not self.data.ships[ship].ready:
                continue
            for name, secs in self.REFIT_GROUPS:
                used, moves, adj = set(), [], {}       # adj: the change in this ship's defensive items so far (tanks)
                slots = [(u, state.item(u).key) for u in state.on[ship] if state.item(u).type.section in secs]
                slots += [(None, tuple(k)) for k in state.free_slots(ship) if k[0] in secs]
                for u, key in slots:
                    have = score.get(u, -1.0) if u is not None else -1.0
                    for sc, rank, v in donors.get(key, []):
                        if sc <= have + 1e-6:
                            break
                        if v in used or rank <= f or not self.data.gun_ok(ship, state.item(v).type):
                            continue
                        if not self.tank_change_ok(state, ship, u, v, adj) or \
                                not self.tank_change_ok(state, state.loc[v], v, u):
                            continue                    # a tank (this ship or the donor) would give up defence
                        adj[key] = adj.get(key, 0) + defensive(state.item(v).type) - (u is not None and defensive(state.item(u).type))
                        used.add(v)
                        moves.append(('swap', u, v, state.loc[v], ship) if u is not None else ('fill', ship, v, state.loc[v]))
                        break
                if len(moves) >= 2:
                    out.append(('refit', ship, name, moves))
        return out

    def _refit_apply(self, state, moves):
        """Apply moves still valid; returns the undo list and the locations touched, or None if one is stale."""
        done, touched = [], set()
        for m in moves:
            kind, a, v, home = m[:4]
            if state.loc.get(v) != home or (kind == 'swap' and state.loc.get(a) != m[4]):
                self._refit_undo(state, done); return None
            if kind == 'swap':
                if state.loc[a] == home:
                    self._refit_undo(state, done); return None
                touched |= {state.loc[a], home}
                state.swap_items(a, v); done.append(('swap', a, v))
            else:
                if not self.fits(state, a, state.item(v).key):
                    continue
                touched |= {a, home}
                state.move_item(v, a); done.append(('move', v, home))
        return done, touched - {'spare'}

    @staticmethod
    def _refit_undo(state, done):
        for d in reversed(done):
            if d[0] == 'swap':
                state.swap_items(d[1], d[2])
            else:
                state.move_item(d[1], d[2])

    def try_refit(self, state, moves, apply=True):
        """Apply a refit's moves (one ship's, or two ships' in one fleet) and judge them as one move. Returns
        (weighted gain or None, raw weighted change)."""
        tb = self._tanks_before(state, {x for m in moves for x in ((m[4], m[3]) if m[0] == 'swap' else (m[1], m[3]))})
        before = self.value(state)
        r = self._refit_apply(state, moves)
        if r is None:
            return None, None
        done, touched = r
        while done and not all(self.energy_ok(state, l) for l in touched):   # too much energy: drop the last moves
            self._refit_undo(state, [done.pop()])
        if len(done) < 2 or any(self.bad(state, l) for l in touched):
            self._refit_undo(state, done); return None, None
        after = self.score(state)
        fleets = {state.place[l][0] for l in touched if l in state.place}
        raw = sum(self.W[f] * (after[f] - before[f]) / self.base[f] for f in self.fleets)
        free = all(self.spare_like(state, m[3]) for m in moves)
        wg = self._judge(before, after, fleets, state, free=free)
        if wg is None and self._tougher(state, before, after, tb):
            wg = 0.0
        if wg is None or not apply:
            self._refit_undo(state, done)
        else:
            self._kept(state, after)
        return wg, raw

    def refit_pass(self, state, deadline=None, log=None):
        """Each refit once, then the two best of different ships in each fleet together. Returns how many were kept."""
        kept, tried = 0, {}
        for c in self.refit_candidates(state):
            if deadline and time.time() > deadline:
                return kept
            wg, raw = self.try_refit(state, c[3])
            if wg is not None:
                kept += 1; self.accepted += 1
                if log:
                    log('  %+.4f %s' % (wg, describe(state, c)))
                self._progress(state)
            elif raw is not None and c[1] in state.place:
                tried.setdefault(state.place[c[1]][0], []).append((raw, c))
        for f, lst in tried.items():
            lst.sort(key=lambda x: -x[0])
            top = lst[:4]
            for i in range(len(top)):
                for j in range(i + 1, len(top)):
                    a, b = top[i][1], top[j][1]
                    if a[1] == b[1]:
                        continue
                    if deadline and time.time() > deadline:
                        return kept
                    wg, _ = self.try_refit(state, a[3] + b[3])
                    if wg is not None:
                        kept += 1; self.accepted += 1
                        if log:
                            log('  %+.4f %s + %s' % (wg, describe(state, a), describe(state, b)))
                        self._progress(state)
        return kept

    def _progress(self, state):
        if self.kept:
            self.kept(state)
        if self.report and time.time() - self._reported >= REPORT_EVERY:
            self._reported = time.time()
            self.report(state)

    def hill_climb(self, state, deadline=None, log=None, hulls=True, refits=True, part=None):
        """First-improvement passes over all moves in random order until a pass keeps nothing; then the refits, and
        on again while they find something. part (i, n): the first pass tries only the i-th of n shares of the moves
        (by a fixed hash), so n workers climbing from the same fleets split that pass instead of each making all of it;
        the passes after it try every move."""
        if self.first and state.ref is None:
            state.ref = self.score(state)
        while True:
            if self._climb(state, deadline, log, hulls, part) == 0 and not (refits and self.refit_pass(state, deadline, log)):
                return
            part = None
            if deadline and time.time() > deadline:
                return

    def _climb(self, state, deadline=None, log=None, hulls=True, part=None):
        """First-improvement passes over all moves in random order until a pass of all of them keeps nothing (part:
        the first pass tries only its share, see hill_climb). Returns the moves kept in the pass a deadline stopped."""
        while True:
            kept = 0
            cands = self.item_candidates(state)
            if hulls:
                cands += self.hull_candidates(state)
            if part:
                cands = [c for c in cands if zlib.crc32(repr(c).encode()) % part[1] == part[0]]
            self.rng.shuffle(cands)
            cands.sort(key=lambda c: c[0] != 'fill')    # empty slots first: a pass takes minutes, fills are cheap wins
            for c in cands:
                if deadline and time.time() > deadline:
                    return kept
                if c[0] in ('swap', 'fill'):
                    wg = self.try_item(state, c)
                else:
                    if c[0] in ('hswap', 'hmove') and c[1] not in state.place:
                        continue
                    if c[0] == 'hswap' and c[2] not in state.place:
                        continue
                    if c[0] in ('hin', 'hshift') and c[1] in state.place:
                        continue
                    wg = self.try_hull(state, c)
                if wg is not None:
                    kept += 1; self.accepted += 1
                    if log:
                        log('  %+.4f %s' % (wg, describe(state, c)))
                    self._progress(state)
            if kept == 0 and not part:
                return 0
            part = None

    def kick(self, state, n=3):
        """n random allowed moves, whatever they do to the score."""
        done = 0
        cands = self.item_candidates(state)
        self.rng.shuffle(cands)
        for c in cands:
            if done >= n:
                break
            if c[0] == 'swap':
                la, lb = state.loc[c[1]], state.loc[c[2]]
                if la == lb:
                    continue
                state.swap_items(c[1], c[2])
                if all(self.energy_ok(state, l) for l in (la, lb) if l != 'spare') and not any(self.bad(state, l) for l in (la, lb) if l != 'spare'):
                    done += 1
                else:
                    state.swap_items(c[1], c[2])
        if self.rng.random() < 0.3:
            hc = self.hull_candidates(state)
            self.rng.shuffle(hc)
            for c in hc[:50]:
                rec = self._hull_apply(state, c)
                if rec:
                    if any(self.bad(state, x) for f in rec[3] for x, _ in state.fleet(f)):
                        self._undo_hull(state, rec); continue
                    break
        return done

    def prune(self, state, log=None):
        """Undo changes against the start that are worth little, to keep the move list short: each goes back if, with
        every change undone so far, no fleet ends up its min_gain (min_gain_hull_move for a hull move) or more below the
        plan. Judged against the plan, not the step before, so the undos together cost no fleet more than that."""
        start = self.start
        plan = self.score(state)
        while True:
            reverted = False
            changed = [u for u in state.loc if state.loc[u] != start.loc[u]]
            self.rng.shuffle(changed)
            for u in changed:
                if state.loc[u] == start.loc[u]:
                    continue
                home = start.loc[u]
                if self.spare_like(start, home):      # a spare that went in: free, no min_gain to meet
                    continue
                if self.spare_like(state, home):      # its hull is benched now: putting it back only empties a slot
                    continue
                key = state.item(u).key
                cand = [v for v in state.on.get(home, []) if state.item(v).key == key and start.loc[v] != home
                        and not self.spare_like(start, start.loc[v])]
                moves = [('swap', u, v) for v in cand]
                if not cand and home != 'spare' and self.fits(state, home, key):
                    moves.append(('back', u, home))
                for m in moves:
                    if self._revert_if_cheap(state, m, plan):
                        reverted = True; break
            for n in list(state.place):
                a, b = start.place.get(n), state.place.get(n)
                if a is None or a == b:
                    continue
                occ = [m for m, q in state.fleet(a[0]) if q == a[1]]
                c = ('hswap', n, occ[0]) if occ else ('hmove', n, a[0], a[1])
                rec = self._hull_apply(state, c)
                if rec is None:
                    continue
                if self._cheap(plan, self.score(state), hull=True) and \
                        not any(self.bad(state, x) for f in rec[3] for x, _ in state.fleet(f)):
                    reverted = True
                else:
                    self._undo_hull(state, rec)
            if not reverted:
                return

    def _cheap(self, plan, after, hull=False):
        """No fleet its min_gain (min_gain_hull_move for a hull) or more below the plan: the undos so far are cheap."""
        th = self.THH if hull else self.TH
        return all((after[f] - plan[f]) / self.base[f] > -th[f] for f in self.fleets)

    def _revert_if_cheap(self, state, m, plan):
        locs = [state.loc[m[1]], m[2] if m[0] == 'back' else state.loc[m[2]]]
        src = state.loc[m[1]]
        if m[0] == 'swap':
            state.swap_items(m[1], m[2])
        else:
            state.move_item(m[1], m[2])
        ok = all(self.energy_ok(state, l) for l in locs if l != 'spare') and not any(self.bad(state, l) for l in locs if l != 'spare')
        if ok and self._cheap(plan, self.score(state)):
            return True
        if m[0] == 'swap':
            state.swap_items(m[1], m[2])
        else:
            state.move_item(m[1], src)
        return False

    # ---------------------------------------------------------------- pool fill
    def pool_candidates(self, state, f):
        """The item moves the pool fill tries for fleet f: each slot of its ships (its item, or an empty slot) against
        every kind of item free to take, at its highest level: on the spares and benched hulls, in a lower-ranked
        fleet, or on another ship of fleet f (the fleets above have picked theirs and keep them). A lower level of a
        kind never does more on a slot, so only the highest counts: one from outside fleet f (the spares first, then
        the lowest-ranked fleet) and one from another ship of f. Returns [(move, ship)]."""
        outside, inside = {}, {}        # key -> {kind: (rank, uid)}; key -> {kind: [(level, uid, ship)], highest first}
        for loc, uids in state.on.items():
            g = state.place[loc][0] if loc != 'spare' and loc in state.place else None
            if g is not None and g < f:
                continue
            for u in uids:
                it = state.item(u)
                lv = state.ilvl[u] or 0
                if g == f:
                    inside.setdefault(it.key, {}).setdefault(it.type.name, []).append((lv, u, loc))
                else:
                    rank = (lv, 99 if g is None else g)          # highest level; then the spares, the lowest fleet
                    o = outside.setdefault(it.key, {})
                    if it.type.name not in o or rank > o[it.type.name][0]:
                        o[it.type.name] = (rank, u)
        for kinds in inside.values():
            for l in kinds.values():
                l.sort(key=lambda t: -t[0])
        out = []
        for ship, _ in sorted(state.fleet(f), key=lambda t: t[1]):
            if not self.data.ships[ship].ready:
                continue
            slots = [(u, state.item(u).key, state.item(u).type.name, state.ilvl[u] or 0) for u in state.on[ship]]
            slots += [(None, tuple(k), None, -1) for k in set(map(tuple, state.free_slots(ship)))]
            seen = set()
            for u, key, kind, lv in slots:
                if u is not None and (kind, lv) in seen:
                    continue                                    # the same item twice on a ship: once is enough
                seen.add((kind, lv))
                offers = [uid for _, uid in outside.get(key, {}).values()]
                for l in inside.get(key, {}).values():
                    offers += [uid for _, uid, loc in l if loc != ship][:1]
                for v in offers:
                    x = state.item(v)
                    if u is not None and x.type.name == kind and (state.ilvl[v] or 0) <= lv:
                        continue                                # the same kind, no higher: nothing to gain
                    if not self.data.gun_ok(ship, x.type):
                        continue
                    out.append((('swap', u, v) if u is not None else ('fill', ship, v), ship))
        return out

    def pool_fill(self, state, evaluate=None, log=None, passes=10):
        """Fleet 1 picks first from all items, then Fleet 2 from what is left, and so on: for each slot of the fleet's
        ships the best item free to take (pool_candidates) is judged in the fight as any move is (try_item: energy,
        rares last, fleet_first); every slot's best is then kept in turn, the biggest gain first, judged again on the
        fleets as they are by then. The item a slot gives up goes to the ship it took from, and is free for the fleets
        below. Passes per fleet until one keeps nothing or gains the fleet less than a tenth of its min_gain (at most
        `passes`). evaluate(state, moves) -> [gain or None],
        the same moves judged on copies (in parallel); else one by one here. self.fill_safe: the state after the last
        move kept, for a Ctrl+C in the middle of one. Returns the moves kept."""
        if self.first and state.ref is None:
            state.ref = self.score(state)
        evaluate = evaluate or (lambda st, ms: [self.try_item(st, m, apply=False) for m in ms])
        self.fill_safe = state.copy()
        kept_all = 0
        for f in self.fleets:
            v0 = last = self.score(state)[f]
            for k in range(passes):
                t = time.time()
                cands = self.pool_candidates(state, f)
                gains = evaluate(state, [m for m, _ in cands])
                best = {}                                       # slot -> (gain, move, ship)
                for (m, ship), g in zip(cands, gains):
                    if g is None:
                        continue
                    slot = m[1] if m[0] == 'swap' else ('fill', ship, state.item(m[2]).key)
                    if slot not in best or g > best[slot][0]:
                        best[slot] = (g, m, ship)
                kept = 0
                for g, m, ship in sorted(best.values(), key=lambda b: -b[0]):
                    if m[0] == 'swap' and state.loc[m[1]] != ship:
                        continue                                # its item went to another slot meanwhile
                    if m[0] == 'fill' and not self.fits(state, ship, state.item(m[2]).key):
                        continue
                    text = describe(state, m)
                    if self.try_item(state, m) is not None:
                        kept += 1
                        self.fill_safe = state.copy()
                        if log:
                            log('    %s' % text, verbose=True)
                kept_all += kept
                if log:
                    log('  Fleet %d, pass %d: %d moves judged, %d kept; Fleet %d %+.2f%% so far (%.0f s)' % (
                        f, k + 1, len(cands), kept, f, (self.score(state)[f] / v0 - 1) * 100, time.time() - t))
                now = self.score(state)[f]
                if kept == 0 or now < last * (1 + self.TH[f] / 10):
                    break                               # nothing kept, or the pass gained less than a tenth of min_gain
                last = now
        return kept_all


def describe(state, c):
    it = state.item
    if c[0] == 'refit':
        return 'refit %s (%s): %s' % (c[1], c[2], '; '.join('%s from %s' % (it(m[2]).label(), m[3]) for m in c[3]))
    if c[0] == 'swap':
        return 'swap %s (%s) with %s (%s)' % (it(c[1]).label(), state.loc[c[2]], it(c[2]).label(), state.loc[c[1]])
    if c[0] == 'fill':
        return '%s into an empty slot of %s' % (it(c[2]).label(), c[1])
    if c[0] == 'hswap':
        return 'hulls %s and %s trade places' % (c[1], c[2])
    if c[0] == 'hmove':
        return '%s to Fleet %d %s' % (c[1], c[2], c[3])
    if c[0] == 'hin':
        return '%s from the bench to Fleet %d %s' % (c[1], c[2], c[3])
    if c[0] == 'hshift':
        return '%s from the bench to Fleet %d %s, the hull there to %s' % (c[1], c[2], c[3], c[4])
    return str(c)


# ---------------------------------------------------------------- the pool fill's moves judged in parallel
_FILL = {}


def _fill_init(folder):
    import signal
    signal.signal(signal.SIGINT, signal.SIG_IGN)        # Ctrl+C is the main process's: it stops these
    from .data import Data
    from .state import State
    from .model import Evaluator
    d = Data(folder)
    _FILL['s'] = Search(d, Evaluator(d), State(d))


def _fill_judge(job):
    from .state import State
    dmp, ref, moves = job
    s = _FILL['s']
    st = State(s.data)
    load_dump(st, dmp)
    st.ref = dict(ref) if ref else None
    return [s.try_item(st, m, apply=False) for m in moves]


class FillJudge:
    """Search.pool_fill's evaluate: the moves judged on copies of the state by `workers` processes (each loads the data
    of `folder`, as the search's workers do)."""

    def __init__(self, folder, workers):
        import multiprocessing as mp
        self.n = max(1, workers) * 4                    # more parts than processes: they take unequal times
        self.pool = mp.get_context('spawn').Pool(max(1, workers), _fill_init, (folder,))

    def __call__(self, state, moves):
        parts = [moves[i::self.n] for i in range(self.n)]
        dmp, ref = dump(state), state.ref
        res = self.pool.map(_fill_judge, [(dmp, ref, p) for p in parts if p])
        out = [None] * len(moves)
        for i, r in enumerate(res):
            for j, g in enumerate(r):
                out[i + j * self.n] = g
        return out

    def close(self):
        self.pool.terminate()


# ---------------------------------------------------------------- worker for the continuous search
def explore_worker(folder, seed, start_dump, minutes, q, part=None):
    """Runs in its own process: climb, then kick-and-climb until time is up, reporting every new best. The first climb
    from the current fleets takes hours (each pass judges every move), so it sends its state every REPORT_EVERY s;
    stopped (Ctrl+C), it sends the state after the last move it kept, so a stop loses nothing it found.
    start_dump: the fleets to climb from (the plan optimize goes on from), else the data's. part (i, n): this worker's
    share of the first climb's first pass (Search.hill_climb)."""
    last = [start_dump, None]                   # the fleets after the last move kept; the data the climb runs on
    try:
        _explore(folder, seed, start_dump, minutes, q, part, last)
    except KeyboardInterrupt:
        if last[0] is not None:
            from .data import Data
            from .state import State
            from .model import Evaluator
            data = last[1] or Data(folder)          # scored on the data the climb ran on, as the main process does
            st = State(data)
            load_dump(st, last[0])
            q.put(('best', seed, Search(data, Evaluator(data), State(data)).score(st), last[0]))


def _explore(folder, seed, start_dump, minutes, q, part, last):
    from .data import Data
    from .state import State
    from .model import Evaluator
    data = Data(folder)
    last[1] = data
    ev = Evaluator(data)
    start = State(data)
    cur = State(data)
    if start_dump:
        load_dump(cur, start_dump)
    s = Search(data, ev, start, random.Random(seed))
    s.kept = lambda st: last.__setitem__(0, dump(st))
    deadline = time.time() + minutes * 60 if minutes else None
    s.enforce_rares(cur)
    s.report = lambda st: q.put(('best', seed, s.score(st), dump(st)))
    s.hill_climb(cur, deadline, part=part)
    s.report = s.kept = None
    best = cur.copy(); best_sc = s.score(best)
    q.put(('best', seed, best_sc, dump(best)))
    last[0] = None                              # from here each new best is sent as found; a kicked trial isn't one yet
    while not deadline or time.time() < deadline:
        trial = best.copy()
        s.kick(trial, n=s.rng.randint(2, 5))
        s.enforce_rares(trial)
        trial.ref = None                        # the kicked fleets climb from their own values; best's judge the result
        s.hill_climb(trial, deadline)
        sc = s.score(trial)
        ref = best.ref or best_sc
        if s.better(ref, sc) and s.trial_ok(best, trial):
            trial.ref = s.recount(ref, sc)
            best, best_sc = trial, sc
            q.put(('best', seed, best_sc, dump(best)))
        q.put(('tick', seed, best_sc, None))


def dump(state):
    """The state as plain dicts, copied: a multiprocessing Queue pickles what it is given later, on its own thread,
    while the climb goes on changing the state (a report could hold a move that was being tried)."""
    return {'loc': dict(state.loc), 'place': dict(state.place), 'level': dict(state.level), 'ilvl': dict(state.ilvl)}


def load_dump(state, d):
    state.loc = {int(k): v for k, v in d['loc'].items()}
    state.place = {k: tuple(v) for k, v in d['place'].items()}
    state.level = dict(d['level'])
    state.ilvl = {int(k): v for k, v in d['ilvl'].items()}
    state._rebuild()
