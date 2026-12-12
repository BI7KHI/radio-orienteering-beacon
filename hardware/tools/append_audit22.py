import io

path = r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\docs\AUDIT.md"
text = """

---

## 第 22 轮：PA 键控修复（K1b：NPN 电平转换 + 去 USER 键，2026-12-12）

按用户选择实施 **F-04/F-05**：PA 键控由“悬空的 KEY_3V5 + 3.3 V 直驱高边 P-FET”改为 NPN 电平转换。

**改动（P3/P5，已落盘）**
- P3：删除 USER 键 **SW1**（含 3 根连线）；原 USER_KEY 网络改为 **KEY_PA_MCU**（U3.30/IO20 → R25 10 k）；R25 另一端由 +3V3 改为 **KEY_PA**（同时删除该处 +3V3 网络符号）。
- P5：Q2 由 AO3401A 换为 **AO3407A（Vgs ±20 V，C727158，与 Q11 同料）**；新增 **Q14 S9013**（B=KEY_PA、E=GND、C=GATE_KEY）与 **R82 4.7 k**（基极下拉，上电默认关断）；R5 10 k 由 KEY_3V5 改接 **+PA35V**；C27 150 nF 保持栅源。
- 逻辑：GPIO20 高 → Q14 导通 → Q2 栅极拉低 → PA 开；GPIO20 低/高阻 → R5 把栅极拉回源极 → PA 关（τ=1.5 ms）。R82 4.7 k 与 R25 10 k 分压保证 UART RX 上拉时 Vbe<0.3 V，上电不会误开 PA。
- 页面文字说明同步更新（P5 键控注记、P3 GPIO 注记）。

**验证**
| 项 | 结果 |
|---|---|
| 网表 | **102 网络 / 0 单脚网**；`GATE_KEY`=4 脚（R5.1/C27.1/Q2.G/Q14.C）、`KEY_PA`=3 脚（R25.2/Q14.B/R82.1）、`KEY_PA_MCU`=2 脚（U3.30/R25.1）、`+PA35V` 含 R5.2/C27.2 |
| 旧网络 | `KEY_3V5`、`USER_KEY` 已消失；SW1.1–4 全部移除；BOOT_KEY 仍为 3 脚（R24.1/SW2.2/U3.23） |
| DRC | 0 项 |
| 器件重叠 | 0 |
| BOM | 78 行 / **171 位号**：Q2→AO3407、+Q14 S9013、+R82 4.7 k、−SW1；缺 LCSC/封装/厂商料号 = 0 |
| format validate | 仍为 EDA 保存字段缺失的版本性统计（P3 157 / P5 9），无新增电气错误 |

**下一步**：F-03 PA 电源（TPS552872 Buck-Boost 12 V）、F-06 Q1/D2、F-07/F-08/F-09 P6 检波/天线 TVS/VSWR 耦合器。
"""
with io.open(path, "a", encoding="utf-8") as f:
    f.write(text)
print("ok")
