// Add the three cross-page net stubs that route_page.py cannot route (single-pin nets on P6)
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const page = (b.schematic.page || []).find(p => p.name === 'P6_PA_144');
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: page.name };
const STUBS = [
  { net: 'CLK_144', line: [[25, 560], [25, 580]], lx: 25, ly: 580 },
  { net: 'TX_FWD', line: [[505, 280], [525, 280]], lx: 525, ly: 280 },
  { net: 'TONE_1K', line: [[40, 310], [20, 310]], lx: 20, ly: 310 },
];
const out = [];
for (const s of STUBS) {
  try { const w = await eda.sch_SourcePrimitiveWire.add({ ...ctx, line: s.line, net: s.net }); out.push({ net: s.net, wire: w.ok ? 1 : w.error }); } catch (e) { out.push({ net: s.net, err: e.code || String(e) }); }
  try { const l = await eda.sch_SourcePrimitiveAttribute.addNetLabel({ ...ctx, net: s.net, x: s.lx, y: s.ly, rotation: 0, mirror: false }); out.push({ net: s.net, label: l.ok ? 1 : l.error }); } catch (e) { out.push({ net: s.net, err: e.code || String(e) }); }
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 40000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 40000 }).catch(() => false);
return out;
