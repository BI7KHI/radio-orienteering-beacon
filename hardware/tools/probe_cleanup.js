const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const out = {};
for (const name of ['P4_Synth', 'P7_Antenna', 'P3_MCU']) {
  const pg = (b.schematic.page || []).find(p => p.name === name);
  await eda.dmt_EditorControl.openDocument(pg.uuid);
  await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 20000).catch(() => false);
  await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 20000 }).catch(() => false);
  await new Promise(r => eda.sys_Timer.setTimeoutTimer('w', 600, r));
  const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: name };
  const r = await eda.sch_Document.getElementsInRegion({ ...ctx, region: { minX: -200, minY: -200, maxX: 3000, maxY: 3000 }, types: ['Text', 'NetLabel', 'Wire'] });
  const els = r.value || [];
  out[name] = {
    texts: els.filter(e => e.type === 'Text').map(e => ({ id: e.primitiveId, text: e.text })),
    labels: els.filter(e => e.type === 'NetLabel').map(e => ({ id: e.primitiveId, net: e.net, x: e.x, y: e.y })),
    smallWires: els.filter(e => e.type === 'Wire').filter(e => {
      const l = e.line || [];
      if (l.length < 2) return true;
      let len = 0;
      for (let i = 1; i < l.length; i++) len += Math.abs(l[i][0] - l[i - 1][0]) + Math.abs(l[i][1] - l[i - 1][1]);
      return len <= 20;
    }).map(e => ({ id: e.primitiveId, net: e.net, line: e.line })),
  };
}
return out;
