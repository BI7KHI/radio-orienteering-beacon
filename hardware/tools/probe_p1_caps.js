const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P1_BMS');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 20000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('w', 1500, r));
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P1_BMS' };
const rr = await eda.sch_Document.getElementsInRegion({ ...ctx, region: { minX: -200, minY: -200, maxX: 3000, maxY: 3000 }, types: ['Component', 'Wire'] });
const comps = (rr.value || []).filter(e => e.type === 'Component');
const wires = (rr.value || []).filter(e => e.type === 'Wire');
const want = ['C63', 'C64', 'C65', 'C68', 'C69', 'C70', 'C71', 'C72', 'R58', 'R59', 'C56', 'C57', 'C58', 'R57'];
const out = { comps: {}, wireCount: wires.length, sampleWires: [] };
for (const c of comps) {
  if (!want.includes(c.designator)) continue;
  const d = await eda.sch_SourcePrimitiveComponent.get({ ...ctx, primitiveId: c.primitiveId });
  out.comps[c.designator] = { id: c.primitiveId, x: c.x, y: c.y, pins: d.ok && d.value ? (d.value.pins || []).map(p => ({ num: p.pinNumber, x: p.x, y: p.y })) : [] };
}
// sample wires near those caps (region x 690..1160, y 640..800)
for (const w of wires) {
  const l = w.line || [];
  if (l.length && l[0][0] > 660 && l[0][0] < 1170 && l[0][1] > 380 && l[0][1] < 820) out.sampleWires.push({ net: w.net, line: l });
}
return out;
