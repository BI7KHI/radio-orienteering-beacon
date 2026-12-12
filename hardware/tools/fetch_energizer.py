import os
import urllib.request

import pymupdf

ROOT = r"C:\Users\Admin\Desktop\radio-orienteering-beacon"
OUT = os.path.join(ROOT, "hardware", "docs", "_work", "batt_ds")
os.makedirs(OUT, exist_ok=True)
URLS = {
    "EN91_AA": "https://data.energizer.com/pdfs/en91.pdf",
    "E91_AA": "https://data.energizer.com/pdfs/e91.pdf",
    "EN95_D": "https://data.energizer.com/pdfs/en95.pdf",
    "E95_D": "https://data.energizer.com/pdfs/e95.pdf",
    "L91_AA_lithium": "https://data.energizer.com/pdfs/l91.pdf",
}
for name, url in URLS.items():
    path = os.path.join(OUT, name + ".pdf")
    try:
        if not os.path.exists(path):
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            open(path, "wb").write(urllib.request.urlopen(req, timeout=30).read())
        doc = pymupdf.open(path)
        text = ""
        for page in doc[:3]:
            text += page.get_text() + "\n"
        print("=====", name, "pages", len(doc))
        # extract lines around mAh / mA
        for key in ("Milliamp", "mAh", "Continuous Discharge", "Constant Current"):
            idx = text.find(key)
            if idx >= 0:
                print(text[max(0, idx - 200):idx + 900].replace("\n", " ")[:1100])
                print("---")
                break
    except Exception as e:
        print("ERR", name, e)
