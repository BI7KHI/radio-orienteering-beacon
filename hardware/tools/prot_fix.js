// protection chain: split +12V_IN from +12V, swap the PTC, add Q1 gate clamp
const SPEC = {"p1": {"delete": ["6c767b5fe0765868"], "adds": [{"net": "+12V_IN", "line": [[575, 335], [575, 320]]}]}, "p2": {"delete": ["357d67d6812fecf8"], "adds": [{"net": "+12V_IN", "line": [[125, 400], [85, 400]]}]}, "f1": "908ea7a7eeecec85", "f1_lcsc": "C9900015772", "d2": {"lcsc": "C541637", "x": 215, "y": 455, "rotation": 90, "designator": "D2", "stubs": [{"net": "GND", "line": [[215, 435], [235, 435]]}, {"net": "FUSED_12V", "line": [[215, 475], [235, 475]]}]}};
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const out = { p1: {}, p2: {}, f1: null, d2: null, fail: [] };
const ctxOf = (page) => ({ projectId: info.uuid, schematicName: b.schematic.name, pageName: page });

async function split(page, del, adds) {
  const ctx = ctxOf(page);
  let removed = 0, added = 0;
  for (const id of del) {
    const r = await eda.sch_SourcePrimitiveWire.remove({ ...ctx, primitiveId: id });
    if (r.ok) removed++; else out.fail.push(page + ':rm:' + r.error.code);
  }
  for (const a of adds) {
    const r = await eda.sch_SourcePrimitiveWire.add({ ...ctx, line: a.line, net: a.net });
    if (r.ok) added++; else out.fail.push(page + ':add:' + a.net + ':' + r.error.code);
  }
  await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
  return { removed, added };
}

out.p1 = await split('P1_BMS', SPEC.p1.delete, SPEC.p1.adds);
out.p2 = await split('P2_Power', SPEC.p2.delete, SPEC.p2.adds);

// swap the PTC for the LCSC standard 1.5 A / 16 V part
try {
  const ctx = ctxOf('P2_Power');
  const got = await eda.lib_Device.getByLcscIds(SPEC.f1_lcsc);
  const d = Array.isArray(got) ? got[0] : got;
  if (!d || !d.symbol) out.fail.push('f1:nodev');
  else {
    const r = await eda.sch_SourcePrimitiveComponent.replace({
      ...ctx, primitiveId: SPEC.f1, libraryUuid: d.symbol.libraryUuid, name: d.name
    });
    out.f1 = r.ok ? d.name : (r.error && r.error.code);
  }
} catch (e) { out.fail.push('f1:EXC:' + String(e.message).slice(0, 40)); }

// add the 10 V gate-source zener across Q1
try {
  const ctx = ctxOf('P2_Power');
  const got = await eda.lib_Device.getByLcscIds(SPEC.d2.lcsc);
  const d = Array.isArray(got) ? got[0] : got;
  if (!d || !d.symbol) out.fail.push('d2:nodev');
  else {
    const r = await eda.sch_SourcePrimitiveComponent.add({
      ...ctx, libraryUuid: d.symbol.libraryUuid, name: d.name,
      x: SPEC.d2.x, y: SPEC.d2.y, rotation: SPEC.d2.rotation, mirror: false,
      designator: SPEC.d2.designator
    });
    if (r.ok) {
      out.d2 = r.value.primitiveId;
      for (const s of SPEC.d2.stubs) {
        const w = await eda.sch_SourcePrimitiveWire.add({ ...ctx, line: s.line, net: s.net });
        if (!w.ok) out.fail.push('d2stub:' + s.net + ':' + w.error.code);
      }
    } else out.fail.push('d2:' + r.error.code);
  }
} catch (e) { out.fail.push('d2:EXC:' + String(e.message).slice(0, 40)); }

await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 40000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 20000 }).catch(() => false);
return out;
