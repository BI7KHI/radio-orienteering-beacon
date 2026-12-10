// add EC11 encoder + buzzer + SSD1306 module to P3_MCU
const PAGE = 'P3_MCU';
const PARTS = [["C9900001788", 300, 150, 0, "ENC1"], ["C9900012728", 600, 160, 0, "BZ1"], ["C2931719", 660, 140, 0, "Q13"], ["C9900004566", 800, 150, 0, "OLED1"], ["C25803", 420, 200, 90, "R31"], ["C25803", 460, 200, 90, "R32"], ["C25803", 500, 200, 90, "R33"], ["C21190", 540, 140, 90, "R34"], ["C14663", 420, 120, 90, "C51"], ["C14663", 460, 120, 90, "C52"], ["C14663", 500, 120, 90, "C53"]];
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
