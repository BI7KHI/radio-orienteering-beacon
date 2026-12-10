// export BOM (xlsx + csv) to hardware/bom and report counts
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const page = (b.schematic.page || [])[0];
await eda.dmt_EditorControl.openDocument(page.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(page.uuid, 20000).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('t', 1500, r));

const out = {};
const filter = undefined;
for (const [fmt, ext] of [['xlsx', 'xlsx'], ['csv', 'csv']]) {
  try {
    const f = await eda.sch_ManufactureData.getBomFile('ARDF-Beacon-HW_BOM', fmt, undefined, filter);
    if (!f) { out[fmt] = 'no file'; continue; }
    const dest = 'C:\\Users\\Admin\\Desktop\\radio-orienteering-beacon\\hardware\\bom\\ARDF-Beacon-HW_BOM.' + ext;
    const saved = await eda.sys_FileSystem.saveFileToFileSystem(dest, f);
    out[fmt] = { name: f.name, size: f.size, saved, dest };
  } catch (e) { out[fmt] = 'ERR:' + (e.code || String(e).slice(0, 80)); }
}
return out;
