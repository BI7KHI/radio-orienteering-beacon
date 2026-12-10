const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pages = b.schematic.page || [];
for (const p of pages) {
  await eda.dmt_EditorControl.openDocument(p.uuid);
  await eda.dmt_EditorControl.waitForDocumentReady(p.uuid, 20000).catch(() => false);
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 40000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('t', 1500, r));
const v = await eda.sch_Drc.check(false, false, true);
const arr = (Array.isArray(v) ? v : []).map(x => (typeof x === 'string' ? JSON.parse(x) : x));
const byPage = {};
for (const p of pages) byPage[p.uuid] = p.name;
const interesting = new Set(["SHOWDANDLING", "NETOBJECTONGRID", "ATTRMATCHCODE", "CHECKFLOATPIN"]);
const out = [];
for (const o of arr) {
  if (!o.rule || !interesting.has(o.rule)) continue;
  out.push({
    rule: o.rule,
    page: (o.primitives || []).map(pr => byPage[pr.sheet] || pr.sheet).join('/'),
    items: (o.primitives || []).map(pr => (pr.name || '') + '@' + pr.primitiveId)
  });
}
return out;
