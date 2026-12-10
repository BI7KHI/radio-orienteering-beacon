// bulk rebind: refresh component attributes from their library device
const JOBS = [["P1_Power", "d259a7c37ec97efb", "C2", "C14663"], ["P1_Power", "ba65b1bca28f7639", "C5", "C14663"], ["P1_Power", "9075c68695c82acf", "C6", "C14663"], ["P2_MCU", "2c2d0e72afae33b0", "U3", "C5290152"], ["P2_MCU", "0016f36d8d7edc5c", "R21", "C25803"], ["P2_MCU", "8ed8d8900ddf43e5", "C22", "C14663"], ["P2_MCU", "8cecafc362cfbeb5", "C23", "C14663"], ["P3_Synth", "55833fae94fe438b", "Y2", "C5136773"], ["P3_Synth", "6db650a80aa04081", "C12", "C14663"], ["P3_Synth", "1f9091846b4672c8", "J4", "C124375"], ["P4_PA_3V5", "a796e981ab48e901", "U5", "C2071648"], ["P4_PA_3V5", "7e7c16bac0a8526f", "J5", "C2837587"], ["P4_PA_3V5", "7ada614750a1c561", "R13", "C25803"], ["P4_PA_3V5", "87e831f1b6566944", "R14", "C25803"], ["P4_PA_3V5", "9a8a485035140928", "R15", "C269697"], ["P4_PA_3V5", "98bf9b6dbcc1655d", "R16", "C96347"], ["P4_PA_3V5", "d7d9570c6ee7e50e", "R5", "C25804"], ["P4_PA_3V5", "6346202a10c59932", "R6", "C25804"], ["P4_PA_3V5", "48681b648d7a8560", "C15", "C15850"], ["P4_PA_3V5", "754c1d444e8eddda", "C16", "C14663"], ["P4_PA_3V5", "c287bfe60ea97cb3", "C18", "C14663"], ["P4_PA_3V5", "81c25be8817f099c", "C19", "C45783"], ["P4_PA_3V5", "9670b24d78909475", "C20", "C14663"], ["P4_PA_3V5", "72cc047a1516ec63", "C25", "C14663"], ["P4_PA_3V5", "3f1dd325ab41a4ee", "L12", "C135300"], ["P4_PA_3V5", "a63c94d34525acd8", "L3", "C42380241"], ["P4_PA_3V5", "bf55cbf1fc41a5da", "L4", "C135300"], ["P4_PA_3V5", "9c2467e3d511be1e", "L5", "C42380227"], ["P4_PA_3V5", "59a27768f597a8ed", "L6", "C316351"], ["P4_PA_3V5", "eedc4a8502145fa2", "L7", "C42380241"], ["P5_PA_144", "6e2a46c837473801", "C33", "C14663"], ["P5_PA_144", "16b081b51e075849", "C34", "C14663"], ["P5_PA_144", "f3eabdfae2d49042", "C36", "C14663"], ["P5_PA_144", "37854b0ead55dc65", "C37", "C14663"], ["P5_PA_144", "a0e74a0e405a349f", "C38", "C14663"], ["P5_PA_144", "55486d0dcd7e64c0", "J6", "C20415779"], ["P5_PA_144", "e388beb088ec47f6", "R12", "C25803"], ["P5_PA_144", "45442ab197a42349", "R9", "C25803"], ["P6_Antenna", "fa9bc6d633a3b975", "C61", "C14663"], ["P6_Antenna", "5eaf044a81e52311", "C62", "C14663"]];
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const out = { ok: 0, fail: 0, log: [] };
for (const [page, id, ref, lcsc] of JOBS) {
  const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: page };
  let d = null;
  try {
    const got = await eda.lib_Device.getByLcscIds(lcsc);
    d = Array.isArray(got) ? got[0] : got;
  } catch (e) { /* ignore */ }
  if (!d) { out.fail++; out.log.push(ref + ':nodev:' + lcsc); continue; }
  const r = await eda.sch_SourcePrimitiveComponent.replace({
    ...ctx, primitiveId: id, libraryUuid: d.symbol.libraryUuid, name: d.name
  });
  if (r.ok) out.ok++; else { out.fail++; out.log.push(ref + ':' + r.error.code); }
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 30000 }).catch(() => false);
return out;
