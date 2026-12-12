const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P1_BMS');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 20000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('w', 1200, r));
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P1_BMS' };
const rr = await eda.sch_Document.getElementsInRegion({ ...ctx, region: { minX: -200, minY: -200, maxX: 3000, maxY: 3000 }, types: ['Component'] });
const out = {};
for (const e of (rr.value || [])) {
  out[e.designator] = { x: e.x, y: e.y };
}
// page size
const pi = await eda.dmt_Schematic.getSchematicPageInfo(pg.uuid);
return { comps: out, width: pi && pi.titleBlockData && pi.titleBlockData.Width ? pi.titleBlockData.Width.value : null, height: pi && pi.titleBlockData && pi.titleBlockData.Height ? pi.titleBlockData.Height.value : null };
