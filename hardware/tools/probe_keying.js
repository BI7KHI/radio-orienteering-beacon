const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const targets = { P5_PA_3V5: ['Q2', 'R5', 'C27', 'L5', 'U6', 'R16'], P3_MCU: ['SW1', 'R25', 'U3'] };
const out = {};
for (const [pageName, refs] of Object.entries(targets)) {
  const pg = (b.schematic.page || []).find(p => p.name === pageName);
  await eda.dmt_EditorControl.openDocument(pg.uuid);
  await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 30000).catch(() => false);
  await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
  await new Promise(r => eda.sys_Timer.setTimeoutTimer('w' + pageName, 1200, r));
  const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName };
  const rr = await eda.sch_Document.getElementsInRegion({ ...ctx, region: { minX: -500, minY: -500, maxX: 2000, maxY: 1500 }, types: ['Component'] });
  out[pageName] = {};
  for (const e of (rr.value || [])) {
    if (!refs.includes(e.designator)) continue;
    const d = await eda.sch_SourcePrimitiveComponent.get({ ...ctx, primitiveId: e.primitiveId });
    out[pageName][e.designator] = d.ok ? { id: e.primitiveId, x: d.value.x, y: d.value.y, rotation: d.value.rotation, pins: (d.value.pins || []).map(p => ({ num: p.pinNumber, x: p.x, y: p.y })) } : d.error;
  }
}
return out;
