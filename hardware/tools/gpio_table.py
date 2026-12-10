"""Build the ESP32-C3-MINI-1-N4X pad -> net table from the fresh netlist."""
import json

# physical module pad -> (pin name, datasheet function)  [ESP32-C3-MINI-1 datasheet v2.2, Table 3-1]
PIN = {}
for p in (1, 2, 11, 14, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53):
    PIN[p] = ('GND', 'Ground')
PIN[3] = ('3V3', 'Power supply')
for p in (4, 7, 9, 10, 15, 17, 24, 25, 28, 29, 32, 33, 34, 35):
    PIN[p] = ('NC', 'NC')
PIN[5] = ('IO2', 'GPIO2, ADC1_CH2, FSPIQ')
PIN[6] = ('IO3', 'GPIO3, ADC1_CH3')
PIN[8] = ('EN', 'High: on; low: off. Do not float')
PIN[12] = ('IO0', 'GPIO0, ADC1_CH0, XTAL_32K_P')
PIN[13] = ('IO1', 'GPIO1, ADC1_CH1, XTAL_32K_N')
PIN[16] = ('IO10', 'GPIO10, FSPICS0')
PIN[18] = ('IO4', 'GPIO4, ADC1_CH4, FSPIHD, MTMS')
PIN[19] = ('IO5', 'GPIO5, ADC2_CH0, FSPIWP, MTDI')
PIN[20] = ('IO6', 'GPIO6, FSPICLK, MTCK')
PIN[21] = ('IO7', 'GPIO7, FSPID, MTDO')
PIN[22] = ('IO8', 'GPIO8, strapping')
PIN[23] = ('IO9', 'GPIO9, strapping (BOOT)')
PIN[26] = ('IO18', 'GPIO18, USB D-')
PIN[27] = ('IO19', 'GPIO19, USB D+')
PIN[30] = ('RXD0', 'GPIO20, U0RXD')
PIN[31] = ('TXD0', 'GPIO21, U0TXD')

d = json.loads(open(r'hardware\docs\_work\_nets_round3.json', encoding='utf-8-sig').read())['value']
net_of = {}
for row in d:
    for pin in row['pins']:
        ref, _, num = pin.partition('.')
        if ref == 'U3':
            net_of[num] = row['name']

print('| 焊盘 | 符号名 | 手册功能 | 原理图网络 |')
print('|---|---|---|---|')
for p in range(1, 54):
    name, func = PIN[p]
    net = net_of.get(str(p), '(NC)')
    print('| %d | %s | %s | `%s` |' % (p, name, func, net))
