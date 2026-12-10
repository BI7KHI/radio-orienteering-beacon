// robust: create page, rename, verify; report each step
const out = { steps: [] };
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data && info.data[0];
if (!b || !b.schematic) return { err: 'no schematic', info: Object.keys(info || {}) };
const schUuid = b.schematic.uuid;
out.steps.push('schUuid=' + schUuid);
out.before = (b.schematic.page || []).map(p => p.name);

await eda.dmt_Project.waitForReady().catch(() => false);
const pageUuid = await eda.dmt_Schematic.createSchematicPage(schUuid).catch(e => 'ERR:' + e.message);
out.pageUuid = pageUuid;
if (typeof pageUuid !== 'string') return out;

await eda.dmt_Project.waitForReady().catch(() => false);
const renamed = await eda.dmt_Schematic.modifySchematicPageName(pageUuid, "P7_BMS").catch(e => 'ERR:' + e.message);
out.renamed = renamed;

await eda.dmt_Project.waitForReady().catch(() => false);
const pi = await eda.dmt_Schematic.getSchematicPageInfo(pageUuid).catch(e => 'ERR:' + e.message);
out.pageInfo = pi && pi.name ? { name: pi.name, uuid: pi.uuid } : pi;

const info2 = await eda.dmt_Project.getCurrentProjectInfo();
const b2 = info2.data && info2.data[0];
out.after = b2 && b2.schematic ? (b2.schematic.page || []).map(p => p.name) : 'n/a';
return out;
