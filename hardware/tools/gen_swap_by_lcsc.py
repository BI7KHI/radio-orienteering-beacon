#!/usr/bin/env python3
"""Emit a JS script that replaces components by (page, esch2 component id) with a library device
looked up by LCSC code.  Usage: swap_by_lcsc.py"""
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SCH = os.path.join(ROOT, "hardware", "eda", "ARDF-Beacon-HW", "sch", "Schematic1")
EXE = r"C:\Program Files (x86)\lceda-pro\lceda-pro.exe"
SESSION = open(os.path.join(ROOT, "hardware", "docs", "_work", "_session.txt")).read().strip()

# (page, ref, old LCSC, new LCSC)
SWAPS = [
    ("P5_PA_3V5", "U5", "C2071648", "C9865"),
    ("P5_PA_3V5", "Q8", "C3290480", "C727603"),
    ("P3_MCU", "Q13", "C2931719", "C239009"),
    ("P5_PA_3V5", "L2", "C83454", "C341068"),
    ("P5_PA_3V5", "L6", "C316351", "C7497118"),
    ("P3_MCU", "RT1", "C700826", "C20612968"),
    ("P1_BMS", "RT2", "C700826", "C20612968"),
    ("P2_Power", "F1", "C9900015772", "C720185"),
]


def refmap(page):
    desig, comps = {}, []
    for line in open(os.path.join(SCH, page + ".esch2"), encoding="utf-8-sig"):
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
        if t.get("type") == "COMPONENT":
            comps.append(t["id"])
    return {desig[c]: c for c in comps if c in desig}


js = """
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const SWAPS = %s;
const out = [];
for (const s of SWAPS) {
  const pg = (b.schematic.page || []).find(p => p.name === s.page);
  const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: s.page };
  let dev = null;
  try { dev = await eda.lib_Device.getByLcscIds(s.newLcsc); } catch (e) { out.push({ ref: s.ref, err: 'lookup ' + (e.code || e) }); continue; }
  if (!dev || !dev.name) { out.push({ ref: s.ref, err: 'device not found ' + s.newLcsc }); continue; }
  try {
    const r = await eda.sch_SourcePrimitiveComponent.replace({ ...ctx, primitiveId: s.id, libraryUuid: dev.libraryUuid, name: dev.name });
    out.push({ ref: s.ref, ok: r.ok ? r.value : r.error, dev: dev.name });
  } catch (e) { out.push({ ref: s.ref, err: e.code || String(e) }); }
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 40000 }).catch(() => false);
return out;
"""

payload = []
for page, ref, old, new in SWAPS:
    m = refmap(page)
    if ref not in m:
        print("!! ref not found", page, ref)
        continue
    payload.append({"page": page, "ref": ref, "id": m[ref], "oldLcsc": old, "newLcsc": new})
js = js % json.dumps(payload, ensure_ascii=False)
p = os.path.join(ROOT, "hardware", "tools", "swap_by_lcsc.js")
open(p, "w", encoding="utf-8").write(js)
print("swaps:", len(payload))
