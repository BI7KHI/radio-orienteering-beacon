import sys, re
import fitz

path = sys.argv[1]
kws = sys.argv[2:]
doc = fitz.open(path)
for i, page in enumerate(doc):
    t = page.get_text()
    if not kws:
        print(f"=== page {i+1}\n{t[:1500]}")
        continue
    low = t.lower()
    for kw in kws:
        if kw.lower() in low:
            idx = low.find(kw.lower())
            s = max(0, idx - 400)
            e = min(len(t), idx + 900)
            print(f"=== page {i+1} [{kw}]\n{t[s:e]}\n")
            break
