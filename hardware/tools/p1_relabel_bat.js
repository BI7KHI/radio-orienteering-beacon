// Try to clear P1 ONENETNAME by re-creating the BAT_B+/BAT_B- net labels
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P1_BMS');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 20000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('w', 1000, r));
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P1_BMS' };
const LBL = [
  { id: '7277a97e93b688a5', net: 'BAT_B+', x: 102.5, y: 550 },
  { id: '356f1d8652d6dee2', net: 'BAT_B+', x: 320, y: 565 },
  { id: '37eef9bdbb92ad60', net: 'BAT_B-', x: 320, y: 605 },
  { id: 'e105509dbcf936b1', net: 'BAT_B-', x: 230, y: 650 },
];
const out = [];
for (const l of LBL) {
  try { await eda.sch_SourcePrimitiveAttribute.removeNetLabel({ ...ctx, primitiveId: l.id }); } catch (e) {}
  try { const r = await eda.sch_SourcePrimitiveAttribute.addNetLabel({ ...ctx, net: l.net, x: l.x, y: l.y }); out.push(r.ok ? 'ok' : r.error); } catch (e) { out.push(e.code); }
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 30000 }).catch(() => false);
return out;
