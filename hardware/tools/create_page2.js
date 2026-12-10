// create one page (the API throws after creating, so diff the page list), then rename
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const schUuid = b.schematic.uuid;
const out = { steps: [] };

await eda.dmt_Project.waitForReady().catch(() => false);
const before = (await eda.dmt_Schematic.getCurrentSchematicAllSchematicPagesInfo()) || [];
const beforeIds = new Set(before.map(p => p.uuid));
out.before = before.map(p => p.name);

try {
  await eda.dmt_Schematic.createSchematicPage(schUuid);
  out.steps.push('create:no-throw');
} catch (e) {
  out.steps.push('create:threw:' + String(e.message).slice(0, 60));
}

await eda.dmt_Project.waitForReady().catch(() => false);
let after = (await eda.dmt_Schematic.getCurrentSchematicAllSchematicPagesInfo()) || [];
const fresh = after.find(p => !beforeIds.has(p.uuid));
out.fresh = fresh ? { uuid: fresh.uuid, name: fresh.name } : null;
if (!fresh) return out;

const rn = await eda.dmt_Schematic.modifySchematicPageName(fresh.uuid, "P7_BMS").catch(e => 'ERR:' + e.message);
out.renamed = rn;

await eda.dmt_Project.waitForReady().catch(() => false);
after = (await eda.dmt_Schematic.getCurrentSchematicAllSchematicPagesInfo()) || [];
out.after = after.map(p => p.name);
return out;
