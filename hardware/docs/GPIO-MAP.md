# ESP32-C3-MINI-1-N4X 引脚 / GPIO 映射（v1.0）

> 依据：`assets/datasheet/ESP32-C3-MINI-1_datasheet.pdf`（v2.2）表 3-1、§4 Boot Configurations；
> `ESP32-C3_series_datasheet.pdf` 引脚复位状态表。
> 数据来源：v1.0 工程网表（`sch_Netlist.getNetlist('JLCEDA')`）逐脚导出 + `sch_SourcePin.getGeometry`。

## 1. 模块引脚 → 网络

| 焊盘 | 符号名 | 手册功能 | 网络 | 结论 |
|---|---|---|---|---|
| 1,2,11,14,36–53 | GND | Ground | `GND` | ✔ |
| 3 | 3V3 | 电源 | `+3V3` | ✔ |
| 4,7,9,10,15,17,24,25,28,29,32–35 | NC | NC | 已置 No-Connect | ✔ |
| 5 | IO2 | GPIO2 / ADC1_CH2 / strapping | 未用 | 悬空（手册允许；建议外部上拉可选） |
| 6 | IO3 | GPIO3 / ADC1_CH3 | `NTC_SENSE` | ✔ ADC1_CH3 |
| 8 | EN | CHIP_EN | `EN_RC` | ✔ R89 10 k + C82 1 µF（τ=10 ms） |
| 12 | IO0 | GPIO0 / ADC1_CH0 | `VBATT_SENSE` | ✔ ADC1_CH0 |
| **13** | **IO1** | GPIO1 / ADC1_CH1 | **`ENC_A`** | ✔ **编码器 A（本轮从 GPIO8 迁入）** |
| 16 | IO10 | GPIO10 | `ENC_SW` | ✔ |
| 18 | IO4 | GPIO4 / I²C SDA | `I2C_SDA` | ✔ |
| 19 | IO5 | GPIO5 / I²C SCL | `I2C_SCL` | ✔ |
| 20 | IO6 | GPIO6 | `BUZZ_DRV` | ✔ |
| 21 | IO7 | GPIO7 | `ENC_B` | ✔ |
| 22 | IO8 | GPIO8 / strapping | **No-Connect** | ✔ **不再占用 strapping 脚** |
| 23 | IO9 | GPIO9 / strapping（弱上拉） | `BOOT_KEY` | ✔ 10 k 上拉 + 按键到地 |
| 26 | IO18 | GPIO18 / USB D− | `USB_DM` | ✔ 22 Ω |
| 27 | IO19 | GPIO19 / USB D+ | `USB_DP` | ✔ 22 Ω |
| 30 | RXD0 | GPIO20 / U0RXD | `KEY_PA_MCU` | ✔ 高=发射；R91 4.7 k 下拉保证复位关断 |
| 31 | TXD0 | GPIO21 / U0TXD | `PWM_35` | ✔ 高=降低 PA 电压；启动日志不影响（PA 默认关断） |

## 2. Strapping 与启动

| 脚 | 启动要求 | 本设计 | 风险 |
|---|---|---|---|
| GPIO8 | SPI Boot 需 **1** | **NC** | 无（已移走 ENC_A） |
| GPIO9 | 1（内部弱上拉） | 10 k 上拉 + BOOT 键到地 | 按键卡住会进下载模式（正常） |
| GPIO2 | 不决定启动模式，建议上拉 | 悬空 | 可接受 |

- EN 的 RC 为 10 k + 1 µF（τ=10 ms），GPIO8 已无外部电路，启动模式只由 GPIO9 决定。
- 编码器 A 在 GPIO1，上电时无论旋钮位置如何都不会影响启动。

## 3. 上电时序与 PA 键控

- GPIO20/21 复位状态为弱上拉（手册引脚表）。
- `KEY_PA_MCU` 节点有 **R91 4.7 k 到 GND**，R25=1 k、R82=4.7 k：
  - 复位：3.3×4.7/(45+4.7) ≈ **0.31 V** → Q14 截止 → PA **不加电**；
  - 固件驱动高：基极 ≈0.75 V、基极电流 ≈2.4 mA → Q14 饱和 → PA 加电。
- 同一时刻 `PWM_35` 被弱上拉抬高，经 RC/二极管把 PA 电压压到最低；由于 PA 未加电，不产生发射。
- 固件仍建议：启动第一行把 GPIO20 置 0，再配置 PWM，最后才允许键控。

## 4. 外设地址

| 器件 | 7 位地址 | 总线 |
|---|---|---|
| SSD1306 OLED | 0x3C | I²C（IO4/IO5，4.7 k 上拉） |
| BQ25792 | 0x6B | 同上 |
| Si5351A | 0x60 | 同上 |

无地址冲突。

## 5. 模拟采样

| 通道 | 引脚 | 分压/网络 | 换算 |
|---|---|---|---|
| ADC1_CH0 | IO0 | R21 100 k / R22 30 k | Vbat = Vadc × 130/30；12.6 V → 2.91 V |
| ADC1_CH3 | IO3 | R23 10 k 上拉 + RT1 10 k B3950 | 0/25/45 °C → 2.41/1.65/1.09 V |

> 建议固件用 `adc_oneshot` + 校准，并对 NTC 做 B 值查表；PA 发射瞬间电池采样会跌落，键控窗口内应避免采样或做滤波。

## 6. 相对上一版的固件接口变化

| 信号 | 旧 | 新 |
|---|---|---|
| ENC_A | GPIO8 | **GPIO1** |
| ENC_B | GPIO7 | GPIO7（不变） |
| ENC_SW | GPIO10 | GPIO10（不变） |
| KEY_PA | GPIO20 | GPIO20（极性不变，硬件保证复位关断） |
| PWM_35 | GPIO21 | GPIO21（不变） |
