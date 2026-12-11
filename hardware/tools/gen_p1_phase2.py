#!/usr/bin/env python3
"""Generate P1 phase-2 script: add BQ25792/CH224Q + passives and stub every pin to its net."""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
P1 = json.loads(open(os.path.join(ROOT, "hardware", "docs", "_work", "_p1_all.json"), encoding="utf-8-sig").read())["value"]

ADDS = [
    {"ref": "U11", "lcsc": "C2862876", "x": 900, "y": 600},   # BQ25792RQMR
    {"ref": "U13", "lcsc": "C46061833", "x": 690, "y": 620},  # CH224Q
    {"ref": "L1",  "lcsc": "C2849532", "x": 700, "y": 520},   # 1.5uH 6x6
    {"ref": "R53", "lcsc": "C601097",  "x": 760, "y": 520},   # 10mR
    {"ref": "R54", "lcsc": "C144677",  "x": 700, "y": 760},   # 24k
    {"ref": "R55", "lcsc": "C25803",   "x": 940, "y": 520},   # 100k
    {"ref": "R56", "lcsc": "C844929",  "x": 1000, "y": 520},  # 47k
    {"ref": "R57", "lcsc": "C25804",   "x": 1060, "y": 520},  # 10k
    {"ref": "R58", "lcsc": "C25804",   "x": 820, "y": 520},   # 10k (BATP 串联暂用 10k? 见备注)
    {"ref": "R59", "lcsc": "C325663",  "x": 1120, "y": 520},  # 10.5k PROG -> 3S/12.6V default
    {"ref": "C55", "lcsc": "C15850",   "x": 920, "y": 680},   # REGN 10uF
    {"ref": "C56", "lcsc": "C1588",    "x": 980, "y": 680},   # BTST1 1nF? -> 1nF 用于 SDRV, 见备注
    {"ref": "C57", "lcsc": "C1588",    "x": 1040, "y": 680},
    {"ref": "C58", "lcsc": "C1588",    "x": 1100, "y": 680},
    {"ref": "C59", "lcsc": "C15849",   "x": 760, "y": 760},   # CH224Q VHV 1uF
    {"ref": "C60", "lcsc": "C15850",   "x": 820, "y": 760},   # VBUS 10uF
    {"ref": "C61", "lcsc": "C15850",   "x": 880, "y": 760},   # VBUS 10uF
    {"ref": "C62", "lcsc": "C14663",   "x": 940, "y": 760},   # VBUS 0.1uF
    {"ref": "C63", "lcsc": "C15850",   "x": 1000, "y": 760},  # PMID 10uF
    {"ref": "C64", "lcsc": "C15850",   "x": 1060, "y": 760},  # PMID 10uF
    {"ref": "C65", "lcsc": "C14663",   "x": 1120, "y": 760},  # PMID 0.1uF
    {"ref": "C66", "lcsc": "C15850",   "x": 800, "y": 680},   # BAT 10uF
    {"ref": "C67", "lcsc": "C15850",   "x": 860, "y": 680},   # BAT 10uF
    {"ref": "C68", "lcsc": "C45783",   "x": 760, "y": 440},   # SYS 22uF
    {"ref": "C69", "lcsc": "C45783",   "x": 820, "y": 440},   # SYS 22uF
    {"ref": "C70", "lcsc": "C14663",   "x": 880, "y": 440},   # SYS 0.1uF
]

# pin-number -> net for BQ25792 (datasheet table 7-1)
BQ = {
    "1": None, "2": "USB_VBUS", "3": "USB_VBUS", "4": "BTST1_C", "5": "REGN_C",
    "6": None, "7": None, "8": "USB_VBUS", "9": "USB_VBUS", "10": "GND", "11": "GND",
    "12": None, "13": "GND", "14": "I2C_SCL", "15": "I2C_SDA", "16": "NTC_TS",
    "17": "ILIM_C", "18": "BATP_C", "19": "BTST2_C", "20": "PROG_C", "21": None,
    "22": "BAT_CHG", "23": "BAT_CHG", "24": "SDRV_C", "25": "SYS_C", "26": "SW2_C",
    "27": "GND", "28": "SW1_C", "29": "PMID_C", "30": "GND", "EPAD": "GND", "EP": "GND",
}
CH = {
    "0": "GND", "1": "USB_VBUS", "2": None, "3": None, "4": None, "5": None,
    "6": "USB_CC2", "7": "USB_CC1", "8": "USB_VBUS", "9": "CFG1_C", "10": None,
    "11": "GND",
}
PASS = {
    "L1": {"1": "SW1_C", "2": "SW2_C"},
    "R53": {"1": "BAT_CHG", "2": "BAT_B+"},
    "R54": {"1": "CFG1_C", "2": "GND"},
    "R55": {"1": "REGN_C", "2": "ILIM_C"},
    "R56": {"1": "ILIM_C", "2": "GND"},
    "R57": {"1": "REGN_C", "2": "NTC_TS"},
    "R58": {"1": "BATP_C", "2": "BAT_B+"},
    "R59": {"1": "PROG_C", "2": "GND"},
    "C55": {"1": "REGN_C", "2": "GND"},
    "C56": {"1": "SDRV_C", "2": "GND"},
    "C57": {"1": "BTST2_C", "2": "SW2_C"},
    "C58": {"1": "BTST1_C", "2": "SW1_C"},
    "C59": {"1": "USB_VBUS", "2": "GND"},
    "C60": {"1": "USB_VBUS", "2": "GND"},
    "C61": {"1": "USB_VBUS", "2": "GND"},
    "C62": {"1": "USB_VBUS", "2": "GND"},
    "C63": {"1": "PMID_C", "2": "GND"},
    "C64": {"1": "PMID_C", "2": "GND"},
    "C65": {"1": "PMID_C", "2": "GND"},
    "C66": {"1": "BAT_CHG", "2": "GND"},
    "C67": {"1": "BAT_CHG", "2": "GND"},
    "C68": {"1": "SYS_C", "2": "GND"},
    "C69": {"1": "SYS_C", "2": "GND"},
    "C70": {"1": "SYS_C", "2": "GND"},
}
MAP = {"U11": BQ, "U13": CH}
MAP.update(PASS)

