import io

path = r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\docs\AUDIT.md"
text = """

---

## 第 21 轮：Layout 前最终检查（器件标准化后，2026-12-12）

用户完成“器件标准化”并提交 `4998c96` 后，按“逐页网表 + DRC + 手册核对 + 关键阻值/功率/热计算”做 Layout 前最终检查，详见 **`hardware/docs/PRE-LAYOUT-FINAL-CHECK.md`**。

**基线复核（人工改动 Review）**
- `4998c96` 相对 `cea0823`：P1/P5 的器件 ID 与属性被标准化重写；Q8 料号由 IRF510→**IRF510PBF（C727603）**，封装 TO-220AB；U5 封装 SOIC-8_L5.0；U13 注释 CH224Q。
- 网表逐脚对比：**102 网络 / 532 引脚 / 0 单脚网，0 差异**；NC 数量不变（P1 19、P3 18、P4 2、P6 2）。
- `human_check.py --accept` 已将标准化后的状态记为新的 Agent 基线。

**机器检查**
| 项 | 结果 |
|---|---|
| 慢速网表 | 102 网络 / 0 单脚网 |
| DRC（含 warning） | **0 项**（`ATTRMATCHCODE` 随标准化清零） |
| 器件重叠 | 0 |
| BOM | 78 行 / 170 位号；缺 LCSC/封装/厂商料号 = 0 |
| format validate | P1 215 / P2 3 / P3 157 / P4 3 / P5 9 / P6 25 条 `SCHEMA_REQUIRED`（EDA 保存省略字段的版本性现象，非电气问题） |

**阻塞问题（9 项，Layout 前必须解决）**
1. **F-01** TPS54331 EN（U5.3）直接接 +12 V，超绝对最大 6 V；
2. **F-02** TPS54331 BOOT 电容 C17=15 nF，手册要求 0.1 µF；
3. **F-03** 3S 电池（9–12.6 V）经 Buck 无法产生 12.56 V：Dmax 90–93%，实际 PA 供电仅 8.1–11.7 V，PA 1.8–3.8 W、天线口 1.5–3.2 W，且随电量漂移；
4. **F-04** `KEY_3V5` 仅 R5.2/C27.2 两脚、全工程悬空；Q2 高边 P-FET 也无法用 3.3 V 关断，A1A 键控不成立；
5. **F-05** Q2 AO3401A Vgs=−12.56 V 超 ±12 V（应换 AO3407A）；
6. **F-06** P2 D2（10 V 稳压管）直接并在 `FUSED_12V` 母线、Q1 栅极直接接地：Vbat>10 V 时母线被钳位、PTC 跳闸；Q1 AO3401A Vgs=−12.6 V 也超 ±12 V；
7. **F-07** P6 检波器无衰减：峰值检波输出 = Vpk−Vf（1 W≈9.7 V、3.3 W≈17.9 V），超 TLV9061 输入绝对最大 3.8 V；R64/R66 0603 功耗也超 0.1 W；
8. **F-08** 天线 TVS D7=SMBJ15A（待机 15 V）低于 RF 峰值 18–20 V，会在设计功率下钳位，且结电容加载 50 Ω；
9. **F-09** VSWR 的 FWD/REV 都取自 `ANT_3V5` 同一节点，方向性为零；3.5 MHz 微带耦合器（λ/4≈21 m）不可实现。

**建议修改（非阻塞）**：C13/C28 换 C0G（F-10）、C26→200 pF（F-11）、IRF510 散热（F-12）、F1 PTC 降额（F-13）、AMS1117 陶瓷输出稳定性（F-14）、TPS562201 电感 10 µH→4.7 µH（F-15）、ESP32 EN RC（F-16）、蜂鸣器续流二极管（F-17）、Y1 补 4 pF 负载电容（F-18）、IO2 上拉（F-19）、C99 采购码/BUDGET 过时（F-20）。

**结论**：标准化后的连接与 DRC 状态良好，但上述 9 项硬件设计问题需用户先决策（PA 电源架构 / 键控方式 / VSWR 方案），再改图并重跑网表与 DRC，之后才能进入 Layout。
"""
with io.open(path, "a", encoding="utf-8") as f:
    f.write(text)
print("appended", len(text))
