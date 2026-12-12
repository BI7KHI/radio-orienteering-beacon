import io

p = r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\docs\AUDIT.md"
t = io.open(p, encoding="utf-8").read()
add = """

---

## 第 16 轮：Q9/Q10 换 Vgs≥20V 的 30V N-FET（2026-12-12）

**背景**：BQ77915 `VFETON` 最大 14 V（VDD≥12 V 时 11–14 V），原 AO3400A 的 Vgs 绝对最大常见 ±12 V，裕量不足。

**选型（详见 `P1-BMS-DATASHEET-CHECK.md` §4.1）**：

| 候选 | 料号 | Vds/Vgs | Id/脉冲 | Rds@10V | 库存 | 结论 |
|---|---|---|---|---|---|---|
| **DMN3051L-7** | **C155348** | 30 V/±20 V | 4.5 A/5.8 A/20 A | 38 mΩ | 2315 | ✅ 选用 |
| AO3406 | C88051 | 30 V/±20 V | 3.6 A/15 A | 50 mΩ | 6165 | 备选（库存多） |
| SI2308 | C5337194 | 60 V/±20 V | 2.5 A/10 A | 85 mΩ | 40620 | 备选（最便宜） |
| AO3402 | C14385 | 30 V/**±12 V** | 4 A | 52 mΩ | 101960 | ❌ 否决（Vgs 仍 ±12 V） |

**落图**：Q9/Q10 原位替换 DMN3051L-7（SOT-23 G1/S2/D3 pin-to-pin），栅极/源极/漏极网络保持 DSG_G/SENSE/FET_MID 与 CHG_G/GND/FET_MID。

**复验**：102 网络 / 0 单脚网；DSG_G/CHG_G 各 3 脚、SENSE 4 脚、FET_MID 2 脚正确；BOM 80 行/170 位号；电子料 ¥98.48/板（单板 ¥719.50、10 片 ¥680.09）。

**采购提示**：DMN3051L-7 现货 2315 pcs（≈1157 板），批量 >1000 板建议切 AO3406（6165）或 SI2308（40620），三者 SOT-23 引脚兼容，仅改 BOM。数据手册已存入 `assets/datasheet/DMN3051L_datasheet.pdf` / `AO3406_datasheet.pdf`。
"""
if "第 16 轮" not in t:
    io.open(p, "w", encoding="utf-8").write(t.rstrip() + add)
    print("AUDIT round-16 appended")
