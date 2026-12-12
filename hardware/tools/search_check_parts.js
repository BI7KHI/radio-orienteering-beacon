const out={};
for (const k of ['33R 0805 1%','4.7uF 0805 25V','NTC 10K 3435 0603','103AT']) {
  try { const r=await eda.lib_Device.search(k,undefined,undefined,undefined,8,1); out[k]=(r||[]).map(d=>({n:d.name,sp:(d.otherProperty||{})['Supplier Part']||d.supplierId||'',fp:(d.otherProperty||{})['Supplier Footprint']||'',mpn:(d.otherProperty||{})['Manufacturer Part']||''})); } catch(e){ out[k]='ERR'; }
}
return out;