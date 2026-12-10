// place the BMS page parts
const PARTS = [["C2932680", 120, 700, 0, "J9"], ["C14663", 200, 760, 90, "C40"], ["C14663", 200, 730, 90, "C41"], ["C14663", 200, 700, 90, "C42"], ["C14663", 200, 670, 90, "C43"], ["C4046643", 260, 760, 90, "R40"], ["C4046643", 260, 730, 90, "R41"], ["C4046643", 260, 700, 90, "R42"], ["C700826", 260, 640, 90, "RT2"], ["C2876946", 420, 640, 0, "U10"], ["C20917", 560, 700, 0, "Q9"], ["C20917", 560, 640, 0, "Q10"], ["C601094", 640, 690, 90, "R43"], ["C970725", 720, 420, 0, "U11"], ["C2765186", 700, 250, 0, "J10"], ["C81968", 860, 420, 0, "U12"], ["C727158", 980, 640, 0, "Q11"], ["C22355741", 980, 540, 0, "SW3"], ["C124375", 1080, 640, 90, "J11"], ["C269696", 660, 520, 90, "R44"], ["C269696", 660, 490, 90, "R45"], ["C25803", 900, 520, 90, "R46"], ["C25803", 1040, 640, 90, "R47"], ["C14663", 760, 520, 90, "C44"], ["C440198", 880, 520, 90, "C45"], ["C14663", 960, 520, 90, "C46"], ["C14663", 1040, 560, 90, "C47"]];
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
