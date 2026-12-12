import io

path = r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\docs\AUDIT.md"
text = """

---

## 第 25 轮：VSWR 定向耦合器设计定稿（F-09，2026-12-12）

用户已选 **V1（变压器式 tandem match）**。本轮完成设计输入与计算，输出 `hardware/docs/VSWR-COUPLER.md`。

**拓扑**：TR1 电流变压器（主线 1T，次级 12T，一端 GND、一端 FWD_SAMPLE）；TR2 电压变压器（初级 12T 跨线对地，次级 1T 串在 FWD_SAMPLE/REF_SAMPLE 之间）；FWD/REF 各接 50 Ω 终端 R89/R90，检波器直连采样节点。

**计算**：耦合 −21.6 dB；3.3 W 时采样 22.9 mW / 1.51 Vpk，检波输出约 1.26 V（TLV9061 输入上限 3.8 V）；1 W 时约 0.58 V；方向性目标 ≥20 dB；插入损耗目标 <0.2 dB。磁芯 FT37-43（或 BN-43-202），12T 约 50–60 µH。

**待实施**：删除 R64/R66/R87/R88；`ANT_3V5` 拆为 `ANT_LPF`/`ANT_PORT`（中间 TR1 初级 1T）；新增 TR1/TR2 磁环绕组与 R89/R90 50 Ω 终端；D4/D5、U8/U9、C37/C50/R61/R62 保持；D7 保留在 ANT_PORT。

P6 页面注记已改为指向 `docs/VSWR-COUPLER.md`。本轮未改电气网表（仍 107 网络 / 0 单脚网；DRC 6 条 `ATTRMATCHCODE` warning）。
"""
with io.open(path, "a", encoding="utf-8") as f:
    f.write(text)
print("ok")
