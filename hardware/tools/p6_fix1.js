const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P6_Antenna');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 30000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P6_Antenna' };
const LIB = '0819f05c4eef4c71ace90d822a990e87';
const out = { replace: {}, add: null, pins: null };
out.replace.R66 = await eda.sch_SourcePrimitiveComponent.replace({ ...ctx, primitiveId: '2a7815936510794d', libraryUuid: LIB, name: '0603WAF1003T5E' });
out.replace.D7 = await eda.sch_SourcePrimitiveComponent.replace({ ...ctx, primitiveId: '027ecb4e589b8b07', libraryUuid: LIB, name: 'SMBJ30A_C113998' });
const a = await eda.sch_SourcePrimitiveComponent.add({ ...ctx, libraryUuid: LIB, name: '0603WAF1001T5E', x: 490, y: 415, rotation: 0, designator: 'R88' });
out.add = a.ok ? a.value : a.error;
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 1200, r));
if (a.ok) {
  const d = await eda.sch_SourcePrimitiveComponent.get({ ...ctx, primitiveId: a.value.primitiveId });
  out.pins = d.ok ? (d.value.pins || []).map(p => ({ n: p.pinNumber, x: p.x, y: p.y })) : d.error;
}
return out;
