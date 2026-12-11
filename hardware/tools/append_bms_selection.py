import io

p = r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\docs\BMS-SELECTION.md"
t = io.open(p, encoding="utf-8").read()
add = """

---

## 11. 2026-12-11 重新选型（IP2368 停售后的正式替代）

> 详细论证、候选对比、库存/价格证据与 BQ25792 逐脚连接表见 **`hardware/docs/SELECTION-V2.md`**。

**结论**：
- 充电 IC：**BQ25792RQMR（C2862876，QFN-29，立创库存 5609，¥1.40@100）**——真升降压 1–4S/5A、功率管全集成、I²C 0x6B、上电默认即充电；手册明确"POR 检测不到 ACFET/RBFET 时 EN_ACDRV 锁 0"，可省输入保护 MOS。
- PD 受电：**CH224Q（C46061833，DFN-10，库存 12018，¥0.27）**——CFG1 对地 **24 kΩ 请求 12 V**，无需固件。
- 原 IP2368（C5203723）**停售且库存 0**，IP2366（C20415848）库存 0，均不采用。
- 原 §7 的"5 V/2 A 兼容"要求由 BQ25792 的升降压特性满足；若改为"零固件依赖"方案，可用 `CH224Q(20 V) + IP2365`（纯降压），但 5 V 充电器无法给 3S 充电。
"""
if "2026-12-11 重新选型" not in t:
    io.open(p, "w", encoding="utf-8").write(t.rstrip() + add)
    print("BMS-SELECTION appended")
else:
    print("already present")
