// rewire P3 USB1 after the C2765186 swap (pins now at x=845)
const PAGE = 'P3_MCU';
const DELETE = [];
const ADDS = [{"net": "GND", "line": [[845, 425], [825, 425]]}, {"net": "USB_VBUS_DEV", "line": [[845, 415], [825, 415]]}, {"net": "USB_CC_DEV1", "line": [[845, 395], [825, 395]]}, {"net": "USB_DM_EDGE", "line": [[845, 385], [825, 385]]}, {"net": "USB_DP_EDGE", "line": [[845, 375], [825, 375]]}, {"net": "USB_DM_EDGE", "line": [[845, 365], [825, 365]]}, {"net": "USB_DP_EDGE", "line": [[845, 355], [825, 355]]}, {"net": "USB_CC_DEV2", "line": [[845, 335], [825, 335]]}, {"net": "USB_VBUS_DEV", "line": [[845, 325], [825, 325]]}, {"net": "GND", "line": [[845, 315], [825, 315]]}, {"net": "GND", "line": [[915, 315], [935, 315]]}, {"net": "GND", "line": [[915, 425], [935, 425]]}, {"net": "USB_VBUS_DEV", "line": [[980, 390], [960, 390]]}];
const NC = {"comp": "ba43c722529d6438", "names": ["SBU1", "SBU2"]};
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: PAGE };
const out = { removed: 0, added: 0, nc: [], fail: [] };
for (const id of DELETE) {
  const r = await eda.sch_SourcePrimitiveWire.remove({ ...ctx, primitiveId: id });
  if (r.ok) out.removed++; else out.fail.push('rm:' + id.slice(0, 8) + ':' + r.error.code);
}
for (const a of ADDS) {
  const r = await eda.sch_SourcePrimitiveWire.add({ ...ctx, line: a.line, net: a.net });
  if (r.ok) out.added++; else out.fail.push('add:' + a.net + ':' + r.error.code);
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
const g = await eda.sch_SourcePin.getGeometry({ ...ctx, primitiveId: NC.comp });
if (g.ok) {
  for (const nm of NC.names) {
    const p = g.value.find(x => String(x.pinName).toUpperCase() === nm.toUpperCase());
    if (!p) { out.fail.push('nopin:' + nm); continue; }
    try {
      const r = await eda.sch_SourcePin.setNoConnect({ ...ctx, primitiveId: NC.comp, pinId: p.pinId, noConnect: true });
      if (r.ok) out.nc.push(nm); else out.fail.push('nc:' + nm + ':' + r.error.code);
    } catch (e) { out.fail.push('ncEXC:' + nm); }
  }
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 20000 }).catch(() => false);
return out;
