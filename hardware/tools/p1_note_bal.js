const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P1_BMS');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 20000).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 1200, r));
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P1_BMS' };
const r = await eda.sch_Document.getElementsInRegion({ ...ctx, region: { minX: -200, minY: -200, maxX: 3000, maxY: 3000 }, types: ['Text'] });
const target = (r.value || []).find(e => (e.text || '').indexOf('OPEN: internal passive balancing') === 0);
const out = { removed: null, added: [] };
if (target) {
  try { const d = await eda.sch_SourcePrimitiveText.remove({ ...ctx, primitiveId: target.primitiveId }); out.removed = d.ok ? 1 : d.error; } catch (e) { out.removed = e.code; }
  try {
    const a = await eda.sch_SourcePrimitiveText.add({ ...ctx, x: 40, y: 40, text: 'BALANCING: internal (CBI->GND enables, CBO NC); R40-R42=100R cell filters, C7/C8/C48=0.1uF; VDD=R70 1k+C72 1uF, AVDD=C71 1uF only' });
    out.added.push(a.ok ? 1 : a.error);
  } catch (e) { out.added.push(e.code); }
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 30000 }).catch(() => false);
return out;
