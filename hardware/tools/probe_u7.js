const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const page = (b.schematic.page || []).find(p => (p.name || '').includes('P6'));
const page7 = (b.schematic.page || []).find(p => (p.name || '').includes('P7'));
const out = {};
for (const [pg, ref, id] of [[page,'U7','db543de204f8dabb'],[page7,'U8','2a64d69a46b4ea78'],[page7,'U9','2d6f33533d1b7b49']]) {
  const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: pg.name };
  try { const g = await eda.sch_SourcePin.getGeometry({...ctx, primitiveId: id}); out[ref] = g.ok ? g.value.map((p,i)=>({i:i+1,num:p.pinNumber,n:p.pinName,x:p.x,y:p.y})) : g.error; }
  catch(e) { out[ref] = 'ERR '+(e.code||String(e)); }
}
return out;