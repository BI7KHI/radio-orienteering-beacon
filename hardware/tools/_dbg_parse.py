import subprocess, json
p = subprocess.run(["git", "show", "HEAD:hardware/eda/ARDF-Beacon-HW/sch/Schematic1/P1_BMS.esch2"],
                   capture_output=True, text=True, encoding="utf-8", errors="replace",
                   cwd=r"C:\Users\Admin\Desktop\radio-orienteering-beacon")
t = p.stdout
print("len", len(t))
print("count COMPONENT", t.count('"type":"COMPONENT"'))
lines = [l for l in t.splitlines() if '"type":"COMPONENT"' in l]
print("lines", len(lines))
if lines:
    head = lines[0].partition("||")[0]
    print(repr(head[:100]))
    try:
        print(json.loads(head))
    except Exception as e:
        print("ERR", e)
