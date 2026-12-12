const out={};
for (const k of ['CL21A475','4.7uF 0805','4.7UF 0805 25V X5R']) {
  try { const r=await eda.lib_Device.search(k,undefined,undefined,undefined,8,1); out[k]=(r||[]).map(d=>({n:d.name,sp:(d.otherProperty||{})['Supplier Part']||d.supplierId||'',fp:(d.otherProperty||{})['Supplier Footprint']||'',mpn:(d.otherProperty||{})['Manufacturer Part']||''})); } catch(e){ out[k]='ERR'; }
}
return out;