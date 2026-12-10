// rewire P3 USB1 after the C2765186 swap (pins now at x=845)
const PAGE = 'P3_MCU';
const DELETE = %DELETE%;
const ADDS = %ADDS%;
const NC = %NC%;
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: PAGE };
const out = { removed: 0, added: 0, nc: [], fail: [] };
for (const id of DELETE) {
  const r = await eda.sch_SourcePrimitiveWire.remove({ ...ctx, primitiveId: id });
  if (r.ok) out.removed++; else out.fail.push('rm:' + id.slice(0, 8) + ':' + r.error.code);
}
for (const a of ADDS) {
  const r = await eda.sch_SourcePrimitiveWire.add({ ...ctx, line: a.line, net: a.net });
  if (r.ok) out.added++; else out.fail.push('add:' + a.net + ':' + r.error.code);
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
const g = await eda.sch_SourcePin.getGeometry({ ...ctx, primitiveId: NC.comp });
if (g.ok) {
  for (const nm of NC.names) {
    const p = g.value.find(x => String(x.pinName).toUpperCase() === nm.toUpperCase());
    if (!p) { out.fail.push('nopin:' + nm); continue; }
    try {
      const r = await eda.sch_SourcePin.setNoConnect({ ...ctx, primitiveId: NC.comp, pinId: p.pinId, noConnect: true });
      if (r.ok) out.nc.push(nm); else out.fail.push('nc:' + nm + ':' + r.error.code);
    } catch (e) { out.fail.push('ncEXC:' + nm); }
  }
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 20000 }).catch(() => false);
return out;
