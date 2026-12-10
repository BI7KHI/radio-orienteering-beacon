// Dump every component's pins (name + number + geometry) into _pins_full.json
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const ITEMS = %ITEMS%;
const out = [];
for (const it of ITEMS) {
  const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: it.page };
  try {
    const g = await eda.sch_SourcePin.getGeometry({ ...ctx, primitiveId: it.id });
    if (g.ok) out.push({ page: it.page, ref: it.ref, id: it.id, pins: g.value.map(p => ({ n: p.pinName, num: p.pinNumber, x: p.x, y: p.y, side: p.side, pinId: p.pinId })) });
  } catch (e) {}
}
return out;
