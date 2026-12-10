#!/usr/bin/env python3
"""Generate the explicit netlist for P2 (MCU page) from the pin inventory."""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PINS = os.path.join(ROOT, "hardware", "docs", "_work", "_pins.json")
OUT = os.path.join(ROOT, "hardware", "docs", "netlist-P2.json")

pins = json.load(open(PINS, encoding="utf-8-sig"))
u3 = next(c for c in pins if c.get("page") == "P2_MCU" and c.get("ref") == "U3")

# U3 pin name -> net, everything unnamed joins GND when its name is GND
u3_net = {
    "3V3": "+3V3",
    "EN": "+3V3",
    "IO0": "VBATT_SENSE",
    "IO3": "NTC_SENSE",
    "IO5": "I2C_SCL",
    "IO6": "I2C_SDA",
    "IO9": "BOOT_KEY",
    "RXD0": "USER_KEY",
    "IO18": "USB_DM",
    "IO19": "USB_DP",
}
nets = {}
gnd = []
for p in u3["pins"]:
    if p["n"] == "GND":
        gnd.append(["U3", "GND"])
    elif p["n"] in u3_net:
        nets.setdefault(u3_net[p["n"]], []).append(["U3", p["n"]])
nets["GND"] = gnd

# peripherals
add = {
    "+12V": [["R21", "2"]],
    "VBATT_SENSE": [["R21", "1"], ["R22", "2"]],
    "NTC_SENSE": [["R23", "1"], ["RT1", "2"]],
    "+3V3": [["R23", "2"], ["R24", "2"], ["R25", "2"], ["C21", "2"], ["C22", "2"],
             ["C23", "2"], ["USB1", "VCC"], ["J2", "3"]],
    "GND": [["R22", "1"], ["RT1", "1"], ["C21", "1"], ["C22", "1"], ["C23", "1"],
            ["USB1", "GND"], ["SW1", "1"], ["SW1", "2"], ["SW2", "1"], ["SW2", "2"], ["J2", "4"]],
    "I2C_SCL": [["J2", "1"]],
    "I2C_SDA": [["J2", "2"]],
    "BOOT_KEY": [["SW1", "3"], ["SW1", "4"], ["R24", "1"]],
    "USER_KEY": [["SW2", "3"], ["SW2", "4"], ["R25", "1"]],
    "USB_DP": [["R26", "1"]],
    "USB_DM": [["R27", "1"]],
    "USB_DP_EDGE": [["R26", "2"], ["USB1", "D+"]],
    "USB_DM_EDGE": [["R27", "2"], ["USB1", "D-"]],
}
for net, members in add.items():
    nets.setdefault(net, []).extend(members)

# a symbol may expose several pins with the same name: emit NAME#2, NAME#3 ...
for net in nets:
    used = {}
    out = []
    for ref, name in nets[net]:
        used.setdefault((ref, name), 0)
        used[(ref, name)] += 1
        out.append([ref, name if used[(ref, name)] == 1 else '%s#%d' % (name, used[(ref, name)])])
    nets[net] = out

json.dump({"page": "P2_MCU", "nets": nets}, open(OUT, "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print("P2 nets:", {k: len(v) for k, v in nets.items()})
