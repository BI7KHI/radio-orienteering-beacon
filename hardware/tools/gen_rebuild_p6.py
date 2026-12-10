"""Generate a JS probe that rebuilds P6 wiring from the last-good snapshot (_regions.json).
Diagonal segments are split into orthogonal legs (LCEDA source API rejects non-orthogonal wires)."""
import json

snap = json.loads(open(r'hardware\docs\_work\_regions.json', encoding='utf-8-sig').read())['value']
p6 = [p for p in snap['pages'] if p['page'] == 'P6_PA_144'][0]


def ortho(line):
    pts = [tuple(p) for p in line]
    out = [pts[0]]
    for nxt in pts[1:]:
        x1, y1 = out[-1]
        x2, y2 = nxt
        if x1 == x2 and y1 == y2:
            continue
        if x1 != x2 and y1 != y2:
            out.append((x2, y1))
        out.append((x2, y2))
    return [[p[0], p[1]] for p in out]


wires = [{'net': w.get('net') or '', 'line': ortho(w['line'])} for w in p6['wires']]
labels = [{'net': l.get('net') or '', 'x': l['x'], 'y': l['y']} for l in p6['labels']]

js = """
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const page = (b.schematic.page || []).find(p => (p.name || '').includes('P6'));
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: page.name };
const WIRES = %s;
const LABELS = %s;
const log = { delWires: 0, delLabels: 0, addWires: [], addLabels: [] };

const r = await eda.sch_Document.getElementsInRegion({ ...ctx, region: { minX: -200, minY: -200, maxX: 3000, maxY: 3000 }, types: ['Wire', 'NetLabel'] });
for (const e of (r.value || [])) {
  try {
    if (e.type === 'Wire') { const d = await eda.sch_SourcePrimitiveWire.remove({ ...ctx, primitiveId: e.primitiveId }); if (d.ok) log.delWires++; }
    else { const d = await eda.sch_SourcePrimitiveAttribute.removeNetLabel({ ...ctx, primitiveId: e.primitiveId }); if (d.ok) log.delLabels++; }
  } catch (err) {}
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);

for (const w of WIRES) {
  try { const a = await eda.sch_SourcePrimitiveWire.add({ ...ctx, line: w.line, net: w.net }); log.addWires.push(a.ok ? 1 : (a.error && a.error.code)); }
  catch (e) { log.addWires.push('ERR ' + (e.code || String(e))); }
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);

for (const l of LABELS) {
  try { const a = await eda.sch_SourcePrimitiveAttribute.addNetLabel({ ...ctx, net: l.net, x: l.x, y: l.y, rotation: 0, mirror: false }); log.addLabels.push(a.ok ? 1 : (a.error && a.error.code)); }
  catch (e) { log.addLabels.push('ERR ' + (e.code || String(e))); }
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 40000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 40000 }).catch(() => false);
return { log, nWires: WIRES.length, nLabels: LABELS.length };
""" % (json.dumps(wires, ensure_ascii=False), json.dumps(labels, ensure_ascii=False))

open(r'hardware\tools\rebuild_p6.js', 'w', encoding='utf-8').write(js)
print('wires', len(wires), 'labels', len(labels))
