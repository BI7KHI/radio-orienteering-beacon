#!/usr/bin/env python3
"""Generate lceda-harness/probes/dump_props.js from the eprj3 sources.

The JS dumps every placed component's authoritative properties (Device,
Footprint, LCSC) through sch_SourcePrimitiveComponent.get, which is the only
reliable source after replace()/place() operations.
"""
import glob
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SCH = os.path.join(ROOT, "hardware", "eda", "ARDF-Beacon-HW", "sch", "Schematic1")
OUT = os.path.join(ROOT, "lceda-harness", "probes", "dump_props.js")


def records(path):
    with open(path, encoding="utf-8-sig") as f:
        for line in f:
            line = line.strip()
            if not line.startswith("{"):
                continue
            head, _, body = line.partition("||")
            try:
                yield json.loads(head), json.loads(body.rstrip("|"))
            except Exception:
                continue


def main():
    items = []
    for f in sorted(glob.glob(os.path.join(SCH, "*.esch2"))):
        page = os.path.basename(f)[:-6]
        comps, attrs = {}, {}
        for t, d in records(f):
            if t.get("type") == "COMPONENT":
                comps[t["id"]] = d.get("partId", "")
            elif t.get("type") == "ATTR" and d.get("parentId") in comps:
                attrs.setdefault(d["parentId"], {})[d.get("key")] = d.get("value")
        for cid in comps:
            des = attrs.get(cid, {}).get("Designator")
            if not des or str(des).startswith("#"):
                continue
            items.append({"page": page, "id": cid, "ref": des})

    body = """const ITEMS=%s;
const info=await eda.dmt_Project.getCurrentProjectInfo(); const b=info.data[0];
const out=[];
for(const it of ITEMS){
  const ctx={projectId:info.uuid,schematicName:b.schematic.name,pageName:it.page};
  try{
    const g=await eda.sch_SourcePrimitiveComponent.get({...ctx,primitiveId:it.id});
    const p=(g.ok&&g.value&&g.value.properties)?g.value.properties:{};
    out.push({page:it.page,ref:it.ref,id:it.id,
      device:p.DeviceName||p.Device||'', footprint:p.FootprintName||p.Footprint||'',
      lcsc:p['Supplier Part']||p['LCSC Part Name']||'', value:p.Value||''});
  }catch(e){ out.push({page:it.page,ref:it.ref,id:it.id,err:String(e).slice(0,80)}); }
}
return out;
""" % json.dumps(items, ensure_ascii=False)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(body)
    print(f"{len(items)} components -> {OUT}")


if __name__ == "__main__":
    sys.exit(main())
