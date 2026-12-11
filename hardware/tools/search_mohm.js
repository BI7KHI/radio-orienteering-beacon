const out={};
for (const k of ['1M 0603 1%','3.3M 0603','10M 0603 1%']) {
  try { const r=await eda.lib_Device.search(k,undefined,undefined,undefined,6,1); out[k]=(r||[]).map(d=>({n:d.name,sp:(d.otherProperty||{})['Supplier Part']||d.supplierId||'',fp:(d.otherProperty||{})['Supplier Footprint']||'',mpn:(d.otherProperty||{})['Manufacturer Part']||''})); } catch(e){ out[k]='ERR'; }
}
return out;