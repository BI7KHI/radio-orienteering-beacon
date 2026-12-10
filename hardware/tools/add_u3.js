// add EC11 encoder + buzzer + SSD1306 module to P3_MCU
const PAGE = 'P3_MCU';
const PARTS = [["C9900340103", 305, 595, 0, "U3"]];
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: PAGE };
const out = { placed: [], fail: [] };
for (const [lcsc, x, y, rot, des] of PARTS) {
  try {
    const got = await eda.lib_Device.getByLcscIds(lcsc);
    const d = Array.isArray(got) ? got[0] : got;
    if (!d || !d.symbol) { out.fail.push(des + ':nodev:' + lcsc); continue; }
    const r = await eda.sch_SourcePrimitiveComponent.add({
      ...ctx, libraryUuid: d.symbol.libraryUuid, name: d.name,
      x, y, rotation: rot, mirror: false, designator: des
    });
    if (r.ok) out.placed.push(des + '=' + r.value.primitiveId);
    else out.fail.push(des + ':' + r.error.code);
  } catch (e) { out.fail.push(des + ':EXC:' + String(e.message).slice(0, 40)); }
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 20000 }).catch(() => false);
return out;
