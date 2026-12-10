// open a page, wait, then read its title block definition
const PAGE = "P7_BMS";
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === PAGE);
if (!pg) return { err: 'no page' };
const tab = await eda.dmt_EditorControl.openDocument(pg.uuid);
const ready = await eda.dmt_EditorControl.waitForDocumentReady(tab || pg.uuid, 30000).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('t', 2500, r));
const pi = await eda.dmt_Schematic.getSchematicPageInfo(pg.uuid).catch(e => ({ err: e.code || String(e).slice(0, 60) }));
const keys = pi && pi.titleBlockData ? Object.keys(pi.titleBlockData) : null;
return {
  ready, tab: !!tab,
  show: pi && pi.showTitleBlock,
  keys,
  size: pi && pi.titleBlockData && pi.titleBlockData.Size ? pi.titleBlockData.Size.value : null,
  sample: pi && pi.titleBlockData ? Object.fromEntries(Object.entries(pi.titleBlockData).slice(0, 12).map(([k, v]) => [k, v && v.value])) : null
};
