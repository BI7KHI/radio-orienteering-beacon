const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const page = (b.schematic.page || []).find(p => p.name === 'P3_MCU');
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: page.name };
const r = await eda.sch_Document.getElementsInRegion({ ...ctx, region: { minX: -100, minY: -100, maxX: 2000, maxY: 1500 }, types: ['Text'] });
return (r.value || []).map(e => ({ id: e.primitiveId, text: e.text, x: e.x, y: e.y }));
