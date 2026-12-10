// set the BMS page to A4 and fill basic title-block fields
const PAGE = 'P1_BMS';
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === PAGE);
if (!pg) return { err: 'no page' };
const tab = await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(tab || pg.uuid, 30000).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('t', 2500, r));
const out = { steps: [] };
try {
  const ok = await eda.dmt_Schematic.modifySchematicPageTitleBlock(true, {
    Size: { showTitle: true, showValue: true, value: "A4" },
    Version: { showTitle: true, showValue: true, value: 'V1.0' },
    Company: { showTitle: true, showValue: true, value: 'ARDF-Beacon' },
    Drawed: { showTitle: true, showValue: true, value: 'BI7KHI' }
  });
  out.steps.push('titleblock:' + ok);
} catch (e) {
  out.steps.push('ERR:' + (e.code || '') + ':' + String(e.message).slice(0, 90));
}
await eda.dmt_Project.waitForReady().catch(() => false);
const pi = await eda.dmt_Schematic.getSchematicPageInfo(pg.uuid).catch(() => null);
out.size = pi && pi.titleBlockData && pi.titleBlockData['Page Size'] ? pi.titleBlockData['Page Size'].value : null;
return out;
