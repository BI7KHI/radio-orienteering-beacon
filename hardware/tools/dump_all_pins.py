#!/usr/bin/env python3
"""Dump every component pin of every page into _pins.json.

The old probe carried a hardcoded component list with stale page names; after the
pages were renamed it silently returned nothing.  This tool rebuilds the list from
the .esch2 files themselves, so it always matches the current page names.
"""
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SCH = os.path.join(ROOT, "hardware", "eda", "ARDF-Beacon-HW", "sch", "Schematic1")
OUT_JS = os.path.join(ROOT, "hardware", "tools", "dump_all_pins.js")
OUT_JSON = os.path.join(ROOT, "hardware", "docs", "_work", "_pins.json")
EXE = r"C:\Program Files (x86)\lceda-pro\lceda-pro.exe"


def items():
    out = []
    for name in sorted(os.listdir(SCH)):
        if not name.endswith(".esch2"):
            continue
        page = name[:-6]
        desig = {}
        for line in open(os.path.join(SCH, name), encoding="utf-8-sig"):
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
                desig[d.get("parentId")] = d["value"]
        for line in open(os.path.join(SCH, name), encoding="utf-8-sig"):
            line = line.strip()
            if '"type":"COMPONENT"' not in line:
                continue
            head, _, body = line.partition("||")
            try:
                t = json.loads(head)
            except Exception:
                continue
            out.append({"page": page, "id": t["id"], "ref": desig.get(t["id"])})
    return out


def main():
    it = items()
    js = ("const ITEMS=%s;\n" % json.dumps(it, ensure_ascii=False)) + """
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const out = [];
for (const it of ITEMS) {
  const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: it.page };
  try {
    const g = await eda.sch_SourcePin.getGeometry({ ...ctx, primitiveId: it.id });
    if (g.ok) out.push({ page: it.page, ref: it.ref, id: it.id, pins: g.value.map(p => ({ n: p.pinName, x: p.x, y: p.y, side: p.side })) });
  } catch (e) {}
}
return out;
"""
    open(OUT_JS, "w", encoding="utf-8").write(js)
    print("items:", len(it), "->", OUT_JS)


if __name__ == "__main__":
    main()
