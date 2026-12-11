
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P1_BMS');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 20000).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 1200, r));
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P1_BMS' };
const REM = [{"ref": "R50", "id": "42fcc078217312da"}, {"ref": "C50", "id": "d23c745e1b7497a5"}, {"ref": "R52", "id": "2314439f159ebee2"}, {"ref": "R51", "id": "ac49c2dee9a3558a"}, {"ref": "R49", "id": "90fa05c33696a743"}, {"ref": "R48", "id": "a3787849d0e6434c"}, {"ref": "L1", "id": "63cca257b1d7185e"}, {"ref": "U11", "id": "cfa26e8d0712fb5f"}];
const PTS = [[345, 390], [385, 390], [340, 330], [380, 330], [345, 400], [385, 400], [345, 510], [385, 510], [345, 370], [385, 370], [415, 300], [455, 300], [115, 240], [75, 240], [80, 520], [80, 510], [80, 500], [80, 490], [80, 480], [80, 470], [80, 460], [80, 450], [80, 440], [80, 430], [80, 420], [80, 410], [80, 400], [80, 390], [80, 380], [80, 370], [80, 360], [80, 350], [80, 340], [80, 330], [80, 320], [80, 310], [80, 300], [80, 290], [280, 290], [280, 300], [280, 310], [280, 320], [280, 330], [280, 340], [280, 350], [280, 360], [280, 370], [280, 380], [280, 390], [280, 400], [280, 410], [280, 420], [280, 430], [280, 440], [280, 450], [280, 460], [280, 470], [280, 480], [280, 490], [280, 500], [280, 510], [280, 520], [280, 530]];
const J10ID = '7426fd6268e26e77';
const out = { removed: [], delWires: 0, nc: [] };

const onRemoved = (x, y) => PTS.some(p => Math.abs(p[0] - x) < 0.02 && Math.abs(p[1] - y) < 0.02);
const rr = await eda.sch_Document.getElementsInRegion({ ...ctx, region: { minX: -200, minY: -200, maxX: 3000, maxY: 3000 }, types: ['Wire'] });
for (const e of (rr.value || [])) {
  const hit = (e.line || []).some(pt => onRemoved(pt[0], pt[1]));
  if (hit) {
    try { const d = await eda.sch_SourcePrimitiveWire.remove({ ...ctx, primitiveId: e.primitiveId }); if (d.ok) out.delWires++; } catch (err) {}
  }
}
for (const c of REM) {
  try { const d = await eda.sch_SourcePrimitiveComponent.remove({ ...ctx, primitiveId: c.id }); out.removed.push({ ref: c.ref, ok: d.ok ? 1 : d.error }); }
  catch (e) { out.removed.push({ ref: c.ref, err: e.code }); }
  await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 15000 }).catch(() => false);
}
// J10 D+/D- -> NC (get real pinIds first)
const g = await eda.sch_SourcePin.getGeometry({ ...ctx, primitiveId: J10ID });
if (g.ok) {
  for (const p of g.value) {
    if (p.pinNumber === 'A6' || p.pinNumber === 'A7' || p.pinName === 'A6' || p.pinName === 'A7') {
      try { const r = await eda.sch_SourcePin.setNoConnect({ ...ctx, primitiveId: J10ID, pinId: p.pinId, noConnect: true }); out.nc.push({ pin: p.pinNumber, ok: r.ok ? 1 : r.error }); }
      catch (e) { out.nc.push({ pin: p.pinNumber, err: e.code || String(e) }); }
    }
  }
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 40000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 30000 }).catch(() => false);
return out;
