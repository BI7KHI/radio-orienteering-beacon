// copy a framed page (P6_Antenna) into a fresh BMS page
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const src = (b.schematic.page || []).find(p => p.name === 'P6_Antenna');
if (!src) return { err: 'no source page' };
const schUuid = b.schematic.uuid;
const out = { steps: [] };
const newUuid = await eda.dmt_Schematic.copySchematicPage(src.uuid, schUuid).catch(e => 'ERR:' + e.message);
out.copied = newUuid;
if (typeof newUuid !== 'string') return out;
await eda.dmt_Project.waitForReady().catch(() => false);
const ok1 = await eda.dmt_Schematic.modifySchematicPageName(newUuid, "P7TMP").catch(e => 'ERR:' + e.message);
out.renamed = ok1;
await eda.dmt_Project.waitForReady().catch(() => false);
out.pages = (await eda.dmt_Schematic.getCurrentSchematicAllSchematicPagesInfo() || []).map(p => p.name);
out.newUuid = newUuid;
return out;
