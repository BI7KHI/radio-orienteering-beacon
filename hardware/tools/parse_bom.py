import json, sys, re, csv

path = r'hardware\docs\_work\_nets_round1.json'
s = open(path, encoding='utf-8-sig').read()
d = json.loads(s)
rows = d['value'] if isinstance(d, dict) and 'value' in d else d
print('nets', len(rows))
singles = [r for r in rows if r['count'] == 1]
print('single-pin nets', len(singles))
for r in singles:
    print('  SINGLE', r['name'], r['pins'])
for r in rows:
    if r['name'] in ('(none)', '$2N2293'):
        print('NET', r['name'], r['count'], r['pins'])

# BOM parse
p = r'hardware\bom\ARDF-Beacon-HW_BOM.csv'
txt = open(p, encoding='utf-16').read()
rows = list(csv.DictReader(txt.splitlines(), delimiter='\t'))
print('BOM rows', len(rows))
tot = 0
for r in rows:
    tot += len([x for x in (r['Designator'] or '').split(',') if x.strip()])
print('BOM total designators', tot)
# missing LCSC
bad = [r for r in rows if not (r.get('Supplier Part') or '').strip()]
print('missing LCSC rows', len(bad), [b['Designator'] for b in bad])
