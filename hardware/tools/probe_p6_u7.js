const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const page = (b.schematic.page || []).find(p => (p.name || '').includes('P6'));
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: page.name };
const r = await eda.sch_Document.getElementsInRegion({ ...ctx, region: { minX: 20, minY: 180, maxX: 260, maxY: 360 } });
return (r.value || []).map(e => ({ t: e.type, id: e.primitiveId, net: e.net, text: e.text, x: e.x, y: e.y, line: e.line, parentId: e.parentId }));
