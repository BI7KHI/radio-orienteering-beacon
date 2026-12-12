import io

p = r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\tools\bump_titleblock_v20.js"
t = io.open(p, encoding="utf-8").read()
t = t.replace("value: 'V2.0'", "value: 'V2.1'")
io.open(p, "w", encoding="utf-8").write(t)
print("patched titleblock script:", "'V2.1'" in t)
