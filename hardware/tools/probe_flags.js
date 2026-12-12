const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const out = {};
for (const name of ['P4_Synth', 'P7_Antenna', 'P3_MCU', 'P5_PA_3V5']) {
  const pg = (b.schematic.page || []).find(p => p.name === name);
  await eda.dmt_EditorControl.openDocument(pg.uuid);
  await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 20000).catch(() => false);
  await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 20000 }).catch(() => false);
  await new Promise(r => eda.sys_Timer.setTimeoutTimer('w', 600, r));
  const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: name };
  const r = await eda.sch_Document.getElementsInRegion({ ...ctx, region: { minX: -200, minY: -200, maxX: 3000, maxY: 3000 }, types: ['NetFlag', 'Text'] });
  const els = r.value || [];
  out[name] = {
    flags: els.filter(e => e.type === 'NetFlag').map(e => ({ id: e.primitiveId, net: e.net, x: e.x, y: e.y })),
    texts: els.filter(e => e.type === 'Text').map(e => ({ id: e.primitiveId, text: e.text })),
  };
}
return out;
