
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P1_BMS');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 20000).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 900, r));
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P1_BMS' };
const PTS = [{"x": 485, "y": 260, "net": "BAT_B+"}, {"x": 575, "y": 280, "net": "BAT_B+"}, {"x": 290, "y": 285, "net": "BAT_B+"}, {"x": 480, "y": 300, "net": "BAT_B+"}];
const out = [];
for (const p of PTS) {
  try {
    const w = await eda.sch_SourcePrimitiveWire.add({ ...ctx, line: [[p.x, p.y], [p.x + 15, p.y]], net: p.net });
    out.push({ x: p.x, y: p.y, net: p.net, ok: w.ok ? 1 : w.error });
  } catch (e) { out.push({ x: p.x, y: p.y, err: e.code }); }
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 30000 }).catch(() => false);
return out;
