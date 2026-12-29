import json, sqlite3, re
from shapely import wkb
from shapely.strtree import STRtree
c = sqlite3.connect('file:/home/claude/eu_pdo/EU_PDO.gpkg?mode=ro', uri=True)
names = json.load(open('names.json'))
OWN = set(k.replace('PDO-FR-', '') for k in json.load(open('geo.json'))['apps'])
def geom(blob):
    env = (blob[3] >> 1) & 7
    return wkb.loads(bytes(blob[8 + {0:0,1:32,2:48,3:48,4:64}[env]:]))
ids, gs = [], []
for pid, b in c.execute("select PDOid, Shape from EU_PDO where PDOid like 'PDO-FR-%'"):
    ids.append(pid.replace('PDO-FR-', '')); gs.append(geom(b).simplify(150).buffer(0))
nm = lambda s: names['PDO-FR-' + s][0]
tree = STRtree(gs); N = len(ids)
par = list(range(N))
def find(x):
    while par[x] != x: par[x] = par[par[x]]; x = par[x]
    return x
inter = {}
for i, g in enumerate(gs):
    for j in tree.query(g):
        j = int(j)
        if j <= i: continue
        a = gs[j].intersection(g).area; inter[(i, j)] = a
        if a / (g.area + gs[j].area - a) >= 0.85: par[find(i)] = find(j)
groups = {}
for i in range(N): groups.setdefault(find(i), []).append(i)
BAD = re.compile(r"mousseux|cr[ée]mant|ros[ée]|passe|aligot|sup[ée]rieur|cabernet|clairet|villages|primeur|nouveau", re.I)
rep = {}
for g in groups.values():
    r = sorted(g, key=lambda i: (ids[i] not in OWN, bool(BAD.search(nm(ids[i]))), len(nm(ids[i]))))[0]
    for i in g: rep[i] = r
reps = sorted(set(rep.values()))
A, T = {}, {}
for g in groups.values():
    if len(g) > 1: T[ids[rep[g[0]]]] = [ids[i] for i in g if i != rep[i]]
for i in reps:
    anc = []
    for j in reps:
        if j == i or gs[j].area < gs[i].area * 1.15: continue
        a = inter.get((min(i, j), max(i, j)), 0)
        if a >= 0.8 * gs[i].area: anc.append(j)
    anc.sort(key=lambda j: gs[j].area)
    if anc: A[ids[i]] = [ids[j] for j in anc]
K = {}
for v in A.values():
    for a in v: K[a] = K.get(a, 0) + 1
print('reps', len(reps), 'twins hidden', N - len(reps), 'children', len(A), 'containers', len(K), 'top', len(reps) - len(A))
for k, n in sorted(K.items(), key=lambda x: -x[1])[:16]: print(n, nm(k), '| same area:', [nm(t) for t in T.get(k, [])], '| in:', [nm(a) for a in A.get(k, [])])
for s in ['A0144', 'A0193', 'A0500', 'A0650', 'A0819', 'A0685', 'A0993', 'A0718']: print(nm(s), '<-', [nm(a) for a in A.get(s, [])], 'twins', [nm(t) for t in T.get(s, [])])
out = json.dumps({'v': 1, 'a': A, 't': T}, separators=(',', ':'))
open('hier.json', 'w').write(out); print(len(out))
