const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const page = (b.schematic.page || []).find(p => p.name === 'P5_PA_3V5');
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: page.name };
const LIB = '0819f05c4eef4c71ace90d822a990e87';
const ITEMS = [
  { old: '1a60aa470a62a108', ref: 'L2', name: 'YNR6045-220M', x: 180, y: 525 },
  { old: '59a27768f597a8ed', ref: 'L6', name: 'ANR6045T1R0N', x: 440, y: 300 },
];
const out = [];
for (const it of ITEMS) {
  try { const r = await eda.sch_SourcePrimitiveComponent.remove({ ...ctx, primitiveId: it.old }); out.push({ ref: it.ref, remove: r.ok ? 1 : r.error }); } catch (e) { out.push({ ref: it.ref, remove: 'ERR' }); }
  await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 20000 }).catch(() => false);
  try {
    const r = await eda.sch_SourcePrimitiveComponent.add({ ...ctx, libraryUuid: LIB, name: it.name, x: it.x, y: it.y, designator: it.ref, rotation: 0, mirror: false });
    out.push({ ref: it.ref, add: r.ok ? r.value : r.error });
  } catch (e) { out.push({ ref: it.ref, add: 'ERR ' + (e.code || String(e)) }); }
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 40000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 30000 }).catch(() => false);
return out;
