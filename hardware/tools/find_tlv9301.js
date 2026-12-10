// Locate TLV9301IDBVR (C2867945) in the device library
const out = {};
try {
  const r = await eda.lib_Device.getByLcscIds('C2867945');
  out.raw = r;
} catch (e) { out.err = e.code || String(e); }
return out;
