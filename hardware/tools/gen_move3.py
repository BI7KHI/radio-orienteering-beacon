import io

p = r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\tools\p5_pwm_move2.js"
src = io.open(p, encoding="utf-8").read()
pairs = [
    ("x: 290, y: 510, nets: { '1': 'PWM_35', '2': 'RC_FILT' }", "x: 560, y: 530, nets: { '1': 'PWM_35', '2': 'RC_FILT' }"),
    ("x: 350, y: 510, nets: { '1': 'RC_FILT', '2': 'GND' }", "x: 630, y: 530, nets: { '1': 'RC_FILT', '2': 'GND' }"),
    ("x: 290, y: 450, nets: { '1': 'RC_FILT', '2': 'GND' }", "x: 560, y: 470, nets: { '1': 'RC_FILT', '2': 'GND' }"),
    ("x: 350, y: 450, diode: true", "x: 630, y: 470, diode: true"),
    ("x: 290, y: 390, nets: { '1': 'INJ_C', '2': 'FB_35' }", "x: 700, y: 470, nets: { '1': 'INJ_C', '2': 'FB_35' }"),
]
for a, b in pairs:
    if a not in src:
        print("MISS:", a)
    src = src.replace(a, b)
io.open(r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\tools\p5_pwm_move3.js", "w", encoding="utf-8").write(src)
print("move3 written")
