const out = {};
const args = (typeof __CLI__ !== 'undefined' && __CLI__.args) || {};
const target = args.out || 'C:\\Users\\Admin\\Desktop\\radio-orienteering-beacon\\lceda-harness\\viewer\\shots\\live.png';
let info = null;
for (let i = 0; i < 60; i++) {
  try { info = await eda.dmt_Project.getCurrentProjectInfo(); } catch (e) {}
  if (info && info.data && info.data.length && info.data[0].schematic) break;
  await new Promise(r => setTimeout(r, 400));
}
if (!info || !info.data || !info.data.length) return { err: 'not ready' };
const page = info.data[0].schematic.page[0];
try { await eda.dmt_EditorControl.openDocument(page.uuid); } catch (e) { out.openErr = String(e && e.message || e); }
try { out.ready = await eda.dmt_EditorControl.waitForDocumentReady(page.uuid, 20000); } catch (e) { out.readyErr = String(e && e.message || e); }
try { await eda.dmt_EditorControl.zoomToAllPrimitives(); out.zoomed = true; } catch (e) { out.zoomErr = String(e && e.message || e); }
await new Promise(r => setTimeout(r, 2500));
try {
  const img = await eda.dmt_EditorControl.getCurrentRenderedAreaImage();
  out.img = img ? { size: img.size, type: img.type } : null;
  if (img) out.saved = await eda.sys_FileSystem.saveFileToFileSystem(target, img);
} catch (e) { out.imgErr = String(e && e.message || e); }
return out;
