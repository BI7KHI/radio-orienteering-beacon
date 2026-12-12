const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P1_BMS');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 20000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('w', 1100, r));
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P1_BMS' };
const out = { ncPrims: [], u13: null };
// try querying NoConnect primitives
for (const t of [['NoConnect'], ['NoConnect', 'Component', 'Wire']]) {
  try {
    const r = await eda.sch_Document.getElementsInRegion({ ...ctx, region: { minX: -500, minY: -500, maxX: 3000, maxY: 2000 }, types: t });
    if (r && r.ok && (r.value || []).length) {
      out.ncPrims = (r.value || []).map(e => ({ type: e.type, id: e.primitiveId, x: e.x, y: e.y }));
      break;
    }
  } catch (e) { out.ncErr = (out.ncErr || []).concat(String(e)); }
}
// U13 geometry
const rr = await eda.sch_Document.getElementsInRegion({ ...ctx, region: { minX: -500, minY: -500, maxX: 3000, maxY: 2000 }, types: ['Component'] });
const u13 = (rr.value || []).find(e => e.designator === 'U13');
if (u13) {
  const g = await eda.sch_SourcePin.getGeometry({ ...ctx, primitiveId: u13.primitiveId });
  out.u13 = { id: u13.primitiveId, x: u13.x, y: u13.y, pins: g.ok ? g.value : g.error };
}
return out;
