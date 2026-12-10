// search the library for BMS / PD / charger candidates
const KEYS = %KEYS%;
const out = {};
for (const k of KEYS) {
  try {
    const r = await eda.lib_Device.searchByProperties({ name: k }, undefined, undefined, undefined, 6, 1);
    out[k] = (r || []).map(d => ({
      name: d.name,
      sp: (d.otherProperty || {})['Supplier Part'] || d.supplierId || '',
      fp: (d.otherProperty || {})['Supplier Footprint'] || ''
    }));
  } catch (e) {
    out[k] = 'ERR:' + (e.code || String(e).slice(0, 60));
  }
}
return out;
