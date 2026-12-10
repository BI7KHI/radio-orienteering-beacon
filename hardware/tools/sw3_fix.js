// SW3 定点修复：拆 2-3 短接、上拉改接源极、C46 挪开、SW3.3 设 NC
const PAGE = 'P1_BMS';
const DELETE = ["242061b84db775d3", "8d71294eb3cdc196", "38e69f00194c525d", "921252544521bee8", "e6d1d0c6cb53809f", "78cf2507cb71642a"];
const ADDS = [{"net": "GND", "line": [[960, 510], [960, 530]]}, {"net": "GATE_CTRL", "line": [[980, 510], [980, 530]]}, {"net": "12V", "line": [[735, 320], [700, 320]]}, {"net": "BAT_B+", "line": [[670, 320], [650, 320]]}, {"net": "BAT_B+", "line": [[1085, 535], [1105, 535]]}, {"net": "VBUS", "line": [[890, 540], [870, 540]]}, {"net": "GND", "line": [[890, 580], [870, 580]]}];
const MOVE = ["bb31e3d58e15ec1c", 890, 560, "C14663"];      // [compId, x, y, lcsc]
const NC = ["bf7f0e398e98e04f", 3];          // [compId, pinNumber]
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: PAGE };
const out = { removed: 0, added: 0, fail: [] };

for (const id of DELETE) {
  const r = await eda.sch_SourcePrimitiveWire.remove({ ...ctx, primitiveId: id });
  if (r.ok) out.removed++; else out.fail.push('rm:' + id.slice(0, 8) + ':' + r.error.code);
}

// move C46 clear of the switch
const [cid, cx, cy, clcsc] = MOVE;
const u = await eda.sch_SourcePrimitiveComponent.update({ ...ctx, primitiveId: cid, x: cx, y: cy });
out.moved = u.ok ? 1 : u.error.code;
try {
  const got = await eda.lib_Device.getByLcscIds(clcsc);
  const d = Array.isArray(got) ? got[0] : got;
  if (d) {
    const r = await eda.sch_SourcePrimitiveComponent.replace({
      ...ctx, primitiveId: cid, libraryUuid: d.symbol.libraryUuid, name: d.name
    });
    out.rebound = r.ok;
  }
} catch (e) { out.rebound = 'EXC'; }
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);

for (const a of ADDS) {
  const r = await eda.sch_SourcePrimitiveWire.add({ ...ctx, line: a.line, net: a.net });
  if (r.ok) out.added++; else out.fail.push('add:' + a.net + ':' + r.error.code);
}

// SW3.3 -> No-Connect
try {
  const g = await eda.sch_SourcePin.getGeometry({ ...ctx, primitiveId: NC[0] });
  if (g.ok) {
    const p = g.value.find(x => String(x.pinNumber) === String(NC[1]));
    if (p) {
      const r = await eda.sch_SourcePin.setNoConnect({ ...ctx, primitiveId: NC[0], pinId: p.pinId, noConnect: true });
      out.nc = r.ok ? 1 : (r.error && r.error.code);
    } else out.nc = 'pin-not-found';
  } else out.nc = 'geo-fail';
} catch (e) { out.nc = 'EXC'; }

await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 20000 }).catch(() => false);
return out;
