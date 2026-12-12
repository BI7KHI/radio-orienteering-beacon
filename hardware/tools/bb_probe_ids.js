const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P5_PA_3V5');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 30000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P5_PA_3V5' };
const out = {};
for (const id of ['9670b24d78909475', '72cc047a1516ec63', '82524d62e99e58d4']) {
  const d = await eda.sch_SourcePrimitiveComponent.get({ ...ctx, primitiveId: id });
  out[id] = d.ok ? { designator: d.value.designator, subPartName: d.value.subPartName, pins: (d.value.pins || []).map(p => ({ n: p.pinNumber, x: p.x, y: p.y })) } : d.error;
}
return out;
