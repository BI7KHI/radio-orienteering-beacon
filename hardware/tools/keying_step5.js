const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P5_PA_3V5');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 30000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P5_PA_3V5' };
const out = {};
out.replaceR82 = await eda.sch_SourcePrimitiveComponent.replace({
  ...ctx, primitiveId: '8dbbaad4af55c0ae',
  libraryUuid: '0819f05c4eef4c71ace90d822a990e87', name: '0603WAF4701T5E'
});
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 1500, r));
const d = await eda.sch_SourcePrimitiveComponent.get({ ...ctx, primitiveId: '8dbbaad4af55c0ae' });
out.r82 = d.ok ? { designator: d.value.designator, subPartName: d.value.subPartName, value: (d.value.properties || {}).Value } : d.error;
return out;
