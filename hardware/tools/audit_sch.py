#!/usr/bin/env python3
"""Schematic audit: components, footprint binding, LCSC standardisation.

Parses the eprj3 folder project (sch/Schematic1/*.esch2) directly, because the
source files are the ground truth and the netlist JSON is keyed by gge ids.

Output: hardware/docs/AUDIT.md  (+ console summary)
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SCH = os.path.join(ROOT, "hardware", "eda", "ARDF-Beacon-HW", "sch", "Schematic1")
OUT = os.path.join(ROOT, "hardware", "docs", "AUDIT.md")


def records(path):
    with open(path, encoding="utf-8-sig") as f:
        for line in f:
            line = line.strip()
            if not line.startswith("{"):
                continue
            head, _, body = line.partition("||")
            body = body.rstrip("|")
            try:
                yield json.loads(head), json.loads(body)
            except Exception:
                continue


def scan(path):
    comps, attrs = {}, {}
    for t, d in records(path):
        if t.get("type") == "COMPONENT":
            comps[t["id"]] = d.get("partId", "")
        elif t.get("type") == "ATTR" and d.get("parentId") in comps:
            attrs.setdefault(d["parentId"], {})[d.get("key")] = d.get("value")
    rows = []
    for cid, pid in comps.items():
        a = attrs.get(cid, {})
        des = a.get("Designator")
        if not des or str(des).startswith("#"):
            continue  # power flags have no designator
        lcsc = a.get("LCSC Part Name") or a.get("Supplier Part") or ""
        m = re.search(r"(C\d{4,})", str(lcsc))
        rows.append({
            "ref": des,
            "device": re.sub(r"\.\d+$", "", str(pid)),
            "footprint": a.get("Footprint") or "",
            "lcsc": m.group(1) if m else "",
            "value": a.get("Value") or "",
        })
    return rows


def main():
    files = sorted(f for f in os.listdir(SCH) if f.endswith(".esch2"))
    report = ["# 原理图审核报告 / Schematic Audit", ""]
    issues, total, with_fp, with_lcsc = [], 0, 0, 0
    per_page = {}
    for f in files:
        page = f[:-6]
        rows = scan(os.path.join(SCH, f))
        per_page[page] = rows
        total += len(rows)
        for r in rows:
            if r["footprint"]:
                with_fp += 1
            else:
                issues.append(f"缺封装 / NO FOOTPRINT: {page} {r['ref']} ({r['device']})")
            if r["lcsc"]:
                if re.match(r"^C9\d{8,}$", r["lcsc"]):
                    issues.append(f"社区伪编号 / PSEUDO LCSC: {page} {r['ref']} {r['lcsc']}")
                else:
                    with_lcsc += 1
            else:
                issues.append(f"缺 LCSC 编号 / NO LCSC: {page} {r['ref']} ({r['device']})")

    report.append(f"- 图页数: {len(files)}　器件总数: {total}")
    report.append(f"- 已绑定封装: {with_fp}/{total}")
    report.append(f"- 有真实 LCSC 编号: {with_lcsc}/{total}")
    report.append(f"- 问题项: {len(issues)}")
    report.append("")
    for page, rows in per_page.items():
        report.append(f"## {page}（{len(rows)} 件）")
        report.append("")
        report.append("| 位号 | 器件 | 封装 | LCSC |")
        report.append("|---|---|---|---|")
        for r in sorted(rows, key=lambda x: x["ref"]):
            report.append(f"| {r['ref']} | {r['device']} | {'✅' if r['footprint'] else '❌'} | {r['lcsc'] or '—'} |")
        report.append("")
    report.append("## 问题清单")
    report.append("")
    if issues:
        for i in issues:
            report.append(f"- {i}")
    else:
        report.append("- 无")
    report.append("")

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(report))

    print(f"pages={len(files)} components={total} footprint={with_fp} lcsc={with_lcsc} issues={len(issues)}")
    for i in issues[:20]:
        print("  !", i)
    print("report ->", OUT)


if __name__ == "__main__":
    sys.exit(main())
