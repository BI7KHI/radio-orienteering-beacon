import json
import os
import urllib.request

import pymupdf

ROOT = r"C:\Users\Admin\Desktop\radio-orienteering-beacon"
OUT = os.path.join(ROOT, "hardware", "docs", "_work", "fet_candidates")
os.makedirs(OUT, exist_ok=True)
CANDS = {
    "AO3402": "https://datasheet.lcsc.com/datasheet/pdf/08fc2dd6ece24e8b9b21c4ec5a331cef.pdf?productCode=C14385",
    "AO3406": "https://datasheet.lcsc.com/datasheet/pdf/6293bea87ba917523c1d301d90d2a9a0.pdf?productCode=C88051",
    "DMN3051L": "https://datasheet.lcsc.com/datasheet/pdf/4eb884a1c49a59666e616cb80d7cd788.pdf?productCode=C155348",
    "FDN337N": "https://datasheet.lcsc.com/datasheet/pdf/d67070812511673ea816c6566c3bc0c6.pdf?productCode=C2984752",
    "SI2308": "https://datasheet.lcsc.com/datasheet/pdf/2cc3affb8fe8db16c53ba117249df2e3.pdf?productCode=C5337194",
}
for name, url in CANDS.items():
    path = os.path.join(OUT, name + ".pdf")
    if not os.path.exists(path):
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        data = urllib.request.urlopen(req, timeout=30).read()
        open(path, "wb").write(data)
    print("=====", name)
    try:
        doc = pymupdf.open(path)
        text = ""
        for page in doc[:4]:
            text += page.get_text() + "\n"
        # print head + key lines
        for key in ("VDS", "VGS", "Vgs", "Drain-Source", "Gate-Source", "ID(", "Continuous", "RDS(on)", "RDS(ON)", "Qg"):
            idx = text.find(key)
            if idx >= 0:
                print(key, "->", text[max(0, idx - 60):idx + 160].replace("\n", " ")[:220])
    except Exception as e:
        print("ERR", e)
