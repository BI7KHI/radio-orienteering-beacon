// Get U3 pin geometry (try both ids) + net labels attached to GND rail
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const page = (b.schematic.page || []).find(p => (p.name || '').includes('P3'));
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: page.name };
const out = { page: page.name, ids: {} };
for (const id of ['1cd93c690491de29', '55869ece719212f5']) {
  try {
    const g = await eda.sch_SourcePin.getGeometry({ ...ctx, primitiveId: id });
    out.ids[id] = g.ok ? g.value.map((p, i) => ({ i: i + 1, n: p.pinName, num: p.pinNumber, x: p.x, y: p.y, side: p.side })) : { err: g.error };
  } catch (e) { out.ids[id] = 'ERR ' + (e.code || String(e).slice(0, 80)); }
}
const r = await eda.sch_Document.getElementsInRegion({ ...ctx, region: { minX: 700, minY: 500, maxX: 1150, maxY: 800 } });
out.elements = (r.value || []).map(e => ({ t: e.type, id: e.primitiveId, net: e.net, text: e.text, x: e.x, y: e.y, parentId: e.parentId, line: e.line }));
return out;
