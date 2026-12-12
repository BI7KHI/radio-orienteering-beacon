const info = await eda.dmt_Project.getCurrentProjectInfo();
return (info.data[0].schematic.page || []).map(p => ({ name: p.name, uuid: p.uuid, width: p.width, height: p.height, size: p.size, pageSize: p.pageSize }));
