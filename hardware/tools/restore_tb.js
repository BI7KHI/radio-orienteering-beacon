// restore the version/size cells (value only, no key labels)
const PAGE = 'P1_BMS';
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === PAGE);
const tab = await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(tab || pg.uuid, 30000).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('t', 2000, r));
const out = {};
try {
  out.r = await eda.dmt_Schematic.modifySchematicPageTitleBlock(true, {
    Version: { showTitle: false, showValue: true, value: 'V1.0' },
    'Page Size': { showTitle: false, showValue: true, value: 'A4' },
    Drawed: { showTitle: false, showValue: false, value: '' },
    Company: { showTitle: false, showValue: false, value: '' }
  });
} catch (e) {
  out.err = (e.code || '') + ':' + String(e.message).slice(0, 90);
}
await new Promise(r => eda.sys_Timer.setTimeoutTimer('t', 1200, r));
return out;
