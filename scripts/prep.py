import json, sqlite3, struct, sys, unicodedata, re
from shapely import wkb
from shapely.geometry import shape, box, MultiPolygon, Polygon
from shapely.ops import transform, unary_union
from pyproj import Transformer

NEED = sys.argv[1].split(',')
c = sqlite3.connect('file:/home/claude/eu_pdo/EU_PDO.gpkg?mode=ro', uri=True)
names = json.load(open('names.json'))
gi = {x['fileNumber']: x for x in json.load(open('gi.json')) if x.get('productType') == 'WINE' and x.get('fileNumber')}

def geom(blob):
    flags = blob[3]; env = (flags >> 1) & 7
    off = 8 + {0: 0, 1: 32, 2: 48, 3: 48, 4: 64}[env]
    return wkb.loads(bytes(blob[off:]))

Y0 = 5500.0
def polys(g):
    if g.is_empty: return []
    if isinstance(g, Polygon): return [g]
    if isinstance(g, MultiPolygon): return list(g.geoms)
    return [p for x in getattr(g, 'geoms', []) for p in polys(x)]
def path(g, minarea=0.0):
    out = []
    for p in polys(g):
        if p.area < minarea: continue
        for ring in [p.exterior] + list(p.interiors):
            pts = [(round(x / 1000, 1), round(Y0 - y / 1000, 1)) for x, y in ring.coords]
            ded = [pts[0]]
            for q in pts[1:]:
                if q != ded[-1]: ded.append(q)
            if len(ded) < 4: continue
            f = lambda v: ('%.1f' % v).rstrip('0').rstrip('.') if v % 1 else '%d' % v
            s = 'M' + f(ded[0][0]) + ' ' + f(ded[0][1]) + 'l'
            prev = ded[0]; seg = []
            for q in ded[1:-1]:
                seg.append(f(round(q[0] - prev[0], 1)) + ' ' + f(round(q[1] - prev[1], 1))); prev = q
            out.append(s + ' '.join(seg) + 'z')
    return ''.join(out)
def bb(g):
    x0, y0, x1, y1 = g.bounds
    return [round(x0 / 1000, 1), round(Y0 - y1 / 1000, 1), round(x1 / 1000, 1), round(Y0 - y0 / 1000, 1)]

apps = {}
for pid, blob in c.execute('select PDOid, Shape from EU_PDO where PDOid in (%s)' % ','.join('?' * len(NEED)), NEED):
    g = geom(blob)
    tol = 150 if g.area < 4e8 else (400 if g.area < 5e9 else 1200)
    s = g.simplify(tol, preserve_topology=True).buffer(0)
    big = max(polys(s), key=lambda p: p.area)
    rp = big.representative_point()
    apps[pid] = {'n': names[pid][0], 'd': path(s, minarea=(tol * 1.5) ** 2), 'b': bb(g), 'c': [round(rp.x / 1000, 1), round(Y0 - rp.y / 1000, 1)],
                 'since': gi[pid].get('euProtectionDate'), 'km2': round(g.area / 1e6)}
    print(pid, names[pid][0], 'km2', round(g.area / 1e6), 'tol', tol, 'bytes', len(apps[pid]['d']), file=sys.stderr)

# quiet layer: all French appellations dissolved, coarse
fr = [geom(b) for (b,) in c.execute("select Shape from EU_PDO where PDOid like 'PDO-FR-%'")]
u = unary_union([g.simplify(1500).buffer(0) for g in fr]).buffer(2500).buffer(-2500).simplify(2500)
quiet = path(u, minarea=4e7)
print('quiet bytes', len(quiet), file=sys.stderr)

# land
tr = Transformer.from_crs(4326, 3035, always_xy=True).transform
ne = json.load(open('ne50.geojson'))
clip = box(-12, 34.5, 27, 57)
land = []
for f in ne['features']:
    g = shape(f['geometry']).buffer(0).intersection(clip)
    if g.is_empty: continue
    land.append(transform(tr, g))
borders = unary_union([g.simplify(5000).buffer(0) for g in land])
landpath = path(borders.simplify(3000), minarea=3e8)
# country lines: each country separately (coarse) so borders show
cpath = ''.join(path(g.simplify(9000), minarea=4e9) for g in land)
print('land bytes', len(landpath), 'countries bytes', len(cpath), file=sys.stderr)
view = bb(transform(tr, box(-6, 41, 10.5, 51.6)))

def norm(s):
    s = unicodedata.normalize('NFD', s.lower()); s = ''.join(ch for ch in s if unicodedata.category(ch) != 'Mn')
    return re.sub(r'[^a-z0-9]+', ' ', s).strip()
idx = {}
for pid, ns in names.items():
    if pid.startswith('PDO-FR-'):
        for n in ns: idx.setdefault(norm(n), pid)
json.dump({'v': 1, 'asof': '2021-11', 'checked': '2026-12-29', 'view': view, 'land': cpath, 'quiet': quiet, 'apps': apps, 'idx': {'FR': idx}}, open('geo.json', 'w'), ensure_ascii=False, separators=(',', ':'))
