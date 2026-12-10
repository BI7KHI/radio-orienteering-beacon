// clean the extra "key: value" rows I added; keep only the auto fields
const PAGE = 'P1_BMS';
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === PAGE);
const tab = await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(tab || pg.uuid, 30000).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('t', 2000, r));
const out = {};
try {
  out.hide = await eda.dmt_Schematic.modifySchematicPageTitleBlock(true, {
    Company: { showTitle: false, showValue: false, value: '' },
    Drawed: { showTitle: false, showValue: false, value: '' },
    Version: { showTitle: false, showValue: false, value: '' },
    'Page Size': { showTitle: false, showValue: false, value: '' }
  });
} catch (e) {
  out.err = (e.code || '') + ':' + String(e.message).slice(0, 90);
}
await new Promise(r => eda.sys_Timer.setTimeoutTimer('t', 1200, r));
const pi = await eda.dmt_Schematic.getSchematicPageInfo(pg.uuid).catch(() => null);
out.size = pi && pi.titleBlockData && pi.titleBlockData['Page Size'] ? pi.titleBlockData['Page Size'].value : null;
return out;
