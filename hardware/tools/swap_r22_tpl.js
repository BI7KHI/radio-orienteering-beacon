// swap R22 to the 30 k divider resistor and mark the divider on the sheet
const PAGE = 'P3_MCU';
const R22ID = %R22ID%;
const LCSC = %LCSC%;
const NOTE = %NOTE%;
const NOTE_XY = %NOTEXY%;
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: PAGE };
const out = { replaced: null, note: null, fail: [] };

try {
  const got = await eda.lib_Device.getByLcscIds(LCSC);
  const d = Array.isArray(got) ? got[0] : got;
  if (!d || !d.symbol) out.fail.push('nodev');
  else {
    const r = await eda.sch_SourcePrimitiveComponent.replace({
      ...ctx, primitiveId: R22ID, libraryUuid: d.symbol.libraryUuid, name: d.name
    });
    out.replaced = r.ok ? d.name : (r.error && r.error.code);
    if (!r.ok) out.fail.push('replace:' + (r.error && r.error.code));
  }
} catch (e) { out.fail.push('EXC:' + String(e.message).slice(0, 40)); }

await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 40000 }).catch(() => false);
try {
  const t = await eda.sch_SourcePrimitiveText.add({
    ...ctx, text: NOTE, x: NOTE_XY[0], y: NOTE_XY[1], rotation: 0
  });
  out.note = t.ok ? 'ok' : (t.error && t.error.code);
} catch (e) { out.fail.push('text:' + String(e.message).slice(0, 30)); }

await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 20000 }).catch(() => false);
return out;
