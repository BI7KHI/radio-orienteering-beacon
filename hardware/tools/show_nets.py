import json, os, sys

W = r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\docs\_work"


def load_cli(path):
    t = open(path, encoding="utf-8-sig", errors="replace").read()
    i = t.find('{"ok"')
    return json.loads(t[i:])


rows = load_cli(os.path.join(W, "_nets_std2.json"))["value"]
# rebuild from rows only gives ref.pin. Need raw netlist: rerun? Instead read stored raw netcheck? We saved only rows.
# Load full netlist if available via _nets_std2.json? rows only. Print rows as is.
want = sys.argv[1:] or ["D2", "D1", "Q1", "F1", "Q11", "SW3", "U1", "U2", "L20", "C1", "C4", "C3", "R1", "R2", "C6", "C2", "C5"]
for r in rows:
    hits = [p for p in r["pins"] if p.split(".")[0] in want]
    if hits:
        print(r["name"], ":", " ".join(r["pins"]))
