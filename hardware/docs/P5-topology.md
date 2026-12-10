# P5 144 MHz 功放 —— 拓扑与待确认连接

> 来源：P5 图页说明块（只能从渲染图读取，`.esch2` 的 TEXT 记录正文为空）。
> 状态：**拓扑已还原，网表未落成**。图上节点与引脚号存在多处无法从数据侧确认的对应关系，
> 盲写网表会得到错误连接，因此本页暂保持"快照重建"状态，待人工/下一轮逐节点确认后落网表。

## 1. 说明块原文

```
LPF7 (input): L 56nH/100nH, C 27pF (design 28.31pF), 30pF (31.30pF),
              fc=150MHz, H2 -36.6dB, H3 78.4dB (5:4)
Driver 2SC3357 A-class: Ic=40mA, Vce=6V via 150R collector drop,
        36R emitter degeneration, 10k/2.2k bias, 100nF bypass
Final: 2x 2SC3357, 1R emitter ballast, 100nF base coupling,
       0.33W carrier / 0.92W PEP; collectors fed from modulated +PA144
A2A: +PA144 = TONE_1K x (1 + 100k/33k) = x4.03;
     m=(Vmax-Vmin)/(Vmax+Vmin), m=75% => Vmin = 0.143*Vmax (-16.9dB)
Rules T2.8: ERP 0.25-1W, m 70-80%, tone = 82.6Hz PWM x 1kHz LUT, 2-stage RC 3kHz on P2
OPEN: TLV9061 Vmax=5.5V but drawn on +12V -> use 36V op-amp (TLV9301) or PNP level shift
```

## 2. 已确认的连接（来自原始网表快照的两端网络）

| 网络 | 连接 |
|---|---|
| +12V | L17.2 / Q7.2 / R17.2 |
| +PA144 | C38.2 / C42.2 / L19.2 / R9.2 |
| GND（18 脚） | C30.1 C31.1 C32.1 C33.1 C35.1 C38.1 C39.1 C40.1 C41.1 R10.1 R12.2 R18.1 R20.1 R28.1 R29.1 R7.1 R8.1 U7.3 |
| 中间节点 | Q3.2–R19.1 / Q3.3–R20.2 / L17.1–R19.2 / C34.2–L18.1 / C36.2–Q4.1 / Q4.3–R28.2 / Q5.3–R29.2 / J6.5–L11.1 / Q6.2–Q7.3 / Q7.1–R12.1 |
| 跨页 | CLK_144 → L13.2；TONE_1K → U7.4（IN+） |

## 3. 待确认（写网表前必须逐条对图）

1. **输入 LPF 串并关系**：L13/L14/L15/L16 依次串联 + C30/C31/C32 各自对地（几何上成立，但节点归属需按引脚号确认）。
2. **Q3 引脚映射**：网表里 `Q3.2` 与 `Q3.3` 到底对应 B/C 中哪一个（几何序是 E/B/C，网表序不一致）。
3. **级间耦合**：C34 → L18 → C35(对地) → C36 → 末级基极，还是 C35 另有去处。
4. **末级集电极**：Q4.C/Q5.C 是否直接并联后经 L19 取 +PA144、C38 是旁路还是耦合。
5. **输出低通**：L8/L9/L10/L11 与 C39/C40/C41 的节点归属，以及 J6.5 是否就是中心导体。
6. **A2A 调制器**：U7 的非反相增益网络（100k/33k 对应 R11/R12 哪两只）、Q6/Q7(BD139) 的串行调制接入点、R9/R10 分压与 C42 的位置。

## 4. 器件级已知问题

**TLV9061 供电矛盾**：Vmax = 5.5 V，但本页画在 +12 V 上。量产必须二选一：
换 TLV9301（36 V）或加 PNP 电平移位。说明块已标注 OPEN。
