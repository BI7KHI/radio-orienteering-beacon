// Check EDA library for charger candidates
const KEYS = ['IP2366', 'IP2368', 'BQ25798', 'SC8815', 'IP2366_BZ'];
const out = {};
for (const k of KEYS) {
  try {
    const r = await eda.lib_Device.search(k, undefined, undefined, undefined, 8, 1);
    out[k] = (r || []).map(d => ({ name: d.name, sp: (d.otherProperty || {})['Supplier Part'] || d.supplierId || '', fp: (d.otherProperty || {})['Supplier Footprint'] || '', mpn: (d.otherProperty || {})['Manufacturer Part'] || '' }));
  } catch (e) { out[k] = 'ERR:' + (e.code || String(e).slice(0, 60)); }
}
return out;
