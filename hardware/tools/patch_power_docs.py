import io

ROOT = r"C:\Users\Admin\Desktop\radio-orienteering-beacon"

# README doc link
p = ROOT + r"\README.md"
t = io.open(p, encoding="utf-8").read()
row = "| [hardware/docs/POWER-SOURCE-COMPARISON.md](hardware/docs/POWER-SOURCE-COMPARISON.md) | 供电方案探查：1.5 V 干电池可行性/续航 vs 3S 18650/21700 对比（含计算脚本） |\n"
if "POWER-SOURCE-COMPARISON" not in t:
    anchor = "| [hardware/docs/RF-System.md](hardware/docs/RF-System.md)"
    t = t.replace(anchor, row + anchor)
    io.open(p, "w", encoding="utf-8").write(t)
    print("README link added")

# AUDIT round-17
p = ROOT + r"\hardware\docs\AUDIT.md"
t = io.open(p, encoding="utf-8").read()
add = """

---

## 第 17 轮：供电方案探查（1.5 V 干电池 vs 3S 锂电，2026-12-12）

**不修改原理图/BOM**，仅做可行性、续航与对比分析（详见 `hardware/docs/POWER-SOURCE-COMPARISON.md`，计算脚本 `hardware/tools/power_budget.py`）。

**结论**：
- 负载模型（电池侧）：常发 4 W = 8.81 W；5 min 周期发 1 min @4 W = 2.12 W；常发 1 W = 2.75 W；1 min 周期发 12 s @1 W = 0.91 W。
- **3S1P 21700（50E 5000 mAh，50 Wh）可直接替换**：电压窗口与 BQ77915/BQ25792/TPS54331 完全一致，续航 4 W 5.7 h / 5 min 周期 23.6 h / 1 W 18.2 h / 短周期 55 h（18650 基线为 3.4/14.1/10.9/33 h），仅需换电池仓。
- **8 节 1.5 V 干电池（12 V 级）不能跑 4 W**：TPS54331 是 Buck，无法从 12.8 V 满电包得到 12.56 V PA 轨；只能用于 1 W 档（8×AA ≈5.8–6.5 h，8×D ≈30–40 h）。
- **10 节（15 V）干电池**可前段维持 4 W：10×AA ≈1.2–1.4 h、10×D ≈8–9 h（1.4 kg），但需停用 3S 锂电保护/充电链路、增加整包 LVC（9.0 V 切断）、必要时改 Buck-Boost。
- 干电池 ¥/Wh 为一次性 ~0.5–1.9 元；21700 按 500 次循环摊薄约 0.003 元/Wh/循环，且重量仅为 10×D 的 1/7。

**建议**：优先 21700 3S1P；若干电池必须，走"10 节 + 独立 2P 接口 + LVC + 功放轨改造"路径，作为独立改动任务。
"""
if "第 17 轮" not in t:
    io.open(p, "w", encoding="utf-8").write(t.rstrip() + add)
    print("AUDIT round-17 appended")
