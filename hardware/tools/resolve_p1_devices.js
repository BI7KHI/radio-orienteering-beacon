// Resolve BQ25792 / CH224Q device info (name, footprint, pins) for P1 rework planning
const info = await eda.dmt_Project.getCurrentProjectInfo();
const out = {};
for (const [k, code] of Object.entries({ BQ25792: 'C2862876', CH224Q: 'C46061833' })) {
  try {
    const d = await eda.lib_Device.getByLcscIds(code);
    out[k] = d ? { name: d.name, fp: (d.otherProperty || {})['Supplier Footprint'], lib: d.libraryUuid, symbol: d.symbolUuid, footprint: d.footprintUuid, mpn: (d.otherProperty || {})['Manufacturer Part'] } : null;
  } catch (e) { out[k] = 'ERR ' + (e.code || String(e)); }
}
return out;
