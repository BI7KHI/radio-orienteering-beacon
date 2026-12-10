#!/usr/bin/env python3
"""Manhattan maze router for LCEDA schematics (human-wiring style).

Style target, taken from the user's reference project:
  * real green wires, pin to pin (no stubs floating in space)
  * net names carried on the wire group (connectivity guaranteed by name)
  * junction dots appear automatically where >=3 segments meet

Pipeline per page: clear No-Connect -> delete every wire group -> A* route every
net -> emit polylines -> restore No-Connect on unused pins.

Usage: route_page.py hardware/docs/netlist-P1.json
"""
import heapq
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PINS = os.path.join(ROOT, "hardware", "docs", "_work", "_pins.json")
SCH = os.path.join(ROOT, "hardware", "eda", "ARDF-Beacon-HW", "sch", "Schematic1")
OUTDIR = os.path.join(ROOT, "lceda-harness", "probes")

GRID = 5
X0, X1 = 40, 1130
Y0, Y1 = 185, 800
BODY_INSET = 6
DIRS = ((1, 0), (-1, 0), (0, 1), (0, -1))


class Router:
    def __init__(self, comps, geo, pin_owner=None):
        self.geo = geo
        self.pin_owner = pin_owner or {}
        # every pin cell, including pins that belong to no net (NC pins): a wire must
        # never end on one of those, otherwise it silently joins that pin to this net
        self.pin_cells = {self.cell(*geo[k]) for k in geo}
        self.w = (X1 - X0) // GRID + 1
        self.h = (Y1 - Y0) // GRID + 1
        self.blocked = set()
        for ref, pins in comps.items():
            xs = [p["x"] for p in pins]
            ys = [p["y"] for p in pins]
            if len(pins) == 2:
                # two-terminal part: the body is the bar between the two pins
                bx0, bx1 = min(xs) - 5, max(xs) + 5
                by0, by1 = min(ys) - 5, max(ys) + 5
                if (max(xs) - min(xs)) >= (max(ys) - min(ys)):
                    bx0 += 5
                    bx1 -= 5
                else:
                    by0 += 5
                    by1 -= 5
            else:
                bx0, bx1 = min(xs) + BODY_INSET, max(xs) - BODY_INSET
                by0, by1 = min(ys) + BODY_INSET, max(ys) - BODY_INSET
            if bx1 <= bx0 or by1 <= by0:
                continue
            for x in range(int((bx0 - X0) // GRID) + 1, int((bx1 - X0) // GRID)):
                for y in range(int((by0 - Y0) // GRID) + 1, int((by1 - Y0) // GRID)):
                    self.blocked.add((x, y))
        for key in geo:
            self.blocked.discard(self.cell(*geo[key]))
        self.used = {}

    @staticmethod
    def cell_static(xy):
        return (int(round((xy[0] - X0) / GRID)), int(round((xy[1] - Y0) / GRID)))

    def cell(self, x, y):
        return (int(round((x - X0) / GRID)), int(round((y - Y0) / GRID)))

    def foreign_pin(self, cell, net):
        if cell not in self.pin_cells:
            return False
        return self.pin_owner.get(cell) != net

    def xy(self, c):
        return (c[0] * GRID + X0, c[1] * GRID + Y0)

    def astar(self, start, goal, net):
        if start == goal:
            return [start]
        openq = [(0.0, start, None)]
        g = {start: 0.0}
        came, lastd = {}, {}
        while openq:
            _, cur, d = heapq.heappop(openq)
            if cur == goal:
                path = [cur]
                while cur in came:
                    cur = came[cur]
                    path.append(cur)
                return path[::-1]
            for dd, (dx, dy) in enumerate(DIRS):
                nxt = (cur[0] + dx, cur[1] + dy)
                if not (0 <= nxt[0] < self.w and 0 <= nxt[1] < self.h):
                    continue
                if nxt != goal:
                    if nxt in self.blocked:
                        continue
                    if self.foreign_pin(nxt, net):
                        continue
                    own = self.used.get(nxt)
                    if own is not None and own != net:
                        continue
                turn = 0.0 if d in (None, dd) else 0.6
                ng = g[cur] + 1 + turn
                if ng < g.get(nxt, 1e9):
                    g[nxt] = ng
                    came[nxt] = cur
                    lastd[nxt] = dd
                    h = abs(nxt[0] - goal[0]) + abs(nxt[1] - goal[1])
                    heapq.heappush(openq, (ng + h, nxt, dd))
        return None

    def route_net(self, net, pins):
        cells = [self.cell(*p[1]) for p in pins]
        tree = {cells[0]}
        segs = []
        pending = list(range(1, len(pins)))
        while pending:
            best = min(pending, key=lambda i: min(
                abs(cells[i][0] - t[0]) + abs(cells[i][1] - t[1]) for t in tree))
            pending.remove(best)
            goal = cells[best]
            src = min(tree, key=lambda t: abs(t[0] - goal[0]) + abs(t[1] - goal[1]))
            path = self.astar(src, goal, net)
            if path is None:
                path = self.astar(src, goal, "__free__")
            if path is None:
                print("    !! cannot reach %s" % (pins[best][0],))
                continue
            for c in path:
                self.used[c] = net
                tree.add(c)
            wpath = [self.xy(c) for c in path]
            segs.extend(zip(wpath, wpath[1:]))
        for key, (px, py) in pins:
            sx, sy = self.xy(self.cell(px, py))
            if abs(px - sx) < 1e-6 and abs(py - sy) < 1e-6:
                continue
            if abs(px - sx) >= 1e-6 and abs(py - sy) >= 1e-6:
                segs.append(((px, py), (px, sy)))
                segs.append(((px, sy), (sx, sy)))
            else:
                segs.append(((px, py), (sx, sy)))
        return segs


def chains(segs):
    adj, norm = {}, set()
    for a, b in segs:
        if a == b:
            continue
        k = tuple(sorted((a, b)))
        if k in norm:
            continue
        norm.add(k)
        adj.setdefault(a, set()).add(b)
        adj.setdefault(b, set()).add(a)
    degree = {n: len(nb) for n, nb in adj.items()}
    seen, out = set(), []
    for a in adj:
        for b in adj[a]:
            key = tuple(sorted((a, b)))
            if key in seen or degree[a] == 2:
                continue
            path = [a, b]
            seen.add(key)
            prev, cur = a, b
            while degree.get(cur, 0) == 2:
                nxt = [n for n in adj[cur] if n != prev]
                if not nxt:
                    break
                n2 = nxt[0]
                k2 = tuple(sorted((cur, n2)))
                if k2 in seen:
                    break
                seen.add(k2)
                path.append(n2)
                prev, cur = cur, n2
            out.append(path)
    return out


def main(netlist_path):
    spec = json.load(open(netlist_path, encoding="utf-8-sig"))
    page = spec["page"]
    data = json.load(open(PINS, encoding="utf-8-sig"))
    comps, geo, comp_ids, comp_pairs = {}, {}, [], []
    for c in data:
        if c.get("page") != page or not c.get("ref"):
            continue
        comps[c["ref"]] = c["pins"]
        comp_ids.append(c["id"])
        comp_pairs.append({"id": c["id"], "ref": c["ref"]})
        seen = {}
        for p in c["pins"]:
            n = p["n"]
            seen[n] = seen.get(n, 0) + 1
            key = n if seen[n] == 1 else "%s#%d" % (n, seen[n])
            geo[(c["ref"], key)] = (p["x"], p["y"])

    net_pins = {}
    for net, members in spec["nets"].items():
        pts = [((r, p), geo[(r, p)]) for r, p in members if (r, p) in geo]
        if len(pts) >= 2:
            net_pins[net] = pts

    pin_owner = {}
    for net, members in spec["nets"].items():
        for ref, pin in members:
            if (ref, pin) in geo:
                pin_owner[Router.cell_static(geo[(ref, pin)])] = net
    r = Router(comps, geo, pin_owner)
    order = sorted(net_pins, key=lambda n: (-len(net_pins[n]), 0 if n == "GND" else 1))
    wires = []
    LOCAL_SPAN = 200
    LOCAL_PINS = 4
    far_nets = []
    for net in order:
        pts = net_pins[net]
        xs = [p[1][0] for p in pts]
        ys = [p[1][1] for p in pts]
        span = (max(xs) - min(xs)) + (max(ys) - min(ys))
        if span <= LOCAL_SPAN and len(pts) <= LOCAL_PINS:
            segs = r.route_net(net, pts)
            for w in chains(segs):
                wires.append({"net": net, "line": w})
        else:
            far_nets.append(net)
    print("  local nets wired: %d, far nets -> labels/bus: %d" % (len(order) - len(far_nets), len(far_nets)))

    # clean: consecutive duplicates + axis alignment
    clean = []
    for w in wires:
        line = [w["line"][0]]
        for pt in w["line"][1:]:
            if pt != line[-1]:
                line.append(pt)
        if len(line) < 2:
            continue
        if not all((abs(line[i][0] - line[i + 1][0]) < 1e-6) !=
                   (abs(line[i][1] - line[i + 1][1]) < 1e-6)
                   for i in range(len(line) - 1)):
            print("  drop malformed", line[:3])
            continue
        clean.append({"net": w["net"], "line": line})
    wires = clean

    # ---- bus pass: aligned pin runs become a rail with drop wires ----------
    # (this is what a human does for the GND rows of a big IC)
    bus_wires = []
    bus_used = set()
    side_map = {}
    for c in data:
        if c.get("page") != page or not c.get("ref"):
            continue
        seen = {}
        for p in c["pins"]:
            n = p["n"]
            seen[n] = seen.get(n, 0) + 1
            key = n if seen[n] == 1 else "%s#%d" % (n, seen[n])
            side_map[(c["ref"], key)] = p.get("side", "left")

    for net in far_nets:
        pts = net_pins[net]
        # group by column (same x) then by row (same y)
        for axis in ("x", "y"):
            groups = {}
            for key, (px, py) in pts:
                gk = round(px if axis == "x" else py)
                groups.setdefault(gk, []).append((key, px, py))
            for gk, members in groups.items():
                if len(members) < 3:
                    continue
                members.sort(key=lambda m: m[2] if axis == "x" else m[1])
                run = []
                runs = []
                for m in members:
                    v = m[2] if axis == "x" else m[1]
                    if run and abs(v - run[-1]) > 25:
                        runs.append(run)
                        run = []
                    run.append(v)
                if run:
                    runs.append(run)
                for values in runs:
                    if len(values) < 3:
                        continue
                    sel = [m for m in members if (m[2] if axis == "x" else m[1]) in values]
                    # never rail together pins of a single component: on a symbol edge they
                    # sit 10 units apart and a rail through them would short them all
                    if len({m[0][0] for m in sel}) < 2:
                        continue
                    # side of the run decides which way the rail sits
                    sides = [side_map.get(m[0], "left") for m in sel]
                    if axis == "x":
                        pick = "left" if sides.count("left") >= len(sides) / 2 else "right"
                        off = -20 if pick == "left" else 20
                        bx = gk + off
                        for key, px, py in sel:
                            bus_wires.append({"net": net, "line": [[px, py], [bx, py]]})
                            bus_used.add(key)
                        bus_wires.append({"net": net, "line": [[bx, values[0]], [bx, values[-1]]]})
                    else:
                        pick = "top" if sides.count("top") >= len(sides) / 2 else "bottom"
                        off = -20 if pick == "top" else 20
                        by = gk + off
                        for key, px, py in sel:
                            bus_wires.append({"net": net, "line": [[px, py], [px, by]]})
                            bus_used.add(key)
                        bus_wires.append({"net": net, "line": [[values[0], by], [values[-1], by]]})
    wires.extend(bus_wires)

    # far nets: every pin not covered by a bus rail gets a net label stub
    label_wires = []
    # stubs are always HORIZONTAL and point away from the component body: a vertical stub
    # on a symbol edge would run along neighbouring pins (10 units apart) and short them
    comp_cx = {}
    for ref, pins in comps.items():
        xs2 = [p["x"] for p in pins]
        comp_cx[ref] = (min(xs2) + max(xs2)) / 2.0
    for net in far_nets:
        for key, (px, py) in net_pins[net]:
            if key in bus_used:
                continue
            cx = comp_cx.get(key[0], px)
            dx = 1 if px >= cx else -1
            label_wires.append({"net": net, "line": [[px, py], [px + dx * 20, py]]})
    wires.extend(label_wires)
    print("  bus rails: %d wires, net labels: %d" % (len(bus_wires), len(label_wires)))

    # stitch pins that no wire vertex reaches
    verts = set()
    for w in wires:
        for pt in w["line"]:
            verts.add((round(pt[0], 2), round(pt[1], 2)))
    stitched = 0
    for net, pts in net_pins.items():
        for key, (px, py) in pts:
            if any(abs(px - v[0]) < 0.6 and abs(py - v[1]) < 0.6 for v in verts):
                continue
            wires.append({"net": net, "line": [[px, py], [px + 20, py]]})
            stitched += 1

    delete = set()
    for ln in open(os.path.join(SCH, page + ".esch2"), encoding="utf-8-sig"):
        if '"type":"LINE"' not in ln:
            continue
        try:
            head, _, body = ln.strip().partition("||")
            d = json.loads(body.rstrip("|"))
        except Exception:
            continue
        if d.get("lineGroup"):
            delete.add(d["lineGroup"])

    js = """const COMPS = %s;
const PAIRS = %s;
const NCPINS = %s;
const DELETE = %s;
const WIRES = %s;
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const PAGE = %s;
const pg = (b.schematic.page || []).find(p => p.name === PAGE);
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 20000).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 1000, r));
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: PAGE };
const out = { cleared: 0, removed: 0, added: 0, nc: 0, log: [] };
const cache = {};
for (const cid of COMPS) {
  const g = await eda.sch_SourcePin.getGeometry({ ...ctx, primitiveId: cid });
  if (!g.ok) continue;
  cache[cid] = g.value;
  for (const p of g.value) {
    const rr = await eda.sch_SourcePin.setNoConnect({ ...ctx, primitiveId: cid, pinId: p.pinId, noConnect: false });
    if (rr.ok) out.cleared++;
  }
}
await new Promise(r => eda.sys_Timer.setTimeoutTimer('w', 800, r));
for (const g of DELETE) {
  const rr = await eda.sch_SourcePrimitiveWire.remove({ ...ctx, primitiveId: g });
  if (rr.ok) out.removed++; else out.log.push('rm:' + rr.error.code);
}
for (const w of WIRES) {
  const rr = await eda.sch_SourcePrimitiveWire.add({ ...ctx, line: w.line, net: w.net });
  if (rr.ok) out.added++; else out.log.push('add:' + rr.error.code);
}
for (const n of NCPINS) {
  const pair = PAIRS.find(p => p.ref === n[0]);
  if (!pair || !cache[pair.id]) continue;
  const p = cache[pair.id].find(x => x.pinName === n[1]);
  if (!p) continue;
  const rr = await eda.sch_SourcePin.setNoConnect({ ...ctx, primitiveId: pair.id, pinId: p.pinId, noConnect: true });
  if (rr.ok) out.nc++;
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 30000 }).catch(() => false);
return out;
""" % (json.dumps(comp_ids), json.dumps(comp_pairs), json.dumps(spec.get("nc") or []),
       json.dumps(sorted(delete)), json.dumps(wires), json.dumps(page))
    out = os.path.join(OUTDIR, "route_%s.js" % page)
    open(out, "w", encoding="utf-8").write(js)
    print("%s: %d nets, %d wires, %d stitched, %d old groups -> %s"
          % (page, len(net_pins), len(wires), stitched, len(delete), out))


if __name__ == "__main__":
    main(sys.argv[1])
