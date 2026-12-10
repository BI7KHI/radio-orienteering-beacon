// Reload page documents from disk WITHOUT restarting LCEDA.
// Use after a file-level patch (.esch2 edited outside the editor): closing and
// reopening the document makes the editor re-read it, so the process never has
// to be killed and the user's other tabs/unsaved work stay untouched.
const PAGES = ["P3_MCU", "P4_Synth"]; // [] = all pages
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const out = [];
for (const p of (b.schematic.page || [])) {
  if (PAGES.length && !PAGES.includes(p.name)) continue;
  try {
    await eda.dmt_EditorControl.closeDocument(p.uuid).catch(() => false);
  } catch (e) {}
  try {
    const tab = await eda.dmt_EditorControl.openDocument(p.uuid);
    await eda.dmt_EditorControl.waitForDocumentReady(tab || p.uuid, 20000).catch(() => false);
    out.push(p.name + ':reloaded');
  } catch (e) {
    out.push(p.name + ':ERR:' + String(e.message).slice(0, 40));
  }
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
return out;
