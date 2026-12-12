const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P4_Synth');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 20000).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('w', 900, r));
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P4_Synth' };
const REPL = [
  { oldId: '21c4115b6d73cae6', x: 510, y: 273, text: 'CLK0 = 3.510-3.600 MHz (A1A, 1-5 W); CLK1 disabled, pin 9 NC' },
  { oldId: '98e8815738008b5c', x: 510, y: 207, text: 'I2C 4.7k pull-ups; CLK0 -> J1 (3.5 MHz PA)' },
];
const out = [];
for (const r of REPL) {
  try { await eda.sch_SourcePrimitiveText.remove({ ...ctx, primitiveId: r.oldId }); } catch (e) {}
  try { const a = await eda.sch_SourcePrimitiveText.add({ ...ctx, text: r.text, x: r.x, y: r.y }); out.push(a.ok ? 1 : a.error); } catch (e) { out.push(e.code); }
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 30000 }).catch(() => false);
return out;
