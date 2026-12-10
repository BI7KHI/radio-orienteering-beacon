// persist barrier: make sure every pending schematic write is on disk before closing
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 40000 }).catch(() => false);
const st = await eda.sch_SourceDocument.getPersistState().catch(() => 'unknown');
return { persist: st };
