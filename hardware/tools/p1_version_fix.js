const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P1_BMS');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 20000).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('w', 1500, r));
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P1_BMS' };
try { await eda.sch_Document.getElementsInRegion({ ...ctx, region: { minX: -200, minY: -200, maxX: 2000, maxY: 1400 }, types: ['Text'] }); } catch (e) {}
const pi = await eda.dmt_Schematic.getSchematicPageInfo(pg.uuid);
const before = pi && pi.titleBlockData && pi.titleBlockData.Version ? pi.titleBlockData.Version.value : null;
const r = await eda.dmt_Schematic.modifySchematicPageTitleBlock(true, {
  Version: { showTitle: true, showValue: true, value: 'V2.1' },
});
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 20000 }).catch(() => false);
const pi2 = await eda.dmt_Schematic.getSchematicPageInfo(pg.uuid);
const after = pi2 && pi2.titleBlockData && pi2.titleBlockData.Version ? pi2.titleBlockData.Version.value : null;
return { before, ok: r, after };
