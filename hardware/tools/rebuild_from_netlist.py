#!/usr/bin/env python3
"""Netlist-driven rewire: rebuild every page's wires from a netlist snapshot.

Input : hardware/docs/_work/_nets_map.json  (ref -> pin -> net, from getNetlist)
        hardware/docs/_work/_pins.json      (ref -> ordered pin coordinates)
Output: lceda-harness/probes/rebuild_<page>.js

Each net becomes ONE polyline that visits every pin (L-shaped legs between pins),
so every pin is a segment endpoint and therefore connects.
Empty nets / single-pin nets are skipped (they need no wire).
"""
import json
import os
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
NETS = os.path.join(ROOT, "hardware", "docs", "_work", "_nets_map.json")
PINS = os.path.join(ROOT, "hardware", "docs", "_work", "_pins.json")
SCH = os.path.join(ROOT, "hardware", "eda", "ARDF-Beacon-HW", "sch", "Schematic1")
OUTDIR = os.path.join(ROOT, "lceda-harness", "probes")

NAMED = {"CLK_3V5", "CLK_144", "TONE_1K", "KEY_3V5", "USB_DP", "USB_DM",
         "ADC_VSWR_FWD", "ADC_VSWR_REV", "COUPLER_FWD", "COUPLER_REV",
         "ANT_3V5", "ANT_144", "BOOT_KEY", "USER_KEY", "I2C_SCL", "I2C_SDA",
         "RTC_XIN", "RTC_XOUT", "VBATT_SENSE", "NTC_SENSE"}


def main():
    maps = json.load(open(NETS, encoding="utf-8-sig"))
    pin_data = json.load(open(PINS, encoding="utf-8-sig"))

    page_of, coords = {}, {}
    for p in pin_data:
        ref = p.get("ref")
        if not ref:
            continue
        page_of[ref] = p["page"]
        for i, pin in enumerate(p.get("pins") or [], 1):
            coords[(ref, str(i))] = (pin["x"], pin["y"])

    nets = defaultdict(list)
    for c in maps:
        ref = c["ref"]
        for num, info in (c.get("pins") or {}).items():
            net = (info or {}).get("net")
            if net and (ref, num) in coords:
                nets[net].append((page_of.get(ref, "?"), (ref, num)))

    by_page = defaultdict(list)
    for name, members in nets.items():
        pages = {pg for pg, _ in members if pg != "?"}
        if not pages:
            continue
        members = [(pg, k) for pg, k in members if pg in pages]
        if len(members) < 2:
            continue
        pg = max(pages, key=lambda x: sum(1 for p, _ in members if p == x))
        pts = [coords[k] for p, k in members if p == pg]
        if len(pts) < 2:
            continue
        # dedupe repeated pins and build a staircase without overlapping segments
        uniq = []
        for pt in pts:
            if not uniq or uniq[-1] != pt:
                uniq.append(pt)
        line = [list(uniq[0])]
        for (x, y) in uniq[1:]:
            cx, cy = line[-1]
            if cx != x and cy != y:
                line.append([x, cy])
            line.append([x, y])
        # drop consecutive duplicates
        dedup = [line[0]]
        for pt in line[1:]:
            if pt != dedup[-1]:
                dedup.append(pt)
        line = dedup
        if len(line) < 2:
            continue
        by_page[pg].append({"name": name if name in NAMED else None, "line": line})

    template = """const DELETE = %s;
const LINES = %s;
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: %s };
const out = { removed: 0, added: 0, log: [] };
for (const g of DELETE) {
  const r = await eda.sch_SourcePrimitiveWire.remove({ ...ctx, primitiveId: g });
  if (r.ok) out.removed++; else out.log.push('rm:' + r.error.code);
}
for (const l of LINES) {
  const opt = { ...ctx, line: l.line };
  if (l.name) opt.net = l.name;
  const r = await eda.sch_SourcePrimitiveWire.add(opt);
  if (r.ok) out.added++; else out.log.push('add:' + r.error.code + ':' + (l.name || 'auto'));
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 30000 }).catch(() => false);
return out;
"""

    for pg, lines in by_page.items():
        path = os.path.join(SCH, pg + ".esch2")
        groups = set()
        for ln in open(path, encoding="utf-8-sig"):
            if '"type":"LINE"' not in ln:
                continue
            try:
                head, _, body = ln.strip().partition("||")
                d = json.loads(body.rstrip("|"))
            except Exception:
                continue
            if d.get("lineGroup"):
                groups.add(d["lineGroup"])
        js = template % (json.dumps(sorted(groups)), json.dumps(lines), json.dumps(pg))
        open(os.path.join(OUTDIR, "rebuild_%s.js" % pg), "w", encoding="utf-8").write(js)
        print(f"{pg}: {len(lines)} nets, {len(groups)} old groups")


if __name__ == "__main__":
    main()
