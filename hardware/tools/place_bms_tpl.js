// place the BMS page parts
const PARTS = %PARTS%;
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P7_BMS' };
const out = [];
for (const [lcsc, x, y, rot, hint] of PARTS) {
  try {
    const got = await eda.lib_Device.getByLcscIds(lcsc);
    const d = Array.isArray(got) ? got[0] : got;
    if (!d) { out.push(hint + ':nodev:' + lcsc); continue; }
    const r = await eda.sch_SourcePrimitiveComponent.add({
      ...ctx, libraryUuid: d.symbol.libraryUuid, name: d.name,
      x, y, rotation: rot, mirror: false
    });
    out.push(hint + ':' + (r.ok ? r.value.primitiveId + '/' + (r.value.designator || '') : r.error.code));
  } catch (e) {
    out.push(hint + ':EXC:' + String(e.message).slice(0, 50));
  }
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 30000 }).catch(() => false);
return out;
