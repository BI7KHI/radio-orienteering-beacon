const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P5_PA_3V5');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 30000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P5_PA_3V5' };
const rr = await eda.sch_Document.getElementsInRegion({ ...ctx, region: { minX: -100, minY: 300, maxX: 800, maxY: 800 }, types: ['Component'] });
const ids = {};
for (const e of (rr.value || [])) ids[e.designator] = e.primitiveId;
const out = { ids: {} };
for (const ref of ['U5', 'D6', 'C17', 'C18', 'R13', 'L2']) {
  out.ids[ref] = ids[ref] || null;
  if (ids[ref]) out[ref] = await eda.sch_SourcePrimitiveComponent.remove({ ...ctx, primitiveId: ids[ref], withWires: true });
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 1500, r));
return out;
