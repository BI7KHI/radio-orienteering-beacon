import io

path = r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\docs\AUDIT.md"
text = """

---

## 第 26 轮：非阻塞项实施 + 磁环选型（Taobao，2026-12-12）

### 1. 非阻塞建议实施（原理图）
| 项 | 改动 | 结果 |
|---|---|---|
| C13/C28 | X7R 1.2 nF → **C0G GRM1885C1H122JA01D（C97876）** | LPF1/LPF3 节点重建，网表 107/0 |
| C26 | 220 pF → **200 pF C0G GRM1885C1H201JA01D（C77390）** | 谐振点回到约 3.56 MHz |
| L20 | 10 µH → **4.7 µH TNR6045S-4R7MTF（C42380241）** | 符合 TPS562201 5 V 推荐 |
| F1 | 1210L110 → **1210L150/16WR（C207048，1.5 A hold）** | PTC 降额余量改善 |
| 蜂鸣器 | 新增 **D10 1N4148W（C2892570）** 反并在 BZ1 | 感性尖峰续流 |
| Y1 | 新增 **C83/C84 4.7 pF C0G（C161179）** XA/XB 对地 | CL≈12.35 pF，接近晶振 12 pF 负载 |
| IO2 | 新增 **R90 10 kΩ** 到 +3V3 | strapping 脚防毛刺 |
| EN RC / AMS1117 / PTC 文件 | EN RC 本轮因与 KEY_PA_MCU 走线冲突回退；AMS1117 建议保留为 Layout 前决定 | 见 PRE-LAYOUT §3.1 |

### 2. 磁环选型（Taobao，浏览器）
- BN-43-202（13.5×7.5×10×4 mm，¥3/只，已售 400+，包邮，3 只起包邮）：`https://item.taobao.com/item.htm?id=940787379400`
- FT37-43（¥1.5–1.8/只，51–77 人付款）：淘宝搜索 “FT37-43 磁环”
- 建议：BN-43-202 ×10 + FT37-43 ×10 + 0.4 mm 漆包线 1 卷，预算约 ¥50–60
- 详见 `hardware/docs/MAGNETIC-SOURCING.md`；**未下单/未付款**（仅浏览并尝试加购，购物车数量未确认变化）。

### 3. 验证
| 项 | 结果 |
|---|---|
| 网表 | **107 网络 / 0 单脚网** |
| DRC | warning：`NETOBJECTONGRID` L20、`ONENETNAME` P6、6 条 `ATTRMATCHCODE`（器件标准化面板待同步）；无 error/悬空/单端 |
| 器件重叠 | 0 |
| BOM | **78 行 / 181 位号**；缺 LCSC/封装/厂商料号 = 0 |

### 4. 器件标准化限制
`sch_SourcePrimitiveComponent.replace()` 刷新属性后，6 条 `ATTRMATCHCODE` 仍在；API 不提供“器件标准化”操作（已搜索 standard/标准化 无结果）。需在 EDA 图形界面执行一次“器件标准化”面板同步，或在 Layout 前接受这 6 条 warning。
"""
with io.open(path, "a", encoding="utf-8") as f:
    f.write(text)
print("ok")
