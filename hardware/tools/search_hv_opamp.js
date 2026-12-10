// search the library for BMS / PD / charger candidates
const KEYS = ["TLV9301","OPA171","OPA170","OPA196","TLV9361","OPA172","TLV9302"];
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

