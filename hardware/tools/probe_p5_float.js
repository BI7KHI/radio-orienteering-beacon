const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P5_PA_3V5');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 20000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('w', 1200, r));
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P5_PA_3V5' };
const ids = ['bca02ad9651b920b', '9670b24d78909475', '72cc047a1516ec63', 'ba8dc83112e48b32'];
const out = [];
for (const id of ids) {
  try {
    const d = await eda.sch_SourcePrimitiveComponent.get({ ...ctx, primitiveId: id });
    out.push(d.ok ? { id, ref: d.value.designator, x: d.value.x, y: d.value.y, pins: (d.value.pins || []).map(p => ({ n: p.pinName, num: p.pinNumber, x: p.x, y: p.y })) } : { id, err: d.error });
  } catch (e) { out.push({ id, err: e.code }); }
}
return out;
