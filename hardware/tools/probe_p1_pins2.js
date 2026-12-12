const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P1_BMS');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 20000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('w', 1200, r));
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P1_BMS' };
const ids = {
  U10: '18439730cf71d3c8', U11: '9c39aa6f18bb1a8c', R53: null, R43: '1024e3a865d3bc21',
  R40: 'c29260d08e5e698e', R41: 'd1c987cc6aa2741e', R42: 'ab5c5a9923d91c83',
  C7: '5087dfa0ae131ae1', C8: 'c8cbc7b6db172cec', C48: '1a40b120d39845c5',
  R55: null, R56: null, R57: '745ee160b8b3f371', L1: null, C55: null, R46: '55851a0d74079c4c', RT2: '6a10c912ee35dfdd',
};
// fill unknown ids by scanning components
const rr = await eda.sch_Document.getElementsInRegion({ ...ctx, region: { minX: -200, minY: -200, maxX: 1300, maxY: 900 }, types: ['Component'] });
for (const e of (rr.value || [])) {
  if (ids[e.designator] === null) ids[e.designator] = e.primitiveId;
}
const out = { ids, pins: {} };
for (const [ref, id] of Object.entries(ids)) {
  if (!id) { out.pins[ref] = 'NO ID'; continue; }
  try { const d = await eda.sch_SourcePrimitiveComponent.get({ ...ctx, primitiveId: id }); out.pins[ref] = d.ok && d.value ? (d.value.pins || []).map(p => ({ num: p.pinNumber, name: p.pinName, x: p.x, y: p.y })) : d.error; } catch (e) { out.pins[ref] = String(e); }
}
return out;
