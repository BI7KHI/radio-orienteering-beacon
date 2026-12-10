// Probe U12 (MCP4725) pin geometry + surrounding wires
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const page = (b.schematic.page || []).find(p => (p.name || '').includes('P3'));
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: page.name };
const out = {};
for (const [ref, id] of [['U12', '70e20f0cf11dbe7d'], ['U4', '764cb77abf2fdbb2']]) {
  try {
    const g = await eda.sch_SourcePin.getGeometry({ ...ctx, primitiveId: id });
    out[ref] = g.ok ? g.value.map((p, i) => ({ i: i + 1, n: p.pinName, num: p.pinNumber, x: p.x, y: p.y, side: p.side })) : g.error;
  } catch (e) { out[ref] = 'ERR ' + (e.code || String(e)); }
}
const r = await eda.sch_Document.getElementsInRegion({ ...ctx, region: { minX: 600, minY: 200, maxX: 800, maxY: 360 } });
out.elements = (r.value || []).map(e => ({ t: e.type, net: e.net, text: e.text, x: e.x, y: e.y, line: e.line, id: e.primitiveId }));
return out;
