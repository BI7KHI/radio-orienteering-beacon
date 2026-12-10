// pilot: re-instantiate one component from its library device and dump attributes
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: "P1_Power" };
const dev = await eda.lib_Device.getByLcscIds("C14663");
const d = Array.isArray(dev) ? dev[0] : dev;
if (!d) return { err: 'nodev' };
const r = await eda.sch_SourcePrimitiveComponent.replace({
  ...ctx, primitiveId: "d259a7c37ec97efb", libraryUuid: d.symbol.libraryUuid, name: d.name
});
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 15000 }).catch(() => false);
await new Promise(x => eda.sys_Timer.setTimeoutTimer('w', 1200, x));
const g = await eda.sch_SourcePrimitiveComponent.get({ ...ctx, primitiveId: "d259a7c37ec97efb" });
return { replace: r.ok ? 'ok' : r.error.code, dev: d.name,
         value: g.ok ? g.value : g.error.code };
