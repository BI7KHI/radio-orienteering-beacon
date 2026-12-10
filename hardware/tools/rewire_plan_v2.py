#!/usr/bin/env python3
"""Final rewire planner.

Goals in tension:
  * netlist must see every pin on the net            -> wires must reach the pins
  * a wire group with an explicit net name shows a label -> minimise named groups

Strategy:
  1. build geometric connected components (segments + pins + power flags)
  2. merge components that the *current* netlist already puts on the same
     meaningful net name (so a net split into disjoint pieces stays one net)
  3. emit ONE polyline per geometric component, all sharing the net name
     only when the net needs more than one polyline; single-piece nets stay
     unnamed (auto name) so the canvas stays clean
"""
import glob
import json
import os
import re
import sys
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SCH = os.path.join(ROOT, "hardware", "eda", "ARDF-Beacon-HW", "sch", "Schematic1")
PINS = os.path.join(ROOT, "hardware", "docs", "_pins.json")
NETS = os.path.join(ROOT, "hardware", "docs", "_nets_map.json")
OUT = os.path.join(ROOT, "hardware", "docs", "_rewire_plan.json")
AUTO = re.compile(r"^\$\d+N\d+$")
POWER = re.compile(r"^(\+?\d+V\d*|GND|VBUS|VCC|VDD)$", re.I)


def q(v):
    return int(round(v * 2))


def records(path):
    with open(path, encoding="utf-8-sig") as f:
        for line in f:
            line = line.strip()
            if not line.startswith("{"):
                continue
            head, _, body = line.partition("||")
            try:
                yield json.loads(head), json.loads(body.rstrip("|"))
            except Exception:
                continue


def load_page(name):
    segs, groups, gge = [], set(), {}
    for t, d in records(os.path.join(SCH, name + ".esch2")):
        if t.get("type") == "LINE":
            g = d.get("lineGroup") or ""
            a, b = (d["startX"], d["startY"]), (d["endX"], d["endY"])
            if a != b:
                segs.append((a, b, g))
                groups.add(g)
        elif t.get("type") == "ATTR" and d.get("key") == "Unique ID":
            gge[d.get("parentId")] = d.get("value")
    return segs, groups, gge


class DSU:
    def __init__(self):
        self.p = {}

    def find(self, x):
        self.p.setdefault(x, x)
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]
            x = self.p[x]
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.p[rb] = ra


def walk(edges):
    adj = defaultdict(list)
    for i, (a, b) in enumerate(edges):
        adj[a].append(i)
        adj[b].append(i)
    used = set()
    path = [edges[0][0]] if edges else []

    def dfs(node):
        for i in list(adj[node]):
            if i in used:
                continue
            used.add(i)
            a, b = edges[i]
            nxt = b if a == node else a
            path.append(nxt)
            dfs(nxt)
            path.append(node)

    if edges:
        dfs(path[0])
    # collapse immediate back-tracks (a,b,a) to keep the polyline readable
    out = [path[0]]
    for p in path[1:]:
        if len(out) >= 2 and out[-2] == p:
            out.pop()
        else:
            out.append(p)
    return [list(p) for p in out]


def main():
    pins = json.load(open(PINS, encoding="utf-8-sig"))
    nets = json.load(open(NETS, encoding="utf-8-sig"))
    net_of = {}
    for c in nets:
        for pin, info in (c.get("pins") or {}).items():
            net_of[(c["ref"], pin)] = (info or {}).get("net")

    by_page = defaultdict(list)
    for p in pins:
        by_page[p["page"]].append(p)

    plan = {}
    for page, parts in sorted(by_page.items()):
        segs, groups, gge = load_page(page)
        dsu = DSU()
        for a, b, _ in segs:
            dsu.union(("n", q(a[0]), q(a[1])), ("n", q(b[0]), q(b[1])))

        nodes = list(dsu.p.keys())
        buckets = defaultdict(list)
        for n in nodes:
            buckets[(n[1] // 2, n[2] // 2)].append(n)
        for (bx, by), ns in buckets.items():
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    for n2 in buckets.get((bx + dx, by + dy), []):
                        for n1 in ns:
                            if n1 < n2 and abs(n1[1] - n2[1]) <= 1 and abs(n1[2] - n2[2]) <= 1:
                                dsu.union(n1, n2)

        pin_nodes = {}
        for part in parts:
            gid = gge.get(part["id"])
            for pin in part.get("pins") or []:
                node = ("n", q(pin["x"]), q(pin["y"]))
                dsu.find(node)
                pin_nodes[(part.get("ref") or gid, pin["n"])] = node
                if part.get("flag"):
                    # flag pin may sit a couple of units off the wire end
                    best, bd = None, 1e9
                    for cand in nodes:
                        dd = (cand[1] - node[1]) ** 2 + (cand[2] - node[2]) ** 2
                        if 0 < dd < bd:
                            best, bd = cand, dd
                    if best is not None and bd <= 16:
                        dsu.union(node, best)

        comp_segs = defaultdict(list)
        for a, b, _ in segs:
            comp_segs[dsu.find(("n", q(a[0]), q(a[1])))].append((a, b))
        comp_pins = defaultdict(list)
        for key, node in pin_nodes.items():
            comp_pins[dsu.find(node)].append(key)

        # 1st pass: name per component
        comp_name, comp_names = {}, defaultdict(list)
        for root in comp_segs:
            names = []
            for (ref, pin) in comp_pins.get(root, []):
                n = net_of.get((ref, pin))
                if n and not AUTO.match(n) and n != "(none)":
                    names.append(n)
            cnt = defaultdict(int)
            for n in names:
                cnt[n] += 1
            comp_names[root] = cnt
            if cnt:
                pw = [n for n in cnt if POWER.match(n)]
                comp_name[root] = max(pw or list(cnt), key=lambda n: cnt[n])

        # 2nd pass: merge components that already share a meaningful name
        by_name = defaultdict(list)
        for root, name in comp_name.items():
            by_name[name].append(root)

        out_nets = []
        used_roots = set()
        for name, roots in by_name.items():
            roots = [r for r in roots if r not in used_roots]
            if not roots:
                continue
            polys = []
            pinset = set()
            for r in roots:
                used_roots.add(r)
                polys.append(walk([(a, b) for a, b in comp_segs[r]]))
                pinset |= {"%s.%s" % (ref, pin) for ref, pin in comp_pins.get(r, [])}
            out_nets.append({"name": name if len(polys) > 1 else None,
                             "label": name, "polylines": polys, "pins": sorted(pinset)})

        k = 0
        for root in comp_segs:
            if root in used_roots:
                continue
            k += 1
            used_roots.add(root)
            out_nets.append({"name": None, "label": "N_%s_%d" % (page, k),
                             "polylines": [walk([(a, b) for a, b in comp_segs[root]])],
                             "pins": sorted({"%s.%s" % (ref, pin) for ref, pin in comp_pins.get(root, [])})})

        plan[page] = {"deleteGroups": sorted(g for g in groups if g), "nets": out_nets}

    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(plan, f, ensure_ascii=False, indent=1)

    for page, v in plan.items():
        multi = sum(1 for n in v["nets"] if len(n["pins"]) > 1)
        named = sum(1 for n in v["nets"] if n["name"])
        print(f"{page}: nets={len(v['nets'])} multi-pin={multi} named={named} groups={len(v['deleteGroups'])}")
    print("->", OUT)


if __name__ == "__main__":
    sys.exit(main())
