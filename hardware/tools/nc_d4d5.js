const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P7_Antenna' };
const out = [];
for (const [comp, pin] of [['b3b9feff2eed78ca', 2], ['b1fffec8f3ef37de', 2]]) {
  const g = await eda.sch_SourcePin.getGeometry({ ...ctx, primitiveId: comp });
  if (!g.ok) { out.push('geo'); continue; }
  const p = g.value.find(x => String(x.pinNumber) === String(pin));
  if (!p) { out.push('nopin'); continue; }
  const r = await eda.sch_SourcePin.setNoConnect({ ...ctx, primitiveId: comp, pinId: p.pinId, noConnect: true });
  out.push(comp.slice(0,6) + ':' + (r.ok ? 'nc' : (r.error && r.error.code)));
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 15000 }).catch(() => false);
return out;