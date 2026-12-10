// Finish P6 recovery: 2 missing labels + new U7 (TLV9301) stub wiring with net labels
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const page = (b.schematic.page || []).find(p => (p.name || '').includes('P6'));
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: page.name };
const out = { labels: [], wires: [], u7labels: [] };

for (const l of [{ net: 'MOD_SERIES', x: 370, y: 290 }, { net: 'MOD_FB', x: 140, y: 260 }]) {
  try { const r = await eda.sch_SourcePrimitiveAttribute.addNetLabel({ ...ctx, net: l.net, x: l.x, y: l.y, rotation: 0, mirror: false });
    out.labels.push({ net: l.net, ok: r.ok ? r.value : r.error }); } catch (e) { out.labels.push({ net: l.net, err: e.code || String(e) }); }
}

// U7 pins: +IN(60,250) V-(100,220) -IN(60,270) OUT(140,260) V+(100,300)
const STUBS = [
  { net: 'MOD_DRV', line: [[140, 260], [160, 260]], lx: 160, ly: 260 },
  { net: 'TONE_1K', line: [[60, 250], [40, 250]], lx: 40, ly: 250 },
  { net: 'MOD_FB', line: [[60, 270], [40, 270]], lx: 40, ly: 270 },
  { net: 'GND', line: [[100, 220], [100, 200]], lx: 100, ly: 200 },
  { net: '+12V', line: [[100, 300], [100, 320]], lx: 100, ly: 320 },
];
for (const s of STUBS) {
  try { const w = await eda.sch_SourcePrimitiveWire.add({ ...ctx, line: s.line, net: s.net });
    out.wires.push({ net: s.net, ok: w.ok ? w.value : w.error }); } catch (e) { out.wires.push({ net: s.net, err: e.code || String(e) }); }
  try { const l = await eda.sch_SourcePrimitiveAttribute.addNetLabel({ ...ctx, net: s.net, x: s.lx, y: s.ly, rotation: 0, mirror: false });
    out.u7labels.push({ net: s.net, ok: l.ok ? l.value : l.error }); } catch (e) { out.u7labels.push({ net: s.net, err: e.code || String(e) }); }
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 40000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 40000 }).catch(() => false);
return out;
