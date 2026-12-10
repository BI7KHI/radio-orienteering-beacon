// tidy: delete the two accidental pages, create one fresh page, name it P7_BMS
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const schUuid = b.schematic.uuid;
const out = { before: [], deleted: [], after: [], pageUuid: null, renamed: null };

await eda.dmt_Project.waitForReady().catch(() => false);
let pages = (await eda.dmt_Schematic.getCurrentSchematicAllSchematicPagesInfo()) || [];
out.before = pages.map(p => p.name);

// remove accidental bare pages (P1/P2) created by the failed attempts
for (const p of pages) {
  if (['P1', 'P2'].includes(p.name)) {
    const ok = await eda.dmt_Schematic.deleteSchematicPage(p.uuid).catch(e => 'ERR:' + e.message);
    out.deleted.push(p.name + ':' + ok);
  }
}

await eda.dmt_Project.waitForReady().catch(() => false);
pages = (await eda.dmt_Schematic.getCurrentSchematicAllSchematicPagesInfo()) || [];
out.after = pages.map(p => p.name);
return out;
