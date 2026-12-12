#!/usr/bin/env python3
"""Render a page-by-page net/component report from the audit dump.

Page assignment comes from the .esch2 source files: each COMPONENT has an ATTR
with key=Designator whose parentId is that component, so ref -> page is exact.
"""
import collections
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SCH = os.path.join(ROOT, "hardware", "eda", "ARDF-Beacon-HW", "sch", "Schematic1")


def ref_page():
    """designator -> page, plus a duplicate report."""
    m, dups = {}, collections.Counter()
    for name in sorted(os.listdir(SCH)):
        if not name.endswith(".esch2"):
            continue
        page = name[:-6]
        desig = {}
        for line in open(os.path.join(SCH, name), encoding="utf-8-sig", errors="replace"):
            line = line.strip()
            if not line.startswith("{"):
                continue
            head, _, body = line.partition("||")
            try:
                t = json.loads(head)
                d = json.loads(body.rstrip("|"))
            except Exception:
                continue
            if t.get("type") == "ATTR" and d.get("key") == "Designator" and d.get("value"):
                if d.get("parentId"):
                    desig[d["parentId"]] = d["value"]
        for ref in desig.values():
            m[ref] = page
            dups[ref] += 1
    return m, {k: v for k, v in dups.items() if v > 1}


def main(comps_path):
    rows = json.load(open(comps_path, encoding="utf-8"))
    m, dups = ref_page()
    unknown = [r["ref"] for r in rows if r["ref"] not in m]
    pages = collections.defaultdict(lambda: {"comps": [], "nets": collections.defaultdict(list)})
    for r in rows:
        page = m.get(r["ref"], "?")
        pages[page]["comps"].append(r)
        for pin, net in r["pins"].items():
            if net:
                pages[page]["nets"][net].append(f"{r['ref']}.{pin}")
    out = ["# ARDF-Beacon-HW 逐页网表与器件清单", "",
           f"器件 {len(rows)} / 网络 {len(set(n for r in rows for n in r['pins'].values() if n))}",
           f"无法归页的位号：{unknown or '无'}；重复位号：{dups or '无'}", ""]
    for page in sorted(pages):
        p = pages[page]
        out.append(f"\n## {page}（{len(p['comps'])} 器件 / {len(p['nets'])} 网络）\n")
        out.append("| 位号 | 值/型号 | 厂商料号 | LCSC | 封装 |")
        out.append("|---|---|---|---|---|")
        for c in sorted(p["comps"], key=lambda x: (x["ref"][0], int("".join(ch for ch in x["ref"] if ch.isdigit()) or 0))):
            out.append(f"| {c['ref']} | {c['value']} | {c['mpn']} | {c['lcsc']} | {c['footprint']} |")
        out.append("\n| 网络 | 脚数 | 连接 |")
        out.append("|---|---:|---|")
        for net in sorted(p["nets"], key=lambda n: (-len(p["nets"][n]), n)):
            out.append(f"| {net} | {len(p['nets'][net])} | {', '.join(p['nets'][net])} |")
    txt = "\n".join(out)
    dest = os.path.join(os.path.dirname(comps_path), "report_by_page.md")
    open(dest, "w", encoding="utf-8").write(txt)
    print("wrote", dest, len(txt), "pages", sorted(pages), "unknown", unknown, "dups", dups)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "comps.json")
