// place the shared direct-sampling resistors for the dual-band VSWR detector
const PARTS = [["P6_PA_144", "C21190", 560, 180, 0, "R63"], ["P5_PA_3V5", "C21190", 560, 180, 0, "R64"], ["P7_Antenna", "C21190", 560, 560, 0, "R65"], ["P7_Antenna", "C21190", 560, 300, 0, "R66"]];
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const out = { placed: [], fail: [] };
for (const [page, lcsc, x, y, rot, des] of PARTS) {
  const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: page };
  try {
    const got = await eda.lib_Device.getByLcscIds(lcsc);
    const d = Array.isArray(got) ? got[0] : got;
    if (!d || !d.symbol) { out.fail.push(des + ':nodev'); continue; }
    const r = await eda.sch_SourcePrimitiveComponent.add({
      ...ctx, libraryUuid: d.symbol.libraryUuid, name: d.name,
      x, y, rotation: rot, mirror: false, designator: des
    });
    if (r.ok) out.placed.push(des + '=' + r.value.primitiveId);
    else out.fail.push(des + ':' + r.error.code);
  } catch (e) { out.fail.push(des + ':EXC'); }
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 20000 }).catch(() => false);
return out;
