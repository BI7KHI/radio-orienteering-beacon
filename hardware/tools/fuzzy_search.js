// fuzzy search the library for selection candidates
const KEYS = ["CH224K", "CN3767", "BQ77915", "S-8254", "IP3254", "AO3407"];
const out = {};
for (const k of KEYS) {
  try {
    const r = await eda.lib_Device.search(k, undefined, undefined, undefined, 5, 1);
    out[k] = (r || []).map(d => ({
      name: d.name,
      sp: (d.otherProperty || {})['Supplier Part'] || d.supplierId || '',
      fp: (d.otherProperty || {})['Supplier Footprint'] || ''
    }));
  } catch (e) {
    out[k] = 'ERR:' + (e.code || String(e).slice(0, 60));
  }
  await new Promise(r => eda.sys_Timer.setTimeoutTimer('t', 120, r));
}
return out;
