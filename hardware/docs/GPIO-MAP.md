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
| 5 | IO2 | GPIO2 / ADC1_CH2 / FSPIQ / strapping | **未用** | ⚠ strapping，建议外部上拉（本版悬空，手册允许） |
| 6 | IO3 | GPIO3 / ADC1_CH3 | `NTC_SENSE` | ✔ ADC1_CH3 |
| 8 | EN | CHIP_EN | `EN_RC` | ✔ R89 10 k + C82 1 µF（τ=10 ms，手册 §9） |
| 12 | IO0 | GPIO0 / ADC1_CH0 | `VBATT_SENSE` | ✔ ADC1_CH0 |
| 13 | IO1 | GPIO1 / ADC1_CH1 | 未用 | — |
| 16 | IO10 | GPIO10 | `ENC_SW` | ✔ |
| 18 | IO4 | GPIO4 / ADC1_CH4 / I²C SDA | `I2C_SDA` | ✔ |
| 19 | IO5 | GPIO5 / ADC2_CH0 / I²C SCL | `I2C_SCL` | ✔ |
| 20 | IO6 | GPIO6 | `BUZZ_DRV` | ✔ |
| 21 | IO7 | GPIO7 | `ENC_B` | ✔ |
| 22 | IO8 | GPIO8 / strapping | `ENC_A` | ⚠ strapping：SPI 启动需为 1；见 §2 |
| 23 | IO9 | GPIO9 / strapping（弱上拉） | `BOOT_KEY` | ✔ 10 k 上拉 + 按键到地 |
| 26 | IO18 | GPIO18 / USB D− | `USB_DM` | ✔ 22 Ω 串阻 |
| 27 | IO19 | GPIO19 / USB D+ | `USB_DP` | ✔ 22 Ω 串阻 |
| 30 | RXD0 | GPIO20 / U0RXD | `KEY_PA_MCU` | ⚠ 复位弱上拉 → PA 上电窗口；见 §3 |
| 31 | TXD0 | GPIO21 / U0TXD | `PWM_35` | ⚠ 启动日志会驱动 PWM；见 §3 |

## 2. Strapping 与启动

| 脚 | 启动要求 | 本设计 | 风险 |
|---|---|---|---|
| GPIO8 | SPI Boot 需 **1**（表 4-3） | `ENC_A`，R31 **10 k** 上拉 + C51 100 nF | 若上电瞬间编码器 A 对地闭合 → 进入下载模式 |
| GPIO9 | 1（内部弱上拉） | 10 k 上拉 + BOOT 键到地 | 按键卡住会进下载模式 |
| GPIO2 | 不决定启动模式，但建议上拉 | 悬空 | 可接受 |

- EN 的 RC 为 10 k + 1 µF（τ=10 ms），GPIO8 的 RC 为 10 k + 100 nF（τ=1 ms），**GPIO8 先于 EN 释放达到高电平**。
- 首版建议：确认 EC1106S 在定位点 A 相常开；否则把 `ENC_A` 改到 IO1/IO2。

## 3. 上电时序与 PA 键控

- GPIO20/21 复位状态为**弱上拉**（手册引脚表）。
- `KEY_PA_MCU` 高 → Q14 导通 → Q2 栅极低 → `PA_FEED` 加电；因此**上电到固件拉低 GPIO20 之间，PA 处于加电状态**。
- 同一时刻 `PWM_35` 被弱上拉抬高 → RC 滤波后经 D9 注入 FB → PA 电压被压到最低。
- 固件要求：启动第一行把 GPIO20 置 0 并保持，再配置 PWM 占空比，最后才允许键控。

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

> 建议固件用 `adc_oneshot` + 校准，并对 NTC 做 B 值查表；电池采样在 PA 发射瞬间会有跌落，键控窗口内应避免采样或做滤波。
