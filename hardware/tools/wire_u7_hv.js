// Wire the new TLV9301 (U7) pins to the old net endpoints with orthogonal L routes
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const page = (b.schematic.page || []).find(p => (p.name || '').includes('P6'));
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: page.name };
const ROUTES = [
  { net: 'MOD_DRV', line: [[140, 260], [150, 260], [150, 250], [135, 250]] },
  { net: 'MOD_FB', line: [[60, 270], [50, 270], [50, 262], [135, 262], [135, 260]] },
  { net: 'GND', line: [[100, 220], [100, 210], [150, 210], [150, 270], [135, 270]] },
  { net: 'TONE_1K', line: [[60, 250], [55, 250], [55, 275], [65, 275], [65, 270]] },
  { net: '+12V', line: [[100, 300], [110, 300], [110, 240], [65, 240], [65, 250]] },
];
const log = [];
for (const r of ROUTES) {
  try {
    const res = await eda.sch_SourcePrimitiveWire.add({ ...ctx, line: r.line, net: r.net });
    log.push({ net: r.net, ok: res.ok ? res.value : res.error });
  } catch (e) { log.push({ net: r.net, err: e.code || String(e) }); }
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 40000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 40000 }).catch(() => false);
return log;
