const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P3_MCU');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 30000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P3_MCU' };
const rr = await eda.sch_Document.getElementsInRegion({ ...ctx, region: { minX: 760, minY: 720, maxX: 830, maxY: 755 } });
return (rr.value || []).map(e => ({ type: e.type, id: e.primitiveId || e.id, net: e.net, x: e.x, y: e.y, text: e.text, line: e.line }));
