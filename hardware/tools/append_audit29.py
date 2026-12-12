import io

path = r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\docs\AUDIT.md"
text = """

---

## 第 29 轮：ESP32 EN 审计 + 补 RC（2026-12-13）

### 1. 审计发现
- U3.8（EN）原直接接 +3V3：垂直短接线 U3.8→U3.3 的 +3V3 母线，无 R/C。
- ESP32-C3-MINI-1 数据手册 v2.2：
  - §3.1：EN 不可浮空；
  - §9：建议 EN 加 RC 延时，**R=10 kΩ、C=1 µF**；
  - §4.3/表 4-6：tSTBL ≥50 µs、tRST ≥50 µs。
- 判定：直接接 +3V3 无上电延时，不满足手册建议，列为需修改。

### 2. 实施
- 断开 U3.8 与 +3V3 的垂直短接线（保留 U3.3 的 +3V3）；
- 新增 **R89 10 kΩ（C25804）**：+3V3→EN_RC；
- 新增 **C82 1 µF（C15849，CL10A105KB8NNNC）**：EN_RC→GND；
- 网络：`EN_RC` = U3.8/R89.1/C82.2；τ=10 ms。

### 3. 用户忽略项
- F-14 AMS1117：已人工处理（P2 C3→10 µF、C4→22 µF、新增 C17 22 µF），忽略；
- D7 Cj：忽略，保留 SMBJ30A；
- F-20 C99/BUDGET：已排查，忽略。

### 4. 验证
| 项 | 结果 |
|---|---|
| 网表 | **102 网络 / 540 引脚 / 0 单脚网** |
| DRC | **0 项** |
| 重叠 | 0 |
| BOM | **77 行 / 172 位号**；缺 LCSC/封装/厂商料号 = 0 |
| EN | U3.8=EN_RC，R89.2=+3V3，C82.1=GND，C82.2=EN_RC |

结论：EN RC 已按手册补齐并复验；电气检查通过。
"""
with io.open(path, "a", encoding="utf-8") as f:
    f.write(text)
print("ok")
