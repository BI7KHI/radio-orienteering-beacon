// visual bridge: render one schematic page to a PNG on disk
// args (via __CLI__.args): { page: "P3", out: "C:\\...\\P3.png" }
const A = (typeof __CLI__ !== 'undefined' && __CLI__.args) ? __CLI__.args : {};
const pageName = A.page;
const out = A.out;
if (!pageName || !out) throw new Error('args.page and args.out are required');

const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const page = (b.schematic.page || []).find(p => p.name === pageName);
if (!page) throw new Error('page not found: ' + pageName);

await eda.dmt_EditorControl.openDocument(page.uuid);
const ready = await eda.dmt_EditorControl.waitForDocumentReady(page.uuid, 20000);
try { await eda.dmt_EditorControl.zoomToAllPrimitives(); } catch (e) {}
await new Promise(r => eda.sys_Timer.setTimeoutTimer('settle-' + Date.now(), 2600, r));
const img = await eda.dmt_EditorControl.getCurrentRenderedAreaImage();
if (!img) throw new Error('no image returned');
const saved = await eda.sys_FileSystem.saveFileToFileSystem(out, img);
return { ok: true, page: pageName, ready, size: img.size || null, saved, out };
