import io

path = r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\docs\AUDIT.md"
text = """

---

## 第 23 轮：PA 电源 TPS54331 → TPS552872 Buck-Boost 12.1 V（2026-12-12）

按用户选择 **Q1=A（Buck-Boost 稳定 12 V）** 实施，关闭 F-01/F-02/F-03。

**选型**
- 原 U5 TPS54331DR 为 Buck，3S 电池 9–12.6 V 下最大占空比 90–93%，无法输出 12.56 V；且 EN 接 +12 V 超绝对最大 6 V、BOOT 电容仅 15 nF。
- 新 U21 **TPS552872RYQR**（LCSC C22427496，21 脚 VQFN-HR 3×5 mm，3.0–36 V 输入，4 A 全集成四开关 Buck-Boost，Vout 0.8–22 V）。数据手册 SLVSHG1（2023-08）§8.2 典型应用即 9–18 V→12 V。

**设计值**
| 项 | 值 | 依据 |
|---|---|---|
| Vout | 1.2×(1+100 k/11 k)=**12.11 V** | FB VREF=1.2 V，R14 沿用 100 k，R15 6.8 k→11 k（C25950） |
| 限流 | RSNS=**50 mΩ**（C601102，1 W 1206）→1 A | VSNS 50 mV，手册 Eq.18 |
| 电感 | L13=**4.7 µH**（C42380241） | 400 kHz 档推荐 4.7 µH |
| 开关频率 | R83=47 k→≈425 kHz | 100 k→200 kHz / 8.4 k→2.2 MHz |
| EN/UVLO | 100 k/22 k → 阈值≈6.8 V | 分压式 UVLO |
| COMP | 22 k + 22 nF | 按手册 Eq.24–26 估算（21.5 k/22 nF） |
| VCC/BOOT | 4.7 µF；2×0.1 µF | 手册 §5 |
| 输入/输出电容 | 10 µF×2 + 0.1 µF；22 µF×2 + 0.1 µF | 手册 §8.2.2.4–5 |
| 功率控制 | 保留 R77/C73/D9/R79 FB 注入，PA 摆幅≈6.7–12.1 V | 1.2–4.1 W |

**改动**：删除 U5、D6、L2(22 µH)、C17、C18、R13；新增 U21、L13、C77、C78、C79、C80、C81、R83、R84、R85、R86；R15→11 k、R6→22 k、C24→22 nF；P5 文字注记同步（TPS552872、12.11 V、RSNS/FSW/COMP）。

**验证**
| 项 | 结果 |
|---|---|
| 网表 | **107 网络 / 0 单脚网**；+PA35V=9 脚、VOUT_BB=4 脚、SW1/SW2_BB 各 3 脚、BT1/BT2_BB 各 2 脚、VCC/EN/FSW/COMP/FB 全部正确 |
| DRC | 1 条 warning `ATTRMATCHCODE`（C79/C80/R84 新器件料号待标准化），无 error |
| 器件重叠 | 0 |
| BOM | **79 行 / 176 位号**；缺 LCSC/封装/厂商料号 = 0 |
| format validate | P5 6 条 schema 字段缺失（版本性现象） |

**说明**：TPS552872 为 21 脚 VQFN，新增电源块以“引脚短桩 + 网络标签”画出（便于快速改图），Layout 时需按手册 §8.4 重新排布功率回路（VIN/SW1/SW2/VOUT/AGND/PGND、CIN/COUT 紧贴引脚）。
"""
with io.open(path, "a", encoding="utf-8") as f:
    f.write(text)
print("ok")
