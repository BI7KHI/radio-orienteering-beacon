const out={};
for (const k of ['3.3MΩ 0603','3M3 0603','RMC06033.3M']) {
  try { const r=await eda.lib_Device.search(k,undefined,undefined,undefined,8,1); out[k]=(r||[]).map(d=>({n:d.name,sp:(d.otherProperty||{})['Supplier Part']||d.supplierId||'',fp:(d.otherProperty||{})['Supplier Footprint']||'',mpn:(d.otherProperty||{})['Manufacturer Part']||''})); } catch(e){ out[k]='ERR'; }
}
return out;