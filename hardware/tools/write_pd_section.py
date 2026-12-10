#!/usr/bin/env python3
"""Update BMS-SELECTION.md: PD 12V + 5V/2A backward-compatible charging architecture."""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
P = os.path.join(ROOT, "hardware", "docs", "BMS-SELECTION.md")

SECTION = """
## 7. PD 充电方案修订（12 V 档 + 向下兼容 5 V/2 A）

### 7.1 需求变化

| 项 | 原方案 | 新要求 |
|---|---|---|
| PD 电压 | 20 V | **仅 12 V 档** |
| 兼容输入 | 无 | **5 V / 2 A 普通充电器也要能充** |
| 充电对象 | 3S（12.6 V） | 同 |

### 7.2 关键约束：5 V 输入必须升压

3S 满充 12.6 V，**12 V 输入也不足以充满**（压差为负），5 V 更不用说。
所以充电器必须是**升降压（buck-boost）**型；CX 线性的 CN3767（降压型）在
5 V/12 V 输入下都充不满 3S，原方案作废。

### 7.3 候选与决策

| 候选 | LCSC | 封装 | 输入 | 能力 | 结论 |
|---|---|---|---|---|---|
| **IP2368** | **C5203723** | QFN-48 7×7 | 5–20 V | PD3.0 协议 + 升降压 + 2–4S 充电 + 库仑计 | **选用（单芯片）** |
| IP2366 | C20415848 | QFN-40 5×5 | 5–20 V | 升降压 + PD，5 A | 备选（更小封装） |
| BQ25798 | C2876593 | QFN-29 | 3.6–24 V | 升降压充电，需 I²C 由 MCU 配置 | 备选（需软件） |
| SC8815 | C429908 | QFN-32 | 宽压 | 升降压控制器，需外置 MOS | 成本方案 |
| CN3767（原） | C81968 | SSOP-10 | — | 降压型，**5 V/12 V 充不满 3S** | **作废** |

**决策：IP2368 单芯片**。

- 自带 PD3.0 协议：配置为请求 **12 V**；对端为 5 V 普通充电器时按 5 V 取电，
  内部升降压升到 12.6 V 继续充电 —— 天然满足"向下兼容"。
- 集成充电管理与库仑计，省掉 CH224K + CN3767 两颗。
- 外围：功率电感、输入/输出电容、采样电阻、I²C（可选，接 ESP32-C3 读取电量）。

### 7.4 对图页的影响（待改）

`P7_BMS` 当前画的是 `CH224K (U11) + CN3767 (U12)`，需替换为 **IP2368（U11）**：

1. 删 U11/U12 及其外围（R44/R45 的 CC 电阻、CN3767 的 DRV/COM/MPPT 外围）；
2. 放 IP2368（QFN-48）+ 功率电感（4.7–10 µH，≥3 A）+ 输入 10 µF ×2 + 输出 22 µF ×2 +
   采样电阻（10 mΩ）；
3. 重画 `USB_VBUS / CHG_OUT / I²C_SDA / I²C_SCL` 网络；
4. I²C 可与 P3 的 `I2C_SCL/I2C_SDA` 同名合并，由 ESP32-C3 读电量。

### 7.5 充电功率估算

| 输入 | 电流 | 输入功率 | 3S 充电电流（效率 90%） |
|---|---|---|---|
| 12 V（PD） | 2 A | 24 W | ≈1.7 A |
| 5 V（普通） | 2 A | 10 W | ≈0.7 A（升压后约 0.7 A） |

3S 3000 mAh：PD 12 V 约 1.8 h 充满；5 V/2 A 约 4.5 h —— 满足"向下兼容"定位。
"""

t = open(P, encoding="utf-8").read()
if "## 7. PD 充电方案修订" not in t:
    open(P, "a", encoding="utf-8").write(SECTION)
    print("BMS-SELECTION.md updated")
else:
    print("already present")
