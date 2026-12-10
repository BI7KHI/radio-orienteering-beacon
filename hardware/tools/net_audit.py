import json, sys

path = sys.argv[1] if len(sys.argv) > 1 else r'hardware\docs\_work\_nets_round2.json'
d = json.loads(open(path, encoding='utf-8-sig').read())
rows = d['value'] if isinstance(d, dict) and 'value' in d else d
print('nets', len(rows))
singles = [r for r in rows if r['count'] == 1]
print('single-pin nets', len(singles), [r['name'] for r in singles])
for r in rows:
    if r['name'] in ('GND', 'NTC_SENSE', '$2N2293') or r['count'] == 1:
        print(' ', r['name'], r['count'], r['pins'] if r['count'] < 8 else '')
want = ['+12V', '+5V', '+3V3', 'BAT_B+', 'BAT_B-', 'I2C_SDA', 'I2C_SCL', 'USB_DP', 'USB_DM',
        'ENC_A', 'ENC_B', 'ENC_SW', 'BOOT_KEY', 'USER_KEY', 'TONE_1K', 'BUZZ_DRV',
        'ADC_VSWR_FWD', 'ADC_VSWR_REV', 'NTC_SENSE', 'VBATT_SENSE',
        'CLK_3V5', 'CLK_144', 'OUT_144', 'RF_OUT', 'ANT_3V5', 'ANT_144',
        'MOD_DRV', 'MOD_FB', 'TX_FWD', 'TX_REV', 'FWD_DET', 'REV_DET']
for r in rows:
    if r['name'] in want:
        print('KEY %-14s %2d  %s' % (r['name'], r['count'], ', '.join(r['pins'][:12])))
