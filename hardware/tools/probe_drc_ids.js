const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const out = {};
const targets = {
  P2_Power: ['1f54dbe57fb94fa3', '83572fdba8d54b63', '52dcc5c698878714'],
  P1_BMS: ['452428c599d65ecb', '726de484a20d5534', 'a63110d3e1d05c28'],
  P5_PA_3V5: ['7e7c5825815c9c18'],
};
for (const name of Object.keys(targets)) {
  const pg = (b.schematic.page || []).find(p => p.name === name);
  await eda.dmt_EditorControl.openDocument(pg.uuid);
  await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 20000).catch(() => false);
  await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
  await new Promise(r => eda.sys_Timer.setTimeoutTimer('w', 1200, r));
  const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: name };
  const rr = await eda.sch_Document.getElementsInRegion({ ...ctx, region: { minX: -500, minY: -500, maxX: 4000, maxY: 4000 }, types: ['Wire', 'NetLabel'] });
  const els = rr.value || [];
  out[name] = [];
  for (const want of targets[name]) {
    const hit = els.filter(e => e.primitiveId === want);
    out[name].push({ id: want, hits: hit.map(e => ({ type: e.type, net: e.net, line: e.line, x: e.x, y: e.y, text: e.text })) });
  }
  // also all wires whose net name starts with $ in this page
  out[name + '_dollar'] = els.filter(e => e.type === 'Wire' && (e.net || '').startsWith('$'))
    .map(e => ({ id: e.primitiveId, net: e.net, line: e.line }));
}
return out;
