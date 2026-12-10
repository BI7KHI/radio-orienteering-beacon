const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const g = await eda.sch_SourcePin.getGeometry({projectId:info.uuid, schematicName:b.schematic.name, pageName:'P3_MCU', primitiveId:'2c2d0e72afae33b0'});
const out = g.ok ? g.value.map(p => [p.pinNumber, p.pinName, p.x, p.y]) : {err:'geo'};
return out;