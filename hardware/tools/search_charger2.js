const KEYS = ['CH224K', 'BQ25792', 'BQ25798', 'IP2366', 'IP2365', 'SW3518', 'SW3526', 'SC2151A', 'BQ25798RQMR'];
const out = {};
for (const k of KEYS) {
  try {
    const r = await eda.lib_Device.search(k, undefined, undefined, undefined, 6, 1);
    out[k] = (r || []).map(d => ({
      n: d.name,
      sp: (d.otherProperty || {})['Supplier Part'] || d.supplierId || '',
      fp: (d.otherProperty || {})['Supplier Footprint'] || '',
      mpn: (d.otherProperty || {})['Manufacturer Part'] || '',
    }));
  } catch (e) { out[k] = 'ERR:' + (e.code || String(e).slice(0, 50)); }
}
return out;
