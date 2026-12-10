const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P3_MCU' };
const out = [];
const g = await eda.sch_SourcePin.getGeometry({ ...ctx, primitiveId: '55869ece719212f5' });
if (!g.ok) return ['geo'];
for (const pn of [18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31]) {
  const p = g.value.find(x => String(x.pinNumber) === String(pn));
  if (!p) { out.push('nopin' + pn); continue; }
  const r = await eda.sch_SourcePin.setNoConnect({ ...ctx, primitiveId: '55869ece719212f5', pinId: p.pinId, noConnect: true });
  out.push(pn + ':' + (r.ok ? 'nc' : (r.error && r.error.code)));
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 15000 }).catch(() => false);
return out;