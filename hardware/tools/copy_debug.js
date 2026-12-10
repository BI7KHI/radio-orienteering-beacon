// debug the page copy API
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const src = (b.schematic.page || []).find(p => p.name === 'P6_Antenna');
const out = { src: src ? src.uuid : null, err: null, ret: null, pagesBefore: (b.schematic.page || []).map(p => p.name) };
try {
  const ret = await eda.dmt_Schematic.copySchematicPage(src.uuid, b.schematic.uuid);
  out.ret = ret === undefined ? 'undefined' : (typeof ret === 'string' ? ret : JSON.stringify(ret));
} catch (e) {
  out.err = (e.code || '') + '|' + String(e.message || e).slice(0, 120);
}
await eda.dmt_Project.waitForReady().catch(() => false);
out.pagesAfter = (await eda.dmt_Schematic.getCurrentSchematicAllSchematicPagesInfo() || []).map(p => p.name);
return out;
