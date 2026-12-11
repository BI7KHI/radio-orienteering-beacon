import io

p = r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\docs\SCHEMATIC-DESIGN-SPEC.md"
t = io.open(p, encoding="utf-8").read()
repl = [
    ("| P1 | `P1_BMS.esch2` | 电池保护 + PD 充电 + 电源开关 | BQ7791500PWR（U10）、IP2368（U11）、Q9/Q10/Q11、J9 电池、J10 USB-C |",
     "| P1 | `P1_BMS.esch2` | 电池保护 + PD 充电 + 电源开关 | BQ7791500PWR（U10）、**BQ25792（U11）**、**CH224Q（U13）**、Q9/Q10/Q11、J9 电池、J10 USB-C |"),
    ("   ├─ IP2368 PD 充电（J10 USB-C，PD3.0，支持 5 V→12.6 V 升压充电）",
     "   ├─ CH224Q PD 受电（J10 USB-C，请求 12 V）+ BQ25792 升降压充电（5–20 V 输入 → 3S 12.6 V）"),
    ("| 充电 | IP2368 3S 配置：R49 9.1 k（BAT_NUM）、R50 10 k（VSET）、R52 7.5 k（ISET） | 12.6 V / 2–3 A 档 | IP2368 DS |",
     "| 充电 | **BQ25792**：PROG 电阻 R59 = 10.5 kΩ → POR 默认 **3S / VREG 12.6 V / ICHG 1 A**（上下电即充，不依赖固件）；ILIM_HIZ 分压 → 输入 3 A；I²C 0x6B 可改写 ICHG/状态 | 12.6 V，默认 1 A（可软件提到 2 A） | BQ25792 表 9-1/9-2 |"),
    ("- 🔴 **BQ77915 AVDD(pin2)/VTB(pin19) 直连 BAT_B+ 12.6 V（手册绝对最大 3.6 V）**；",
     "- 🔴 **BQ77915 AVDD(pin2)/VTB(pin19) 直连 BAT_B+ 12.6 V（手册绝对最大 3.6 V）**——仍在待修；"),
    ("- 🟠 SRP/SRN 反接、PRES 接 GND（HIBERNATE）、IP2368 VBUSG 短 VBUS、H 桥驱动脚悬空缺 4×NMOS、LX(28) 误接电感节点；",
     "- ✅ **充电链路已重画**（2026-12-11）：IP2368（停售）→ **BQ25792 + CH224Q**，原 VBUSG/H 桥/LX 等缺陷随器件移除（见 `P1-REWORK-PLAN.md` §8 执行记录）；\n- 🟠 BQ77915 侧仍待修：SRP/SRN 反接、PRES 接 GND（HIBERNATE）；"),
    ("- 🟠 **IP2368（C5203723）已停售**（立创），须在 Layout 前选定替代（如 SW3518S/SC8815 方案需重画 P1）。",
     "- ✅ **IP2368（C5203723）停售**已解决：改用 BQ25792（C2862876，库存 5609）+ CH224Q（C46061833，库存 12018），见 `SELECTION-V2.md`。"),
    ("- I²C 总线：Si5351A(0x60) + **MCP4725(0x61，A0=+3V3)** + SSD1306 OLED(0x3C) + IP2368 状态寄存器 + J2 扩展；4.7 kΩ 上拉。",
     "- I²C 总线：Si5351A(0x60) + **MCP4725(0x61，A0=+3V3)** + SSD1306 OLED(0x3C) + **BQ25792(0x6B)** + J2 扩展；4.7 kΩ 上拉。"),
    ("- 采购风险：**IP2368 停售**、IRF510 无现货（用 IRF510PBF）、S8050 停售、SWPA6045 22 µH/1 µH 停售；5 个 `C99…` 为 EDA 内部编号，下单前需映射到实际立创编号。",
     "- 采购风险（已处理）：IP2368→BQ25792+CH224Q；IRF510→**IRF510PBF（C727603）**；S8050→**S9013（C239009）**；SWPA6045 22 µH/1 µH→**YNR6045-220M（C341068）/ANR6045T1R0N（C7497118）**；TPS54331DRG4→**TPS54331DR（C9865）**；PTC→**1210L110/16WR（C720185）**；NTC→**KNTC0603/10KJ3950（C20612968）**。"),
    ("| R-04 | 🟠 高 | SRP/SRN 反接、PRES→GND、IP2368 VBUSG 短 VBUS、H 桥驱动悬空缺 4×NMOS、LX(28) 误接 | 按 IP2368/BQ77915 手册重画 P1 相应网络 |",
     "| R-04 | ✅ 部分修复 | 充电部分已重画（BQ25792+CH224Q）；BQ77915 的 SRP/SRN、PRES 仍待修 | 按 BQ77915 手册修 SRP/SRN 与 PRES/RHIB |"),
    ("| R-10 | 🟡 中 | IP2368 停售、IRF510/S8050/部分电感停售 | 选定替代料并重画/改 BOM |",
     "| R-10 | ✅ 已解决 | IP2368/IRF510/S8050/部分电感停售 | 替代料已选定并落 BOM（见 §11 与 `SELECTION-V2.md`） |"),
]
for a, b in repl:
    if a not in t:
        print("MISS:", a[:60])
    t = t.replace(a, b)
io.open(p, "w", encoding="utf-8").write(t)
print("SCHEMATIC-DESIGN-SPEC updated")
