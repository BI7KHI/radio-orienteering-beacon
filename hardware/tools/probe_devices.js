const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const out = {};
async function pageCtx(pageName) {
  const pg = (b.schematic.page || []).find(p => p.name === pageName);
  await eda.dmt_EditorControl.openDocument(pg.uuid);
  await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 30000).catch(() => false);
  await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
  await new Promise(r => eda.sys_Timer.setTimeoutTimer('w' + pageName, 800, r));
  return { projectId: info.uuid, schematicName: b.schematic.name, pageName };
}
for (const [pageName, refs] of Object.entries({ P1_BMS: ['Q11'], P3_MCU: ['Q13'] })) {
  const ctx = await pageCtx(pageName);
  const rr = await eda.sch_Document.getElementsInRegion({ ...ctx, region: { minX: -500, minY: -500, maxX: 2200, maxY: 1600 }, types: ['Component'] });
  for (const e of (rr.value || [])) {
    if (!refs.includes(e.designator)) continue;
    const d = await eda.sch_SourcePrimitiveComponent.get({ ...ctx, primitiveId: e.primitiveId });
    out[e.designator] = d.ok ? { id: e.primitiveId, ...d.value } : d.error;
  }
}
// net label objects around P5 keying area
const ctx5 = await pageCtx('P5_PA_3V5');
const rr5 = await eda.sch_Document.getElementsInRegion({ ...ctx5, region: { minX: 380, minY: 380, maxX: 560, maxY: 500 }, types: ['NetLabel', 'Text', 'Attribute'] });
out.P5_region = (rr5.value || []).map(e => ({ type: e.type, id: e.primitiveId, text: e.text, net: e.net, x: e.x, y: e.y }));
// P3 region around SW1/R25
const ctx3 = await pageCtx('P3_MCU');
const rr3 = await eda.sch_Document.getElementsInRegion({ ...ctx3, region: { minX: 180, minY: 470, maxX: 480, maxY: 570 }, types: ['NetLabel', 'Text', 'Attribute'] });
out.P3_region = (rr3.value || []).map(e => ({ type: e.type, id: e.primitiveId, text: e.text, net: e.net, x: e.x, y: e.y }));
return out;
