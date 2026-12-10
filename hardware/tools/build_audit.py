#!/usr/bin/env python3
"""Build hardware/docs/AUDIT.md from the component property dump + eprj3 sources."""
import json
import os
import re
import sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SCH = os.path.join(ROOT, "hardware", "eda", "ARDF-Beacon-HW", "sch", "Schematic1")
PROPS = os.path.join(ROOT, "hardware", "docs", "_props.json")
OUT = os.path.join(ROOT, "hardware", "docs", "AUDIT.md")


def device_titles():
    """device uuid -> library title, read from the embedded DEVICE docs."""
    titles = {}
    for f in os.listdir(SCH):
        if not f.endswith(".esch2"):
            continue
        cur = None
        with open(os.path.join(SCH, f), encoding="utf-8-sig") as fh:
            for line in fh:
                line = line.strip()
                if not line.startswith("{"):
                    continue
                head, _, body = line.partition("||")
                body = body.rstrip("|")
                try:
                    t = json.loads(head)
                    d = json.loads(body)
                except Exception:
                    continue
                if t.get("type") == "DOCHEAD":
                    cur = d.get("uuid") if d.get("docType") == "DEVICE" else None
                elif t.get("type") == "META" and cur and d.get("title"):
                    titles[cur] = d["title"]
                    cur = None
    return titles


def main():
    props = json.load(open(PROPS, encoding="utf-8-sig"))
    titles = device_titles()

    for p in props:
        p["name"] = titles.get(p.get("device", ""), p.get("device", "")[:10])

    pages = {}
    for p in props:
        pages.setdefault(p["page"], []).append(p)

    issues = []
    for p in props:
        if not p.get("footprint"):
            issues.append(f"缺封装 {p['page']} {p['ref']}")
        if not p.get("lcsc"):
            issues.append(f"缺 LCSC {p['page']} {p['ref']}")
        elif re.match(r"^C9\d{8,}$", p["lcsc"]):
            issues.append(f"伪编号 {p['page']} {p['ref']} {p['lcsc']}")

    lcscs = [p["lcsc"] for p in props if p.get("lcsc")]
    dup = [c for c, n in Counter(lcscs).items() if n > 1]

    lines = ["# 原理图审核报告 / Schematic Audit", ""]
    lines.append(f"- 图页：{len(pages)} 页")
    lines.append(f"- 器件：{len(props)} 件，封装已绑定 {sum(1 for p in props if p.get('footprint'))}/{len(props)}")
    lines.append(f"- LCSC 编号：{len(set(lcscs))} 种，缺失 {sum(1 for p in props if not p.get('lcsc'))} 件")
    lines.append(f"- 问题：{len(issues)} 项")
    lines.append("")
    for page in sorted(pages):
        rows = sorted(pages[page], key=lambda x: (re.sub(r"\d", "", x["ref"]), int(re.sub(r"\D", "", x["ref"]) or 0)))
        lines.append(f"## {page}（{len(rows)} 件）")
        lines.append("")
        lines.append("| 位号 | 器件 | LCSC | 封装 |")
        lines.append("|---|---|---|---|")
        for r in rows:
            lines.append(f"| {r['ref']} | {r['name']} | {r.get('lcsc') or '—'} | {'✅' if r.get('footprint') else '❌'} |")
        lines.append("")
    lines.append("## 问题清单")
    lines.append("")
    lines.extend([f"- {i}" for i in issues] or ["- 无"])
    lines.append("")
    if dup:
        lines.append("## 同一料号复用情况（>1 件）")
        lines.append("")
        lines.append("| LCSC | 数量 | 位号 |")
        lines.append("|---|---|---|")
        for c in sorted(dup):
            refs = [p["ref"] for p in props if p.get("lcsc") == c]
            lines.append(f"| {c} | {len(refs)} | {', '.join(refs)} |")
        lines.append("")

    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"pages={len(pages)} parts={len(props)} issues={len(issues)} dupLCSC={len(dup)}")
    for i in issues[:10]:
        print("  !", i)
    print("->", OUT)


if __name__ == "__main__":
    sys.exit(main())
