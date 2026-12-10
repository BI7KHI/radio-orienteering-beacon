// verify candidate LCSC codes resolve to real devices
const CODES = ["C2932680", "C5121830", "C46061768"];
const out = {};
for (const c of CODES) {
  try {
    const r = await eda.lib_Device.getByLcscIds(c);
    const d = Array.isArray(r) ? r[0] : r;
    out[c] = d ? { name: d.name, fp: (d.otherProperty || {})['Supplier Footprint'] || '', pins: undefined } : 'NONE';
  } catch (e) {
    out[c] = 'ERR:' + (e.code || String(e).slice(0, 40));
  }
}
return out;
