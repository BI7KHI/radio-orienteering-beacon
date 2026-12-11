import io

ROOT = r"C:\Users\Admin\Desktop\radio-orienteering-beacon"

# SPEC §11 numbers
p = ROOT + r"\hardware\docs\SCHEMATIC-DESIGN-SPEC.md"
t = io.open(p, encoding="utf-8").read()
r = [
    ("72/84 行取到立创实时价，**电子料 ¥132.52/板**；单板总成本（5 片打样摊薄 + 10 % 备用金）**≈¥760**；10 片 ≈¥720/板",
     "93/97 行取到立创实时价，**电子料 ¥134.01/板**；单板总成本（5 片打样摊薄 + 10 % 备用金）**≈¥772**；10 片 ≈¥728/板"),
    ("- BOM：`hardware/bom/ARDF-Beacon-HW_BOM.csv`（84 行 / **179 位号**，缺 LCSC 0，缺封装 0）。",
     "- BOM：`hardware/bom/ARDF-Beacon-HW_BOM.csv`（97 行 / **209 位号**，缺 LCSC 0，缺封装 0）。"),
]
for a, b in r:
    if a not in t:
        print("MISS spec:", a[:60])
    t = t.replace(a, b)
io.open(p, "w", encoding="utf-8").write(t)
print("SPEC budget numbers updated")

# AUDIT round-12
p2 = ROOT + r"\hardware\docs\AUDIT.md"
t2 = io.open(p2, encoding="utf-8").read()
add = """

---

## 第 12 轮：BQ77915 栅极网络补齐 + 预算 V1.3（2026-12-11）

| 项 | 修正 | 复验 |
|---|---|---|
| CHG 驱动 | U10.13 → **R71 1 kΩ（RCHG）** → Q10 栅极 | `CHG_DRV`=2 脚、`CHG_G`=3 脚（Q10.1/R71.2/R74.1） |
| DSG 驱动 | U10.12 → **R72 4.7 kΩ（RDSG）** → Q9 栅极 | `DSG_DRV`=2 脚、`DSG_G`=3 脚（Q9.1/R72.2/R73.1） |
| DSG 栅源 | **R73 1 MΩ**（DSG_G↔SENSE） | `SENSE` 4 脚（U10.11/Q9.2/R43.1/R73.2） |
| CHG 栅源 | **R74 3.3 MΩ**（CHG_G↔GND，负载移除使能） | `CHG_G` 3 脚 |
| CTRC/CTRD | **R75/R76 10 MΩ** 到 VSS（手册限流电阻） | `CTRC_C`/`CTRD_C` 各 2 脚 |

**验收**：**123 网络 / 0 单脚网 / DRC 仅 1 条 ATTRMATCHCODE 警告 / 7 页 validate 0 / 器件重叠 0**；BOM **97 行 / 209 位号**。

**预算 V1.3**（新增 21 个料号按立创 USD 阶梯价 ×7.25 折算）：
- 电子料 **¥134.01/板**（电容 10.41、电感 13.06、半导体 61.54、连接器 20.76、模块 22.53）
- 单板（5 片摊薄+10% 备用）**¥772.36**；10 片 **¥728.09/板**；50 片 **¥688.67/板**
- 批次总投入：5 片 ≈¥3,862 / 10 片 ≈¥7,281 / 50 片 ≈¥34,433

> 价格修正说明：此前 SELECTION-V2 中 BQ25792/CH224Q 的"¥1.40/¥0.27"实为**美元**阶梯价，已更正为人民币折算价 **¥10.12 / ¥1.98@100**。
"""
if "第 12 轮" not in t2:
    io.open(p2, "w", encoding="utf-8").write(t2.rstrip() + add)
    print("AUDIT round-12 appended")
