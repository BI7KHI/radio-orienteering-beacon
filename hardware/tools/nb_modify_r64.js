const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P5_PA_3V5');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 30000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
const out = {};
try {
  out.mod = await eda.sch_PrimitiveComponent.modify('19d19d8b75f874b6', {
    name: '0603WAF1003T5E', subPartName: '0603WAF1003T5E.1',
    supplier: 'LCSC', supplierId: 'C25803',
    manufacturer: 'UNI-ROYAL(厚声)', manufacturerId: 'UNI-ROYAL(厚声)'
  });
} catch (e) { out.err = String(e); }
await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 1000, r));
return out;
