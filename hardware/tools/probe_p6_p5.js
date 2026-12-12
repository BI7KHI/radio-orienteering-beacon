const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const out = {};
async function ctxOf(pageName) {
  const pg = (b.schematic.page || []).find(p => p.name === pageName);
  await eda.dmt_EditorControl.openDocument(pg.uuid);
  await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 30000).catch(() => false);
  await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
  return { projectId: info.uuid, schematicName: b.schematic.name, pageName };
}
for (const page of ['P6_Antenna', 'P5_PA_3V5']) {
  const ctx = { ...(await ctxOf(page)) };
  const rr = await eda.sch_Document.getElementsInRegion({ ...ctx, region: { minX: -100, minY: -100, maxX: 1800, maxY: 1200 }, types: ['Component'] });
  out[page] = [];
  for (const e of (rr.value || [])) {
    const d = await eda.sch_SourcePrimitiveComponent.get({ ...ctx, primitiveId: e.primitiveId });
    out[page].push({ ref: e.designator, id: e.primitiveId, x: d.ok ? d.value.x : null, y: d.ok ? d.value.y : null, pins: d.ok ? d.value.pins.map(p => ({ n: p.pinNumber, x: p.x, y: p.y })) : null });
  }
}
return out;
