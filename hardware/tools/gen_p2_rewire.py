#!/usr/bin/env python3
"""Pin-level rewire: a pin is bound to the first wire group that touches it, and
groups never merge, so re-wiring a signal means deleting *every* group that has an
endpoint on either pin and then drawing one polyline between them.

Generates lceda-harness/probes/p2_pin_rewire.js for the listed signals.
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SCH = os.path.join(ROOT, "hardware", "eda", "ARDF-Beacon-HW", "sch", "Schematic1", "P2_MCU.esch2")
OUT = os.path.join(ROOT, "lceda-harness", "probes", "p2_pin_rewire.js")

# (U3 pin xy) -> (far pin xy, route waypoints between them)
SIGNALS = [
    ((515, 490), (150, 710), [[470, 490], [470, 720], [170, 720]]),   # VBATT_SENSE
    ((515, 550), (300, 710), [[460, 550], [460, 720], [320, 720]]),   # NTC_SENSE
    ((515, 420), (1040, 735), [[450, 420], [450, 780], [1060, 780], [1060, 735]]),  # I2C_SCL
    ((515, 410), (1040, 725), [[440, 410], [440, 760], [1080, 760], [1080, 725]]),  # I2C_SDA
    ((515, 380), (870, 570), [[430, 380], [430, 620], [870, 620]]),   # BOOT_KEY
    ((605, 365), (1010, 570), [[640, 365], [640, 600], [1010, 600]]),  # USER_KEY
    ((515, 350), (780, 375), [[420, 350], [420, 300], [760, 300], [760, 375]]),  # USB_DM
    ((515, 340), (780, 345), [[410, 340], [410, 280], [740, 280], [740, 345]]),  # USB_DP
]

groups = {}
for line in open(SCH, encoding="utf-8-sig"):
    line = line.strip()
    if not line.startswith("{"):
        continue
    head, _, body = line.partition("||")
    try:
        t = json.loads(head)
        d = json.loads(body.rstrip("|"))
    except Exception:
        continue
    if t.get("type") == "LINE":
        groups.setdefault(d.get("lineGroup"), []).append(
            (d["startX"], d["startY"], d["endX"], d["endY"]))

pins = []
for a, b, _r in SIGNALS:
    pins.append(a)
    pins.append(b)

kill = set()
for g, segs in groups.items():
    if not g:
        continue
    for (x1, y1, x2, y2) in segs:
        for (px, py) in pins:
            if (abs(x1 - px) < 0.6 and abs(y1 - py) < 0.6) or (abs(x2 - px) < 0.6 and abs(y2 - py) < 0.6):
                kill.add(g)
                break

plans = []
for (a, b, route) in SIGNALS:
    pts = [list(a)] + route + [list(b)]
    plans.append({"line": pts})

js = """const DELETE = %s;
const PLANS = %s;
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P2_MCU' };
const out = { removed: 0, added: 0, log: [] };
for (const g of DELETE) {
  const r = await eda.sch_SourcePrimitiveWire.remove({ ...ctx, primitiveId: g });
  if (r.ok) out.removed++; else out.log.push('rm:' + r.error.code);
}
for (const p of PLANS) {
  const r = await eda.sch_SourcePrimitiveWire.add({ ...ctx, line: p.line });
  if (r.ok) out.added++; else out.log.push('add:' + r.error.code);
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 30000 }).catch(() => false);
return out;
""" % (json.dumps(sorted(kill)), json.dumps(plans))

open(OUT, "w", encoding="utf-8").write(js)
print("groups to delete:", len(kill), "->", OUT)
