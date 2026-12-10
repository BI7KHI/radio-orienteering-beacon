// remove the auto-placed parts, then re-place them with explicit designators
const REMOVE = ["64d35ca17cf6a1de", "3fa4e56bc0c9370c", "4309872620d18d16", "6040cec9e4722583", "5b54d91eb90b1c84", "395a1285bec37328", "61e36e874c2b7f86", "17a76633dd33ed99", "50473b879d35a2d9", "fd6cbe636a922d4c", "ad0d15fe34970336", "bbde3fd0524a8dd7", "39f71b8e2f4dd3d5", "c438fb6427509c71", "dfb96871bd26820c", "c7f872beaebefffd", "4a94d9db7ecc436c", "2c5dd465ce221129", "a99186c200f20293", "fe3d16a93be79bef", "5659df7db4917727", "9f683bd117c50162", "bd3e4f71f0bb8248", "212a5bcfcd7ee4a3", "e234006a2335646b", "4a31caac4230c2bb", "cd122948ecaa5417"];
const PARTS = [["C2932680", 120, 700, 0, "J9"], ["C14663", 200, 760, 90, "C40"], ["C14663", 200, 730, 90, "C41"], ["C14663", 200, 700, 90, "C42"], ["C14663", 200, 670, 90, "C43"], ["C4046643", 260, 760, 90, "R40"], ["C4046643", 260, 730, 90, "R41"], ["C4046643", 260, 700, 90, "R42"], ["C700826", 260, 640, 90, "RT2"], ["C2876946", 420, 640, 0, "U10"], ["C20917", 560, 700, 0, "Q9"], ["C20917", 560, 640, 0, "Q10"], ["C601094", 640, 690, 90, "R43"], ["C970725", 720, 420, 0, "U11"], ["C2765186", 700, 250, 0, "J10"], ["C81968", 860, 420, 0, "U12"], ["C727158", 980, 640, 0, "Q11"], ["C22355741", 980, 540, 0, "SW3"], ["C124375", 1080, 640, 90, "J11"], ["C269696", 660, 520, 90, "R44"], ["C269696", 660, 490, 90, "R45"], ["C25803", 900, 520, 90, "R46"], ["C25803", 1040, 640, 90, "R47"], ["C14663", 760, 520, 90, "C44"], ["C440198", 880, 520, 90, "C45"], ["C14663", 960, 520, 90, "C46"], ["C14663", 1040, 560, 90, "C47"]];
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P7_BMS' };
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
    if (!d) { out.fail.push(des + ':nodev'); continue; }
    const r = await eda.sch_SourcePrimitiveComponent.add({
      ...ctx, libraryUuid: d.symbol.libraryUuid, name: d.name,
      x, y, rotation: rot, mirror: false, designator: des
    });
    if (r.ok) out.placed.push(des + '=' + r.value.primitiveId + '/' + (r.value.designator || ''));
    else out.fail.push(des + ':' + r.error.code);
  } catch (e) {
    out.fail.push(des + ':EXC:' + String(e.message).slice(0, 40));
  }
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 30000 }).catch(() => false);
return out;
