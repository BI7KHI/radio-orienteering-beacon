import io

path = r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\docs\AUDIT.md"
text = """

---

## 第 28 轮：删除 VSWR 测量 + IRF510 散热器（2026-12-13）

### 1. 用户决策
- VSWR 定向耦合器难以实施 → **删除 VSWR 测量电路**（F-09 关闭）。
- IRF510 配置 TO-220 散热器，并**画入原理图**。

### 2. 实施
删除：
- P5：R64、R87；
- P6：R66、R88、C37、C50、R61、R62、D4、D5、U8、U9。
保留：P6 仅 J7（BNC）+ D7（SMBJ30A）；`ANT_3V5`=L4.2/J7.5/D7.1。
- U3.5（IO2）/U3.13（IO1）原 ADC_VSWR 输入设为 **No-Connect**；
- 删除 P6 旧 VSWR/耦合器注记，新增“VSWR measurement removed”说明。

新增：
- **HS1 = FA-T220-25E（C7466756，TO-220 散热器 41.6×25 mm）**，置于 P5 Q8 附近，2 个安装脚接 GND；要求绝缘垫+绝缘粒+M3 螺钉+导热硅脂；Rth_sa≈5–8 °C/W，Tj≈50–60 °C。

### 3. 验证
| 项 | 结果 |
|---|---|
| 网表 | **101 网络 / 534 引脚 / 0 单脚网** |
| DRC | **0 项** |
| 器件重叠 | 0 |
| BOM | **75 行 / 169 位号**；缺 LCSC/封装/厂商料号 = 0；HS1 C7466756 已入 BOM |
| U3.5/U3.13 | NC |
| format validate | 390 条 `SCHEMA_REQUIRED`（P1 215/P2 6/P3 157/P4 3/P5 6/P6 3），版本性 |

### 4. 固件影响
`ADC_VSWR_FWD/REV` 不存在；固件需删除 VSWR 采样/保护逻辑；功率仍由 P5 FB 注入开环设定，无正向功率遥测。

### 5. 仍开放
- F-14 AMS1117 输出电容 ESR；
- F-16 ESP32 EN RC；
- F-20 C99 采购码 + BUDGET；
- D7 Cj 实测（390 pF→VSWR≈1.53/0.4 dB；1.26 nF→≈3.6/1.9 dB）。
"""
with io.open(path, "a", encoding="utf-8") as f:
    f.write(text)
print("ok")
