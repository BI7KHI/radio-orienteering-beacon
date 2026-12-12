// Bump title-block version to V2.0 on all pages and fix P4 note (drop T2.8 reference)
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const out = { pages: [], p4: [] };
async function openPage(name) {
  const pg = (b.schematic.page || []).find(p => p.name === name);
  await eda.dmt_EditorControl.openDocument(pg.uuid);
  await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 20000).catch(() => false);
  await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 20000 }).catch(() => false);
  await new Promise(r => eda.sys_Timer.setTimeoutTimer('w', 700, r));
  return { projectId: info.uuid, schematicName: b.schematic.name, pageName: name };
}
// P4 note fix
let ctx = await openPage('P4_Synth');
try { await eda.sch_SourcePrimitiveText.remove({ ...ctx, primitiveId: 'cb6e3e252b87c0ca' }); } catch (e) {}
try {
  const a = await eda.sch_SourcePrimitiveText.add({ ...ctx, x: 510, y: 251, text: '25 MHz XTAL +-20 ppm + NTC table -> residual +-5 ppm (rule T2.6: 50 ppm)' });
  out.p4.push(a.ok ? 1 : a.error);
} catch (e) { out.p4.push(e.code); }

// title block version on every page
for (const pg of (b.schematic.page || [])) {
  await eda.dmt_EditorControl.openDocument(pg.uuid);
  await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 20000).catch(() => false);
  await new Promise(r => eda.sys_Timer.setTimeoutTimer('v', 600, r));
  try {
    const pi = await eda.dmt_Schematic.getSchematicPageInfo(pg.uuid);
    if (!pi || !pi.titleBlockData || !pi.titleBlockData.Version) { out.pages.push({ page: pg.name, err: 'no Version' }); continue; }
    const r = await eda.dmt_Schematic.modifySchematicPageTitleBlock(true, {
      Version: { showTitle: true, showValue: true, value: 'V2.1' },
    });
    out.pages.push({ page: pg.name, ok: r ? 1 : 0 });
  } catch (e) { out.pages.push({ page: pg.name, err: (e.code || String(e)) }); }
  await eda.dmt_Project.waitForReady().catch(() => false);
}
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 30000 }).catch(() => false);
return out;
