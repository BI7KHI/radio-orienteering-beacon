// dump the JLCEDA netlist structure (BOM + packages) for P1_BMS
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const out = {};
try {
  const r = await eda.sch_Netlist.getNetlist('JLCEDA');
  out.ok = r.ok;
  if (r.ok) {
    const v = r.value;
    out.keys = Object.keys(v);
    out.type = typeof v;
    const s = JSON.stringify(v);
    out.size = s.length;
    out.head = s.slice(0, 3000);
  } else out.err = r.error;
} catch (e) {
  out.exc = String(e.message).slice(0, 200);
}
return out;
