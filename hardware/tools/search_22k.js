const out={};
for (const k of ['0603WAF2202T5E','22K 0603 1%','RC0603FR-0722KL']) {
  try { const r=await eda.lib_Device.search(k,undefined,undefined,undefined,8,1); out[k]=(r||[]).map(d=>({n:d.name,sp:(d.otherProperty||{})['Supplier Part']||d.supplierId||'',fp:(d.otherProperty||{})['Supplier Footprint']||'',mpn:(d.otherProperty||{})['Manufacturer Part']||''})); } catch(e){ out[k]='ERR'; }
}
return out;