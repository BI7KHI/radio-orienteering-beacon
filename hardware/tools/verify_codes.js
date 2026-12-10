// verify candidate LCSC codes resolve to real devices
const CODES = ["C20917", "C2765186", "C124375", "C269696", "C4046643", "C601094", "C22355741", "C2876946", "C970725", "C81968", "C727158", "C14663", "C25803"];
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
