const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P5_PA_3V5');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 30000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P5_PA_3V5' };
const rr = await eda.sch_Document.getElementsInRegion({ ...ctx, region: { minX: 50, minY: 560, maxX: 520, maxY: 820 }, types: ['NetLabel'] });
return (rr.value || []).map(e => ({ id: e.primitiveId || e.id, text: e.text, net: e.net, x: e.x, y: e.y }));
