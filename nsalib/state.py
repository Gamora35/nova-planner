"""A fleet configuration: which hull sits where, which item sits on which hull, hull and item levels."""
from .data import SECTIONS, SIZES


class State:
    def __init__(self, data, empty=False):
        self.data = data
        self.ref = None                 # fleet_first: the search's fleet values as last counted (data.recount)
        if empty:
            return
        self.loc = dict(data.start_loc)                     # item uid -> ship name or 'spare'
        self.ilvl = {it.uid: it.level for it in data.items}  # item uid -> level
        self.place = {}                                      # ship name -> (fleet, position)
        for s in data.ships.values():
            if s.start_fleet:
                self.place[s.name] = (s.start_fleet, s.start_pos)
        self.level = {s.name: s.level for s in data.ships.values()}
        self._rebuild()

    def _rebuild(self):
        self.on = {n: [] for n in self.data.ships}
        self.on['spare'] = []
        for uid, l in self.loc.items():
            self.on[l].append(uid)

    def copy(self):
        c = State(self.data, empty=True)
        c.loc = dict(self.loc); c.ilvl = dict(self.ilvl); c.place = dict(self.place); c.level = dict(self.level)
        c.on = {k: list(v) for k, v in self.on.items()}
        c.ref = dict(self.ref) if self.ref else None
        return c

    # ---------------------------------------------------------------- queries
    def item(self, uid):
        return self.data.items[uid]

    def fleet(self, f):
        """[(ship name, position)] of fleet f."""
        return [(n, p[1]) for n, p in self.place.items() if p[0] == f]

    def fleet_of(self, ship):
        p = self.place.get(ship)
        return p[0] if p else None

    def bench(self):
        return [n for n in self.data.ships if n not in self.place]

    def clear_bench(self):
        """Every item on a hull outside the fleets to the spares, as the game has it: you take everything off a ship you
        bench. The search may leave items on a hull it benched or swap one onto it; plans list them as going to the
        spares. Returns {hull: [uid]} of what moved."""
        moved = {}
        for n in self.bench():
            for u in list(self.on.get(n, [])):
                self.move_item(u, 'spare')
                moved.setdefault(n, []).append(u)
        return moved

    def energy(self, ship):
        return sum(self.data.items[u].type.energy for u in self.on[ship])

    def used(self, ship):
        u = {s: {z: 0 for z in SIZES} for s in SECTIONS}
        for uid in self.on[ship]:
            t = self.data.items[uid].type
            u[t.section][t.size] += 1
        return u

    def free_slots(self, ship):
        lay = self.data.ships[ship].slots; u = self.used(ship)
        return [(s, z) for s in SECTIONS for z in SIZES for _ in range(lay[s][z] - u[s][z])]

    def leadership(self, f):
        return sum(self.data.ships[n].leadership for n, _ in self.fleet(f))

    def items_sig(self, ship):
        return tuple(sorted((self.data.items[u].type.name, self.ilvl[u]) for u in self.on[ship]))

    def lineup_sig(self, f):
        return tuple(sorted((p, n, self.level[n], self.items_sig(n)) for n, p in self.fleet(f)))

    # ---------------------------------------------------------------- changes
    def move_item(self, uid, dest):
        src = self.loc[uid]
        self.on[src].remove(uid); self.on[dest].append(uid); self.loc[uid] = dest

    def swap_items(self, a, b):
        la, lb = self.loc[a], self.loc[b]
        if la == lb:
            return
        self.move_item(a, lb); self.move_item(b, la)

    # ---------------------------------------------------------------- checks
    def problems(self):
        d = self.data; out = []
        for f in d.admirals:
            seen = {}
            for n, p in self.fleet(f):
                if p in seen:
                    out.append('Fleet %d %s: both %s and %s' % (f, p, seen[p], n))
                seen[p] = n
                if not d.class_ok(f, p, d.ships[n].cls):
                    out.append('Fleet %d %s takes %s, not %s (%s)' % (f, p, d.slot_classes(f, p), d.ships[n].cls, n))
            cap = d.admirals[f]['leadership_cap']
            if self.leadership(f) > cap:
                out.append('Fleet %d leadership %d over its cap %d' % (f, self.leadership(f), cap))
        for n, s in d.ships.items():
            if not s.ready and n in self.place:
                out.append('%s is not ready (no hull_lv1 or base in ships.json): add a readout and run fit-readouts' % n)
            u = self.used(n)
            for sec in SECTIONS:
                for z in SIZES:
                    if u[sec][z] > s.slots[sec][z]:
                        out.append('%s: %d %s %s items for %d slots' % (n, u[sec][z], z, sec, s.slots[sec][z]))
            if n in self.place and self.energy(n) < 0:
                out.append('%s: energy %d' % (n, self.energy(n)))
            for u in self.on[n]:
                t = self.data.items[u].type
                if not d.gun_ok(s, t):
                    out.append('%s: its weapon slots take only %s, not %s (%s)' % (n, '/'.join(sorted(s.weapon_types)), t.gun, t.name))
        return out
