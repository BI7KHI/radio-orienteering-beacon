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
const targets = { P2_Power: ['F1', 'L20'], P5_PA_3V5: ['C13', 'C28', 'C26'], P3_MCU: ['BZ1', 'Q13', 'U3', 'R24'], P4_Synth: ['Y1', 'U4'] };
for (const [pageName, refs] of Object.entries(targets)) {
  const ctx = await ctxOf(pageName);
  const rr = await eda.sch_Document.getElementsInRegion({ ...ctx, region: { minX: -100, minY: -100, maxX: 1800, maxY: 1200 }, types: ['Component'] });
  out[pageName] = {};
  for (const e of (rr.value || [])) {
    if (!refs.includes(e.designator)) continue;
    const d = await eda.sch_SourcePrimitiveComponent.get({ ...ctx, primitiveId: e.primitiveId });
    out[pageName][e.designator] = d.ok ? { id: e.primitiveId, x: d.value.x, y: d.value.y, pins: (d.value.pins || []).map(p => ({ n: p.pinNumber, x: p.x, y: p.y })) } : d.error;
  }
}
return out;
