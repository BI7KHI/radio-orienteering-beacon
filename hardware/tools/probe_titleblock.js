const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const out = {};
for (const pg of (b.schematic.page || [])) {
  const pi = await eda.dmt_Schematic.getSchematicPageInfo(pg.uuid);
  out[pg.name] = { keys: pi && pi.titleBlockData ? Object.keys(pi.titleBlockData) : null, version: pi && pi.titleBlockData && pi.titleBlockData.Version ? pi.titleBlockData.Version.value : null };
}
return out;
