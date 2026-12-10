const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P6_PA_144');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 20000).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 1200, r));
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: pg.name };
const out = {};
for (const [ref, id] of [['U7', 'ed246bd740e83098'], ['R11', 'ba3461d0ce58d44d'], ['Q6', '8d33849db4faa2bf']]) {
  const g = await eda.sch_SourcePin.getGeometry({ ...ctx, primitiveId: id });
  out[ref] = g.ok ? g.value.map(p => ({ n: p.pinName, num: p.pinNumber, x: p.x, y: p.y, side: p.side })) : g.error;
}
const r = await eda.sch_Document.getElementsInRegion({ ...ctx, region: { minX: 30, minY: 200, maxX: 300, maxY: 400 }, types: ['Component'] });
out.comps = (r.value || []).map(e => ({ ref: e.designator, x: e.x, y: e.y }));
return out;
