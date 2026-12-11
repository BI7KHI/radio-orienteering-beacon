const out={};
for (const k of ['1nF 0603 basic','CL10B102','C1523','1nF']) {
  try { const r=await eda.lib_Device.search(k,undefined,undefined,undefined,6,1); out[k]=(r||[]).map(d=>({n:d.name,sp:(d.otherProperty||{})['Supplier Part']||d.supplierId||'',fp:(d.otherProperty||{})['Supplier Footprint']||'',mpn:(d.otherProperty||{})['Manufacturer Part']||''})); } catch(e){ out[k]='ERR'; }
}
return out;