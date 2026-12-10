// enlarge the P3 sheet so the spread-out layout fits inside the frame
const PAGE = 'P3_MCU';
const SIZE = "A3";
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === PAGE);
if (!pg) return { err: 'no page' };
const tab = await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(tab || pg.uuid, 30000).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('t', 2000, r));
const out = {};
try {
  out.r = await eda.dmt_Schematic.modifySchematicPageTitleBlock(true, {
    'Page Size': { showTitle: false, showValue: true, value: SIZE }
  });
} catch (e) { out.err = (e.code || '') + ':' + String(e.message).slice(0, 80); }
await new Promise(r => eda.sys_Timer.setTimeoutTimer('t', 1200, r));
const pi = await eda.dmt_Schematic.getSchematicPageInfo(pg.uuid).catch(() => null);
out.size = pi && pi.titleBlockData && pi.titleBlockData['Page Size'] ? pi.titleBlockData['Page Size'].value : null;
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 15000 }).catch(() => false);
return out;
