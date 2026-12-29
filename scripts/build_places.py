"""Build data/places.json (every place, coarse outline, nesting, name index)
and data/detail_<cc>.json (fine outlines, one file per country).
Needs EU_PDO.gpkg, gi.json (EU register list) and ne50.geojson (Natural Earth 1:50m countries).
  python3 scripts/build_places.py /path/to/EU_PDO.gpkg /path/to/gi.json /path/to/ne50.geojson"""
import json, sqlite3, sys, re, unicodedata
from shapely import wkb
from shapely.geometry import MultiPolygon, Polygon, shape, box
from shapely.ops import unary_union, transform
from shapely.strtree import STRtree
import pyproj
GPKG, GI, NE = sys.argv[1:4]
names = json.load(open('data/names.json'))
gi = {x['fileNumber']: x for x in json.load(open(GI)) if x.get('fileNumber')}
Y0 = 5500.0
def geom(blob):
    env = (blob[3] >> 1) & 7
    return wkb.loads(bytes(blob[8 + {0:0,1:32,2:48,3:48,4:64}[env]:]))
def polys(g):
    if g.is_empty: return []
    if isinstance(g, Polygon): return [g]
    if isinstance(g, MultiPolygon): return list(g.geoms)
    return [p for x in getattr(g, 'geoms', []) for p in polys(x)]
def fmt(v, prec):
    s = '%.*f' % (prec, v)
    return s.rstrip('0').rstrip('.') if '.' in s else s
def path(g, minarea, prec, holes=False):
    out = []
    for p in polys(g):
        if p.area < minarea: continue
        rings = [p.exterior] + ([r for r in p.interiors if Polygon(r).area >= minarea * 4] if holes else [])
        for ring in rings:
            pts = [(round(x / 1000, prec), round(Y0 - y / 1000, prec)) for x, y in ring.coords]
            ded = [pts[0]]
            for q in pts[1:]:
                if q != ded[-1]: ded.append(q)
            if len(ded) < 4: continue
            s = 'M' + fmt(ded[0][0], prec) + ' ' + fmt(ded[0][1], prec) + 'l'; prev = ded[0]; seg = []
            for q in ded[1:-1]:
                seg.append(fmt(round(q[0] - prev[0], prec), prec) + ' ' + fmt(round(q[1] - prev[1], prec), prec)); prev = q
            out.append(s + ' '.join(seg) + 'z')
    return ''.join(out)
def norm(s):
    s = unicodedata.normalize('NFD', s.lower())
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    return re.sub(r'[^a-z0-9]+', ' ', s).strip()
c = sqlite3.connect('file:%s?mode=ro' % GPKG, uri=True)
ids, gs, full = [], [], []
for pid, blob in c.execute("select PDOid, Shape from EU_PDO"):
    if pid not in names: continue
    g = geom(blob)
    ids.append(pid[4:]); full.append(g); gs.append(g.simplify(150).buffer(0))
N = len(ids); print('outlines', N, file=sys.stderr)
nm = lambda i: names['PDO-' + ids[i]][0]
# nesting and twins
tree = STRtree(gs); par = list(range(N)); inter = {}
def find(x):
    while par[x] != x: par[x] = par[par[x]]; x = par[x]
    return x
for i, g in enumerate(gs):
    for j in tree.query(g):
        j = int(j)
        if j <= i: continue
        a = gs[j].intersection(g).area; inter[(i, j)] = a
        if a and a / (g.area + gs[j].area - a) >= 0.85: par[find(i)] = find(j)
groups = {}
for i in range(N): groups.setdefault(find(i), []).append(i)
BAD = re.compile(r"mousseux|cr[ée]mant|ros[ée]|passe|aligot|sup[ée]rieur|superiore|cabernet|clairet|villages|primeur|nouveau|spumante|riserva|passito|sekt", re.I)
rep = {}
for g in groups.values():
    r = sorted(g, key=lambda i: (bool(BAD.search(nm(i))), len(nm(i)), nm(i)))[0]
    for i in g: rep[i] = r
