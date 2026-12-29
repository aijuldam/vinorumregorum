"""Build stories/stories.csv: one row per place that needs a story.
Run from the repo root:  python3 scripts/make_stories_csv.py"""
import csv, json
names = json.load(open('data/names.json'))
hier = json.load(open('data/hierarchy_fr.json'))
A, T = hier['a'], hier['t']
twin = {t for v in T.values() for t in v}
kc = {}
for v in A.values():
    for p in v: kc[p] = kc.get(p, 0) + 1
nm = lambda cc, s: names.get('PDO-%s-%s' % (cc, s), [s])[0]
sto = {k.split('-', 1)[1]: v for k, v in json.load(open('stories/stories.json'))['s'].items() if k.startswith('FR-')}
def row_of(v):
    return dict(history_en=v['en'].get('h', ''), history_fr=v['fr'].get('h', ''), pairings_en=v['en'].get('p', ''), pairings_fr=v['fr'].get('p', ''),
                sources=' ; '.join('%s | %s' % (n, u) for n, u in v['src']))
EXAMPLES = {'A1359': 'EXAMPLE. History done; pairings still to add from a named source.',
            'A0993': 'EXAMPLE. A straight history.',
            'A0819': 'EXAMPLE. Shows how to handle a legend: tell it, then say what the record shows.'}
COLS = ['id','country','appellation','lies_within','same_area_as','status','history_en','history_fr','pairings_en','pairings_fr','sources','notes']
rows = []
for pid, v in names.items():
    _, cc, s = pid.split('-', 2)
    if cc == 'FR' and s in twin: continue
    r = dict.fromkeys(COLS, ''); r.update(id=pid, country=cc, appellation=v[0], status='todo')
    if cc == 'FR':
        r['lies_within'] = ' > '.join(nm('FR', p) for p in reversed([p for p in A.get(s, []) if kc.get(p, 0) >= 5]))
        r['same_area_as'] = ', '.join(nm('FR', t) for t in T.get(s, []))
        if s in sto:
            r.update(row_of(sto[s]))
            r['status'] = 'example' if s in EXAMPLES else 'done'
            r['notes'] = EXAMPLES.get(s, 'Already written and live on the map prototype; skip.')
    rows.append(r)
order = {'example': 0, 'done': 1, 'todo': 2}
rows.sort(key=lambda r: (order[r['status']], r['country'] != 'FR', r['country'], r['appellation'].lower()))
with open('stories/stories.csv', 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=COLS); w.writeheader(); w.writerows(rows)
from collections import Counter
print(len(rows), Counter(r['status'] for r in rows), sorted(Counter(r['country'] for r in rows).items()))
