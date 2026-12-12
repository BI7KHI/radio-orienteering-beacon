import pymupdf, re

p = r"C:\Users\Admin\Desktop\radio-orienteering-beacon\assets\datasheet\ESP32-C3-MINI-1_datasheet.pdf"
d = pymupdf.open(p)
text = "\n".join(pg.get_text() for pg in d)
print("pages", len(d), "chars", len(text))
for m in re.finditer(r"EN", text):
    s = max(0, m.start() - 300)
    e = min(len(text), m.start() + 500)
    seg = text[s:e].replace("\n", " ")
    if any(k in seg for k in ["pull", "RC", "delay", "reset", "chip", "Enable", "enable"]):
        print("---", m.start())
        print(seg[:800])
