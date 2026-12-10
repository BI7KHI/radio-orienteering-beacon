// inspect sheet size / title block state of every page
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const out = [];
for (const p of (b.schematic.page || [])) {
  const pi = await eda.dmt_Schematic.getSchematicPageInfo(p.uuid).catch(e => null);
  out.push({
    name: p.name,
    show: pi ? pi.showTitleBlock : 'ERR',
    keys: pi && pi.titleBlockData ? Object.keys(pi.titleBlockData) : [],
    size: pi && pi.titleBlockData && pi.titleBlockData.Size ? pi.titleBlockData.Size.value : null,
    page: pi && pi.titleBlockData && pi.titleBlockData['Page'] ? pi.titleBlockData['Page'] : null,
    total: pi && pi.titleBlockData && pi.titleBlockData['PageCount'] ? pi.titleBlockData['PageCount'] : null
  });
}
return out;
