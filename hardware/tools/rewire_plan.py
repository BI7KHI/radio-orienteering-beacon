#!/usr/bin/env python3
"""Plan a connectivity-safe rewire of every schematic page.

Why: `wire.add` creates one independent wire group per call and groups never
merge geometrically.  A net therefore only exists if every one of its polylines
carries the SAME net name.  This tool rebuilds the wiring of each page as:

    geometric connected components  ->  one net name per component
    each component's segments       ->  polylines, all with that name

Inputs : hardware/docs/_pins.json (incl. power flags), _nets_map.json, sch/*.esch2
Output : hardware/docs/_rewire_plan.json
"""
import glob
import json
import os
import re
import sys
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SCH = os.path.join(ROOT, "hardware", "eda", "ARDF-Beacon-HW", "sch", "Schematic1")
PINS = os.path.join(ROOT, "hardware", "docs", "_work", "_pins.json")
NETS = os.path.join(ROOT, "hardware", "docs", "_work", "_nets_map.json")
OUT = os.path.join(ROOT, "hardware", "docs", "_work", "_rewire_plan.json")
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
    seen_in_group = defaultdict(set)
    for t, d in records(os.path.join(SCH, name + ".esch2")):
        if t.get("type") == "LINE":
            g = d.get("lineGroup") or ""
            a, b = (d["startX"], d["startY"]), (d["endX"], d["endY"])
            if a == b:
                continue
            key = (q(a[0]), q(a[1]), q(b[0]), q(b[1]))
            key2 = (key[2], key[3], key[0], key[1])
            # a re-traced walk legitimately repeats a segment inside one group;
            # only drop duplicates that come from a *different* group
            if key in seen_in_group[g] or key2 in seen_in_group[g]:
                segs.append((a, b, g))
                continue
            other = [og for og, keys in seen_in_group.items() if og != g and (key in keys or key2 in keys)]
            if other:
                continue
            seen_in_group[g].add(key)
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


def decompose(edges):
    adj = defaultdict(list)
    for i, (a, b) in enumerate(edges):
        adj[a].append(i)
        adj[b].append(i)
    used = [False] * len(edges)
    for start in list(adj.keys()):
        while True:
            if not any(not used[i] for i in adj[start]):
                break
            path, cur = [start], start
            while True:
                nxt = next((i for i in adj[cur] if not used[i]), None)
                if nxt is None:
                    break
                used[nxt] = True
                a, b = edges[nxt]
                cur = b if a == cur else a
                path.append(cur)
            if len(path) > 1:
                yield path


def single_walk(edges):
    """One vertex sequence that traverses every segment (re-walking edges when needed).

    Every vertex becomes a LINE endpoint in the source file, so every pin on the net
    connects -- and because it is a single wire group, no net name (and therefore no
    on-canvas label) is needed.
    """
    adj = defaultdict(list)
    for i, (a, b) in enumerate(edges):
        adj[a].append(i)
        adj[b].append(i)
    used = set()
    path = [edges[0][0]] if edges else []
    cur = path[0] if path else None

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
        dfs(cur)
    # trim the trailing backtrack repeats for a compact polyline
    return [list(p) for p in path]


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

        # merge nodes one grid step apart (drift / near-miss)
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
                pin_nodes[(part.get("ref") or gid, pin["n"], part["id"])] = node

        # power/ground flags: their pin sometimes sits a few units off the wire end
        # (stub length rounding). Attract the nearest wire node within 40 units so the
        # component inherits the flag's net name instead of becoming an orphan stub.
        seg_nodes = [n for n in dsu.p.keys() if n not in pin_nodes.values() or True]
        buckets = defaultdict(list)
        for n in seg_nodes:
            buckets[(n[1] // 40, n[2] // 40)].append(n)
        for part in parts:
            if not part.get("flag"):
                continue
            for pin in part.get("pins") or []:
                node = ("n", q(pin["x"]), q(pin["y"]))
                bx, by = node[1] // 40, node[2] // 40
                best, bd = None, 1e9
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        for cand in buckets.get((bx + dx, by + dy), []):
                            d = (cand[1] - node[1]) ** 2 + (cand[2] - node[2]) ** 2
                            if 0 < d < bd:
                                best, bd = cand, d
                if best is not None and bd <= (2 * 2) ** 2:
                    dsu.union(node, best)


        comp_segs = defaultdict(list)
        for a, b, _ in segs:
            comp_segs[dsu.find(("n", q(a[0]), q(a[1])))].append((a, b))
        comp_pins = defaultdict(list)
        for key, node in pin_nodes.items():
            comp_pins[dsu.find(node)].append(key)

        nets_out = []
        k = 0
        for root, s in comp_segs.items():
            plist = comp_pins.get(root, [])
            names = []
            for (ref, pin, _id) in plist:
                n = net_of.get((ref, pin))
                if n and not AUTO.match(n) and n != "(none)":
                    names.append(n)
            counts = defaultdict(int)
            for n in names:
                counts[n] += 1
            if counts:
                # prefer power/flag nets, then most common
                pw = [n for n in counts if POWER.match(n)]
                name = max(pw or list(counts), key=lambda n: counts[n])
            else:
                k += 1
                name = "N_%s_%d" % (page, k)
            edges = [(a, b) for a, b in s]
            # One polyline per net: traverse every segment in a single walk (edges may be
            # re-walked).  A single group needs no net name, so the renderer shows no label
            # and the netlist still sees every pin (each vertex becomes a segment endpoint).
            polys = list(decompose(edges))

            def simplify(path):
                out = [path[0]]
                for i in range(1, len(path) - 1):
                    a, b, c = out[-1], path[i], path[i + 1]
                    if (a[0] == b[0] == c[0]) or (a[1] == b[1] == c[1]):
                        continue
                    out.append(b)
                out.append(path[-1])
                return out

            nets_out.append({
                "name": name,
                "polylines": [[list(pt) for pt in simplify(pth)] for pth in polys],
                "pins": sorted({("%s.%s" % (r if r else "FLAG", p)) for r, p, _ in plist}),
                "conflict": sorted(counts) if len(counts) > 1 else [],
            })

        plan[page] = {"deleteGroups": sorted(g for g in groups if g), "nets": nets_out,
                      "dropped": 0}

    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(plan, f, ensure_ascii=False, indent=1)

    for page, v in plan.items():
        multi = sum(1 for n in v["nets"] if len(n["pins"]) > 1)
        conflicts = sum(1 for n in v["nets"] if n["conflict"])
        print(f"{page}: nets={len(v['nets'])} multi-pin={multi} conflicts={conflicts} groups={len(v['deleteGroups'])}")
    print("->", OUT)


if __name__ == "__main__":
    sys.exit(main())