# extra stubs on existing passive pins (reuse C45/C49 as BAT caps)
def pin_xy(ref, num):
    c = next((c for c in P1["comps"] if c["ref"] == ref), None)
    if not c:
        return None
    p = next((p for p in c["pins"] if p["num"] == num), None)
    return [round(p["x"], 2), round(p["y"], 2)] if p else None

extras = []
for ref, num in (("C45", "1"), ("C49", "2")):
    xy = pin_xy(ref, num)
    if xy:
        extras.append({"x": xy[0], "y": xy[1], "net": "BAT_CHG"})

JS = """
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P1_BMS');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 20000).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 1200, r));
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P1_BMS' };
const ADDS = __ADDS__;
const MAP = __MAP__;
const EXTRA = __EXTRA__;
const out = { added: [], stubs: [], nc: [], extra: [] };
function route(x1, y1, x2, y2) { return [[x1, y1], [x2, y2]]; }
for (const a of ADDS) {
  let dev = null;
  try { dev = await eda.lib_Device.getByLcscIds(a.lcsc); } catch (e) { out.added.push({ ref: a.ref, err: 'lookup' }); continue; }
  if (!dev || !dev.name) { out.added.push({ ref: a.ref, err: 'no device ' + a.lcsc }); continue; }
  try {
    const r = await eda.sch_SourcePrimitiveComponent.add({ ...ctx, libraryUuid: dev.libraryUuid, name: dev.name, x: a.x, y: a.y, designator: a.ref, rotation: 0, mirror: false });
    out.added.push({ ref: a.ref, id: r.ok ? r.value.primitiveId : null, err: r.ok ? null : r.error });
  } catch (e) { out.added.push({ ref: a.ref, err: e.code || String(e) }); }
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 40000 }).catch(() => false);
const ncPins = [];
for (const a of ADDS) {
  const added = out.added.find(x => x.ref === a.ref && x.id);
  if (!added) continue;
  const m = MAP[a.ref] || {};
  const g = await eda.sch_SourcePin.getGeometry({ ...ctx, primitiveId: added.id });
  if (!g.ok) continue;
  for (const p of g.value) {
    let net = m[p.pinNumber];
    if (net === undefined) net = m[p.pinName];
    if (net === undefined) net = null;
    if (net === null) { ncPins.push({ id: added.id, pinId: p.pinId, ref: a.ref, pin: p.pinNumber }); continue; }
    const dx = (p.x === a.x) ? 15 : (p.x > a.x ? 15 : -15);
    const line = [[p.x, p.y], [p.x + dx, p.y]];
    try { const r = await eda.sch_SourcePrimitiveWire.add({ ...ctx, line, net }); out.stubs.push({ ref: a.ref, pin: p.pinNumber, net, ok: r.ok ? 1 : r.error }); }
    catch (e) { out.stubs.push({ ref: a.ref, pin: p.pinNumber, net, err: e.code || String(e) }); }
  }
}
for (const ex of EXTRA) {
  const line = [[ex.x, ex.y], [ex.x + 15, ex.y]];
  try { const r = await eda.sch_SourcePrimitiveWire.add({ ...ctx, line, net: ex.net }); out.extra.push({ x: ex.x, net: ex.net, ok: r.ok ? 1 : r.error }); }
  catch (e) { out.extra.push({ x: ex.x, net: ex.net, err: e.code }); }
}
for (const n of ncPins) {
  try { const r = await eda.sch_SourcePin.setNoConnect({ ...ctx, primitiveId: n.id, pinId: n.pinId, noConnect: true }); out.nc.push({ ref: n.ref, pin: n.pin, ok: r.ok ? 1 : r.error }); }
  catch (e) { out.nc.push({ ref: n.ref, pin: n.pin, err: e.code }); }
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 40000 }).catch(() => false);
return out;
"""
js = (JS.replace("__ADDS__", json.dumps(ADDS, ensure_ascii=False))
        .replace("__MAP__", json.dumps(MAP, ensure_ascii=False))
        .replace("__EXTRA__", json.dumps(extras)))
open(os.path.join(ROOT, "hardware", "tools", "p1_phase2_add.js"), "w", encoding="utf-8").write(js)
print("adds", len(ADDS), "extras", extras)
