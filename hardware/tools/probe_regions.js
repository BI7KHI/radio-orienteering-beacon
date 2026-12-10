// Query all page elements via getElementsInRegion; output compact JSON
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const out = { pages: [] };
for (const p of (b.schematic.page || [])) {
  const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: p.name };
  const r = await eda.sch_Document.getElementsInRegion({
    ...ctx,
    region: { minX: -200, minY: -200, maxX: 3000, maxY: 3000 },
  });
  if (!r.ok) { out.pages.push({ page: p.name, err: r.error && r.error.code }); continue; }
  const els = r.value || [];
  const comps = [], flags = [], labels = [], wires = [];
  for (const e of els) {
    if (e.type === 'Component') comps.push({ id: e.primitiveId, ref: e.designator, x: e.x, y: e.y });
    else if (e.type === 'NetFlag') flags.push({ id: e.primitiveId, net: e.net, x: e.x, y: e.y });
    else if (e.type === 'NetLabel') labels.push({ id: e.primitiveId, net: e.net, text: e.text, x: e.x, y: e.y, parentId: e.parentId });
    else if (e.type === 'Wire') wires.push({ id: e.primitiveId, net: e.net, line: e.line });
  }
  out.pages.push({ page: p.name, comps, flags, labels, wires, counts: { comps: comps.length, flags: flags.length, labels: labels.length, wires: wires.length } });
}
return out;
