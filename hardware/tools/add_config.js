// swap CH224K + CN3767 for IP2368 (PD3.0 buck-boost charger, 3S)
const REMOVE = [];
const PARTS = [["C325633", 860, 260, 90, "R49"], ["C25803", 920, 260, 90, "R50"], ["C21190", 980, 260, 90, "R51"], ["C325628", 1040, 260, 90, "R52"], ["C15849", 1100, 300, 90, "C50"]];
const PAGE = 'P1_BMS';
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: PAGE };
const out = { removed: 0, placed: [], fail: [] };
for (const id of REMOVE) {
  const r = await eda.sch_SourcePrimitiveComponent.remove({ ...ctx, primitiveId: id });
  if (r.ok) out.removed++; else out.fail.push('rm:' + id + ':' + r.error.code);
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 40000 }).catch(() => false);
for (const [lcsc, x, y, rot, des] of PARTS) {
  try {
    const got = await eda.lib_Device.getByLcscIds(lcsc);
    const d = Array.isArray(got) ? got[0] : got;
    if (!d) { out.fail.push(des + ':nodev:' + lcsc); continue; }
    const r = await eda.sch_SourcePrimitiveComponent.add({
      ...ctx, libraryUuid: d.symbol.libraryUuid, name: d.name,
      x, y, rotation: rot, mirror: false, designator: des
    });
    if (r.ok) out.placed.push(des + '=' + r.value.primitiveId);
    else out.fail.push(des + ':' + r.error.code);
  } catch (e) { out.fail.push(des + ':EXC:' + String(e.message).slice(0, 40)); }
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 30000 }).catch(() => false);
return out;
