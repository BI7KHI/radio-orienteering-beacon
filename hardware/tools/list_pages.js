const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
return { projectUuid: info.uuid, schematic: b.schematic.name, pages: (b.schematic.page || []).map(p => ({ name: p.name, uuid: p.uuid })) };
