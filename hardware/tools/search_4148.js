const out={};
for (const k of ['1N4148W SOD-323','22k 0603 1%','1N4148W']) {
  try { const r=await eda.lib_Device.search(k,undefined,undefined,undefined,8,1); out[k]=(r||[]).map(d=>({n:d.name,sp:(d.otherProperty||{})['Supplier Part']||d.supplierId||'',fp:(d.otherProperty||{})['Supplier Footprint']||'',mpn:(d.otherProperty||{})['Manufacturer Part']||''})); } catch(e){ out[k]='ERR'; }
}
return out;