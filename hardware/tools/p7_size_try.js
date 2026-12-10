// try to give P7 a proper A4 frame + title block
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P7_BMS');
const tab = await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(tab || pg.uuid, 30000).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('t', 2000, r));
const out = { attempts: [] };
try {
  const r = await eda.dmt_Schematic.modifySchematicPageTitleBlock(true, {
    Size: { showTitle: true, showValue: true, value: 'A4' }
  });
  out.attempts.push('size:' + r);
} catch (e) {
  out.attempts.push('size:ERR:' + (e.code || '') + ':' + String(e.message).slice(0, 80));
}
await new Promise(r => eda.sys_Timer.setTimeoutTimer('t', 1500, r));
const pi = await eda.dmt_Schematic.getSchematicPageInfo(pg.uuid).catch(() => null);
out.show = pi && pi.showTitleBlock;
out.keys = pi && pi.titleBlockData ? Object.keys(pi.titleBlockData) : [];
return out;