reps = sorted(set(rep.values())); A, T = {}, {}
for g in groups.values():
    if len(g) > 1: T[ids[rep[g[0]]]] = [ids[i] for i in g if i != rep[i]]
nb = {}
for (i, j), a in inter.items():
    if a: nb.setdefault(i, []).append(j); nb.setdefault(j, []).append(i)
for i in reps:
    anc = [j for j in nb.get(i, []) if rep[j] == j and gs[j].area >= gs[i].area * 1.15 and inter[(min(i, j), max(i, j))] >= 0.8 * gs[i].area]
    anc.sort(key=lambda j: gs[j].area)
    if anc: A[ids[i]] = [ids[j] for j in anc]
# outlines
P, DET, IDX = [], {}, {}
for i in range(N):
    g = full[i]; a = g.area / 1e6; cc = ids[i].split('-')[0]
    tol, prec = (400, 1) if a < 120 else ((1000, 0) if a < 1500 else ((2500, 0) if a < 12000 else (5000, 0)))
    s = g.simplify(tol, preserve_topology=True).buffer(0)
    d = path(s, (tol * 2.5) ** 2, prec) or path(g.simplify(tol / 3).buffer(0), 0, 1)
    tol2, prec2 = (40, 2) if a < 150 else ((90, 2) if a < 1500 else ((200, 1) if a < 12000 else (400, 1)))
    s2 = g.simplify(tol2, preserve_topology=True).buffer(0)
    d2 = path(s2, (tol2 * 3) ** 2, prec2, holes=True) or d
    big = max(polys(s) or polys(g), key=lambda p: p.area); rp = big.representative_point()
    x0, y0, x1, y1 = g.bounds
    since = (gi.get('PDO-' + ids[i], {}).get('euProtectionDate') or '')[:10]
    P.append([ids[i], nm(i), d, round(rp.x / 1000), round(Y0 - rp.y / 1000), round(a), since, [round(x0 / 1000), round(Y0 - y1 / 1000), round(x1 / 1000), round(Y0 - y0 / 1000)]])
    DET.setdefault(cc, {})[ids[i]] = d2
    for n in names['PDO-' + ids[i]]:
        k = norm(n)
        if k and (k not in IDX.setdefault(cc, {}) or rep[i] == i): IDX[cc][k] = ids[i]
order = sorted(range(N), key=lambda i: -P[i][5]); P = [P[i] for i in order]
# land
tr = pyproj.Transformer.from_crs(4326, 3035, always_xy=True).transform
clip = box(-25, 27, 45, 72); land = []
for f in json.load(open(NE))['features']:
    g = shape(f['geometry']).buffer(0).intersection(clip)
    if not g.is_empty: land.append(transform(tr, g))
land = unary_union(land).simplify(3000).buffer(0)
xs = [p[7] for p in P]; view = [min(b[0] for b in xs), min(b[1] for b in xs), max(b[2] for b in xs), max(b[3] for b in xs)]
# Containers that are named after a grape, a colour, a wine style or a "Villages" tier are not regions:
# they are dropped from "lies within" so that only place names remain (decision of 29 Dec 2026).
NOT_REGION = {'FR-A0150', 'FR-A0401', 'FR-A0664', 'FR-A0493', 'IT-A0516', 'IT-A0540', 'IT-A1398', 'IT-A0478',
              'IT-A1046', 'IT-A0427', 'IT-A1068', 'IT-A1111'}
A = {k: [x for x in v if x not in NOT_REGION] for k, v in A.items()}
A = {k: v for k, v in A.items() if v}
out = {'v': 2, 'asof': '2021-11', 'checked': '2026-12-29', 'view': view, 'land': path(land, 4e7, 0), 'p': P, 'a': A, 't': T, 'idx': IDX}
json.dump(out, open('data/places.json', 'w'), ensure_ascii=False, separators=(',', ':'))
for cc, d in DET.items():
    json.dump(d, open('data/detail_%s.json' % re.sub(r'[^a-z]', '', cc.lower()), 'w'), ensure_ascii=False, separators=(',', ':'))
print('places', len(P), 'reps', len(reps), 'children', len(A), 'twin groups', len(T), file=sys.stderr)
