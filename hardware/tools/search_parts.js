// search the library for BMS / PD / charger candidates
const KEYS = ["CH224K", "HUSB238", "CN3767", "CN3765", "BQ77915", "S-8254", "IP3254", "AO3407"];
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
