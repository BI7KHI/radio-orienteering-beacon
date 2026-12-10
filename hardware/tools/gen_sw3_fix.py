import json

kill = [
    "242061b84db775d3", "8d71294eb3cdc196", "38e69f00194c525d",
    "921252544521bee8", "e6d1d0c6cb53809f", "78cf2507cb71642a",
]
adds = [
    {"net": "GND",       "line": [[960, 510], [960, 530]]},
    {"net": "GATE_CTRL", "line": [[980, 510], [980, 530]]},
    {"net": "12V",       "line": [[735, 320], [700, 320]]},
    {"net": "BAT_B+",    "line": [[670, 320], [650, 320]]},
    {"net": "BAT_B+",    "line": [[1085, 535], [1105, 535]]},
    {"net": "VBUS",      "line": [[890, 540], [870, 540]]},
    {"net": "GND",       "line": [[890, 580], [870, 580]]},
]
move = ["bb31e3d58e15ec1c", 890, 560, "C14663"]
nc = ["bf7f0e398e98e04f", 3]

tpl = open(r"hardware/tools/sw3_fix_tpl.js", encoding="utf-8").read()
js = (tpl.replace("%DELETE%", json.dumps(kill))
         .replace("%ADDS%", json.dumps(adds))
         .replace("%MOVE%", json.dumps(move))
         .replace("%NC%", json.dumps(nc)))
open(r"hardware/tools/sw3_fix.js", "w", encoding="utf-8").write(js)
print("generated", len(js), "bytes")
