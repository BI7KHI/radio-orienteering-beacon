import json
d = json.load(open(r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\docs\_work\_comps_std.json", encoding="utf-8"))["P5_PA_3V5"]
for k, v in sorted(d.items(), key=lambda kv: (kv[1]["y"] or 0, kv[1]["x"] or 0)):
    print(f"{k:5s} {v['x']:6.0f} {v['y']:6.0f} {v['value']}")
