// audit: ERC + component/footprint/LCSC standardisation report for the whole schematic
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const out = { project: b.name, pages: [], erc: {}, components: [], issues: [] };

// open every page once so the canvas is up to date
for (const p of (b.schematic.page || [])) {
  await eda.dmt_EditorControl.openDocument(p.uuid);
  await eda.dmt_EditorControl.waitForDocumentReady(p.uuid, 20000).catch(() => false);
  out.pages.push(p.name);
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 40000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('settle', 1500, r));

try {
  const v = await eda.sch_Drc.check(true, false, true);
  const arr = Array.isArray(v) ? v : [];
  const byRule = {};
  arr.forEach(x => {
    const o = typeof x === 'string' ? JSON.parse(x) : x;
    byRule[o.type + '/' + o.rule] = (byRule[o.type + '/' + o.rule] || 0) + 1;
  });
  out.erc = { total: arr.length, byRule, errors: arr.filter(x => { const o = typeof x === 'string' ? JSON.parse(x) : x; return o.type !== 'warn'; }).length };
} catch (e) { out.erc = 'ERR:' + (e.code || String(e).slice(0, 80)); }

try {
  const net = JSON.parse((await eda.sch_Netlist.getNetlist('JLCEDA')) || '{}');
  const comps = net.components || {};
  for (const [ref, c] of Object.entries(comps)) {
    out.components.push({
      ref,
      name: c.name || c.device || null,
      supplier: c.supplierId || c['Supplier Part'] || null,
      footprint: c.footprint || c.footprintName || null
    });
  }
} catch (e) { out.issues.push('netlist: ' + (e.code || String(e).slice(0, 60))); }

for (const c of out.components) {
  if (!c.footprint) out.issues.push('NO FOOTPRINT: ' + c.ref + ' (' + c.name + ')');
  if (c.supplier && /^C9\d{8,}/.test(c.supplier)) out.issues.push('PSEUDO LCSC: ' + c.ref + ' ' + c.supplier);
}
out.counts = { components: out.components.length, withFootprint: out.components.filter(c => c.footprint).length };
return out;
