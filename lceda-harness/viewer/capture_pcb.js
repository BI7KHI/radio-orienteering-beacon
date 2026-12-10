// 抓取 PCB 画布截图（headless 可用：需 zoom + 等待渲染）
const target = 'C:\\Users\\Admin\\Desktop\\radio-orienteering-beacon\\lceda-harness\\viewer\\shots\\live.png';
const out = {};
let info = null;
for (let i = 0; i < 60; i++) {
  try { info = await eda.dmt_Project.getCurrentProjectInfo(); } catch (e) {}
  if (info && info.data && info.data.length && info.data[0].pcb) break;
  await new Promise(r => setTimeout(r, 400));
}
if (!info || !info.data || !info.data.length || !info.data[0].pcb) return { err: 'no pcb' };
const pcb = info.data[0].pcb;
try { await eda.dmt_EditorControl.openDocument(pcb.uuid); } catch (e) { out.openErr = String(e && e.message || e); }
try { out.ready = await eda.dmt_EditorControl.waitForDocumentReady(pcb.uuid, 20000); } catch (e) { out.readyErr = String(e && e.message || e); }
try { await eda.dmt_EditorControl.zoomToAllPrimitives(); out.zoomed = true; } catch (e) { out.zoomErr = String(e && e.message || e); }
await new Promise(r => setTimeout(r, 2800));
try {
  const img = await eda.dmt_EditorControl.getCurrentRenderedAreaImage();
  out.img = img ? { size: img.size, type: img.type } : null;
  if (img) out.saved = await eda.sys_FileSystem.saveFileToFileSystem(target, img);
} catch (e) { out.imgErr = String(e && e.message || e); }
return out;
