const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P5_PA_3V5');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 30000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P5_PA_3V5' };
const LIB = '0819f05c4eef4c71ace90d822a990e87';
const out = { add: {}, replace: {}, remove: {} };
const add = async (ref, name, x, y, rot) => {
  const r = await eda.sch_SourcePrimitiveComponent.add({ ...ctx, libraryUuid: LIB, name, x, y, rotation: rot || 0, designator: ref });
  out.add[ref] = r.ok ? r.value : r.error;
  return r.ok ? r.value.primitiveId : null;
};
const ids = {};
ids.U21 = await add('U21', 'TPS552872RYQR', 170, 690, 0);
ids.L13 = await add('L13', 'TNR6045S-4R7MTF', 280, 690, 90);
ids.C81 = await add('C81', 'CL21A106KAYNNNE', 80, 620, 0);
ids.C77 = await add('C77', 'CL21A226MAQNNNE', 330, 620, 0);
ids.C78 = await add('C78', 'CL21A475KAQNNNE', 80, 740, 0);
ids.C79 = await add('C79', 'CC0603KRX7R9BB104', 80, 780, 0);
ids.C80 = await add('C80', 'CC0603KRX7R9BB104', 110, 780, 0);
ids.R83 = await add('R83', 'CRCW060347K0FKEA', 280, 750, 0);
ids.R84 = await add('R84', '0603WAF1003T5E', 320, 750, 0);
ids.R85 = await add('R85', '0603WAF2202T5E', 360, 750, 0);
ids.R86 = await add('R86', 'HoLR1206-1W-50mR-1%-75ppm', 330, 690, 90);
// existing components to replace: R15, R6, C24 ; remove R13
const rr = await eda.sch_Document.getElementsInRegion({ ...ctx, region: { minX: 0, minY: 100, maxX: 800, maxY: 800 }, types: ['Component'] });
const ids2 = {};
for (const e of (rr.value || [])) ids2[e.designator] = e.primitiveId;
for (const [ref, dev] of Object.entries({ R15: '0603WAF1102T5E', R6: '0603WAF2202T5E', C24: 'CL10B223KB8NNNC' })) {
  if (!ids2[ref]) { out.replace[ref] = 'not found'; continue; }
  const r = await eda.sch_SourcePrimitiveComponent.replace({ ...ctx, primitiveId: ids2[ref], libraryUuid: LIB, name: dev });
  out.replace[ref] = r.ok ? r.value : r.error;
}
if (ids2.R13) out.remove.R13 = await eda.sch_SourcePrimitiveComponent.remove({ ...ctx, primitiveId: ids2.R13, withWires: true });
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 1800, r));
for (const ref of Object.keys(ids)) {
  const id = ids[ref];
  if (!id) continue;
  const d = await eda.sch_SourcePrimitiveComponent.get({ ...ctx, primitiveId: id });
  out[ref] = d.ok ? { id, x: d.value.x, y: d.value.y, pins: (d.value.pins || []).map(p => ({ n: p.pinNumber, name: p.pinName, x: p.x, y: p.y })) } : d.error;
}
return out;
