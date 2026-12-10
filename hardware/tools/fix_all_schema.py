"""Batch-repair the LCEDA page files after an editor save that dropped schema fields.

For every .esch2 page: fill missing ATTR display fields from a complete record of the
same key, add the `display` flag to PRIMITIVE records, and make sure the file ends
with a newline (otherwise the last record is reported as DATA_NOT_JSON).
"""
import json
import glob
import os

NEED = ["rotation", "color", "fontFamily", "fontSize", "fontWeight", "italic",
        "underline", "align", "keyVisible", "valueVisible", "fillColor", "strikeout"]
FALLBACK = {"rotation": 0, "color": None, "fontFamily": None, "fontSize": 9.72222,
            "fontWeight": False, "italic": False, "underline": False, "strikeout": False,
            "align": "LEFT_BOTTOM", "keyVisible": False, "valueVisible": False, "fillColor": None}


def fix(path):
    lines = open(path, encoding="utf-8-sig").read().splitlines()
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

    n_attr = n_prim = 0
    for i, ln in enumerate(lines):
        if '"type":"ATTR"' in ln:
            head, _, body = ln.partition("||")
            try:
                d = json.loads(body.rstrip("|"))
            except Exception:
                continue
            missing = [f for f in NEED if f not in d]
            if not missing:
                continue
            tpl = templates.get(d.get("key"), FALLBACK)
            for f in missing:
                d[f] = tpl.get(f, FALLBACK[f])
            order = ["x", "y", "rotation", "color", "fontFamily", "fontSize", "fontWeight",
                     "italic", "underline", "strikeout", "align", "value", "keyVisible",
                     "valueVisible", "key", "fillColor"]
            out = {k: d[k] for k in order if k in d}
            out.update({k: v for k, v in d.items() if k not in out})
            lines[i] = head + "||" + json.dumps(out, separators=(",", ":"), ensure_ascii=False) + "|"
            n_attr += 1
        elif '"type":"PRIMITIVE"' in ln:
            head, _, body = ln.partition("||")
            try:
                d = json.loads(body.rstrip("|"))
            except Exception:
                continue
            if "display" in d:
                continue
            d2 = {"display": True}
            d2.update(d)
            lines[i] = head + "||" + json.dumps(d2, separators=(",", ":")) + "|"
            n_prim += 1
    open(path, "w", encoding="utf-8", newline="").write("\n".join(lines) + "\n")
    return n_attr, n_prim


for path in sorted(glob.glob(r"hardware/eda/ARDF-Beacon-HW/sch/Schematic1/*.esch2")):
    a, p = fix(path)
    print("%-14s attrs fixed=%-4d primitives fixed=%d" % (os.path.basename(path)[:-6], a, p))
