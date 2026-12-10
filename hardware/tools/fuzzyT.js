// fuzzy search the library for selection candidates
const KEYS = ["TYPE-C 6P", "TYPE-C-31-M-06", "USB Type-C 6Pin"];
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
