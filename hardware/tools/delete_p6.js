// Delete the 144 MHz PA page (P6_PA_144) — RF system simplification step 1
const out = {};
try { out.ready0 = await eda.dmt_Project.waitForReady().catch(() => false); } catch (e) {}
const P6 = '7fc078091daf63ea';
try {
  out.deleted = await eda.dmt_Schematic.deleteSchematicPage(P6);
} catch (e) { out.err = e.code || String(e); }
try { out.ready1 = await eda.dmt_Project.waitForReady().catch(() => false); } catch (e) {}
try {
  const pages = await eda.dmt_Schematic.getAllSchematicPagesInfo();
  out.remaining = (pages || []).map(p => p.name);
} catch (e) { out.pagesErr = e.code || String(e); }
return out;
