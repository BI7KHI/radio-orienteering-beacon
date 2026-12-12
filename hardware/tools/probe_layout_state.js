const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const out = { pages: {}, values: {} };
for (const pg of (b.schematic.page || [])) {
  const pi = await eda.dmt_Schematic.getSchematicPageInfo(pg.uuid);
  const tb = pi && pi.titleBlockData ? pi.titleBlockData : {};
  out.pages[pg.name] = {
    size: tb['Page Size'] && tb['Page Size'].value,
    width: tb['Width'] && tb['Width'].value,
    height: tb['Height'] && tb['Height'].value,
    version: tb['Version'] && tb['Version'].value,
    update: tb['@Update Date'] && tb['@Update Date'].value,
  };
}
const pg1 = (b.schematic.page || []).find(p => p.name === 'P1_BMS');
await eda.dmt_EditorControl.openDocument(pg1.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg1.uuid, 20000).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('w', 900, r));
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P1_BMS' };
const rr = await eda.sch_Document.getElementsInRegion({ ...ctx, region: { minX: -500, minY: -500, maxX: 4000, maxY: 4000 }, types: ['Component'] });
const want = ['L1', 'R55', 'R56', 'C55', 'R46', 'R43', 'R40', 'R41', 'R42', 'C7', 'C8', 'C48', 'RT2', 'RT3', 'C74', 'R80', 'R81', 'C75', 'C76', 'Q9', 'Q10', 'D9', 'R77', 'R78', 'R79', 'C73', 'U11', 'U10'];
for (const e of (rr.value || [])) {
  if (!want.includes(e.designator)) continue;
  const d = await eda.sch_SourcePrimitiveComponent.get({ ...ctx, primitiveId: e.primitiveId });
  if (!d.ok) continue;
  const pr = d.value.properties || {};
  out.values[e.designator] = { value: pr.Value || '', lcsc: pr['Supplier Part'] || '', mpn: pr['Manufacturer Part'] || '' };
}
return out;
