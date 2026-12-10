import io
import os

ROOT = r"C:\Users\Admin\Desktop\radio-orienteering-beacon"
p = os.path.join(ROOT, "hardware", "tools", "bom_budget.py")
t = io.open(p, encoding="utf-8").read()
entry = "    'C2867945': '1:5.12|10:4.26|30:3.82|100:3.39|500:3.14|1000:3.00',\n"
anchor = "    'C398357': '1:2.32|10:1.81|30:1.59|100:1.32|500:1.19|1000:1.12',\n"
if "C2867945" not in t:
    t = t.replace(anchor, anchor + entry)
    io.open(p, "w", encoding="utf-8").write(t)
    print("patched price ladder")
else:
    print("already present")
