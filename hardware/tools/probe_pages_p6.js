const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const out = { pages: {}, p6texts: [], p6comps: [] };
for (const pg of (b.schematic.page || [])) {
  const pi = await eda.dmt_Schematic.getSchematicPageInfo(pg.uuid);
  const tb = pi && pi.titleBlockData ? pi.titleBlockData : {};
  out.pages[pg.name] = {
    file: pg.name + '.esch2',
    size: tb['Page Size'] && tb['Page Size'].value,
    version: tb['Version'] && tb['Version'].value,
    pageNo: tb['@Page No'] && tb['@Page No'].value,
    pageName: tb['@Page Name'] && tb['@Page Name'].value,
    schematicName: tb['@Schematic Name'] && tb['@Schematic Name'].value,
  };
}
const pg6 = (b.schematic.page || []).find(p => p.name === 'P6_Antenna');
await eda.dmt_EditorControl.openDocument(pg6.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg6.uuid, 20000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('w', 900, r));
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P6_Antenna' };
const rr = await eda.sch_Document.getElementsInRegion({ ...ctx, region: { minX: -500, minY: -500, maxX: 4000, maxY: 4000 }, types: ['Text', 'Component'] });
const els = rr.value || [];
out.p6texts = els.filter(e => e.type === 'Text').map(e => ({ id: e.primitiveId, text: e.text }));
out.p6comps = els.filter(e => e.type === 'Component').map(e => e.designator);
return out;
