"""Fill in schema-required fields that the editor omitted from ATTR records.

The editor writes some ATTR records without the text/display fields (rotation, color,
keyVisible, ...).  format validate reports 5 errors per such record.  We copy the
field values from a complete record of the same key, so visibility stays as designed.
"""
import json
import sys
from collections import Counter

import sys
PATH = sys.argv[1] if len(sys.argv)>1 else r"hardware/eda/ARDF-Beacon-HW/sch/Schematic1/P1_BMS.esch2"
NEED = ["rotation", "color", "fontFamily", "fontSize", "fontWeight", "italic",
        "underline", "align", "keyVisible", "valueVisible", "fillColor", "strikeout"]

lines = open(PATH, encoding="utf-8-sig").read().splitlines()

# 1) build a template per key from complete records
templates = {}
for ln in lines:
    if '"type":"ATTR"' not in ln:
        continue
    head, _, body = ln.partition("||")
    try:
        d = json.loads(body.rstrip("|"))
    except Exception:
        continue
    if all(f in d for f in NEED):
        templates.setdefault(d.get("key"), {f: d[f] for f in NEED})

fallback = {"rotation": 0, "color": None, "fontFamily": None, "fontSize": 9.72222,
            "fontWeight": False, "italic": False, "underline": False, "strikeout": False,
            "align": "LEFT_BOTTOM", "keyVisible": False, "valueVisible": False, "fillColor": None}

fixed = 0
for i, ln in enumerate(lines):
    if '"type":"ATTR"' not in ln:
        continue
    head, _, body = ln.partition("||")
    try:
        d = json.loads(body.rstrip("|"))
    except Exception:
        continue
    missing = [f for f in NEED if f not in d]
    if not missing:
        continue
    tpl = templates.get(d.get("key"), fallback)
    for f in missing:
        d[f] = tpl.get(f, fallback[f])
    # keep a stable, readable field order: put the display fields first like the editor does
    order = ["x", "y", "rotation", "color", "fontFamily", "fontSize", "fontWeight",
             "italic", "underline", "strikeout", "align", "value", "keyVisible",
             "valueVisible", "key", "fillColor"]
    out = {k: d[k] for k in order if k in d}
    out.update({k: v for k, v in d.items() if k not in out})
    lines[i] = head + "||" + json.dumps(out, separators=(",", ":"), ensure_ascii=False) + "|"
    fixed += 1

open(PATH, "w", encoding="utf-8").write("\n".join(lines))
print("attr records fixed:", fixed)
print("templates keys:", sorted(k for k in templates if k))
