const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P1_BMS');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 20000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('w', 1200, r));
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P1_BMS' };
const rr = await eda.sch_Document.getElementsInRegion({ ...ctx, region: { minX: -200, minY: -200, maxX: 3000, maxY: 3000 }, types: ['Component'] });
const out = [];
for (const e of (rr.value || [])) {
  const ref = e.designator || '';
  if (!/^(R|C|RT|U)\\d/.test(ref)) continue;
  if (!/^([RCU]\\d+|RT\\d+)$/.test(ref)) continue;
  try {
    const d = await eda.sch_SourcePrimitiveComponent.get({ ...ctx, primitiveId: e.primitiveId });
    if (!d.ok) continue;
    const props = d.value.properties || {};
    out.push({ ref, value: props.Value || props.value || '', comment: props.Comment || '', name: props.Name || '', mpn: props['Manufacturer Part'] || props['Supplier Part'] || '' });
  } catch (err) {}
}
return out;
