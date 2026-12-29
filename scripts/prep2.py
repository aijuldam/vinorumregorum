import json, sqlite3, sys
from shapely import wkb
exec(open('prep.py').read().split("apps = {}")[0].split("NEED = ")[0])  # imports only
from shapely.geometry import MultiPolygon, Polygon
c = sqlite3.connect('file:/home/claude/eu_pdo/EU_PDO.gpkg?mode=ro', uri=True)
names = json.load(open('names.json'))
gi = {x['fileNumber']: x for x in json.load(open('gi.json')) if x.get('productType') == 'WINE' and x.get('fileNumber')}
old = json.load(open('geo.json'))
def geom(blob):
    flags = blob[3]; env = (flags >> 1) & 7
    return wkb.loads(bytes(blob[8 + {0:0,1:32,2:48,3:48,4:64}[env]:]))
Y0 = 5500.0
def polys(g):
    if g.is_empty: return []
    if isinstance(g, Polygon): return [g]
    if isinstance(g, MultiPolygon): return list(g.geoms)
    return [p for x in getattr(g, 'geoms', []) for p in polys(x)]
def path(g, minarea, prec):
    out = []
    f = lambda v: ('%.*f' % (prec, v)).rstrip('0').rstrip('.') if prec and v % 1 else '%d' % round(v)
    for p in polys(g):
        if p.area < minarea: continue
        ring = p.exterior
        pts = [(round(x / 1000, prec), round(Y0 - y / 1000, prec)) for x, y in ring.coords]
        ded = [pts[0]]
        for q in pts[1:]:
            if q != ded[-1]: ded.append(q)
        if len(ded) < 4: continue
        s = 'M' + f(ded[0][0]) + ' ' + f(ded[0][1]) + 'l'; prev = ded[0]; seg = []
        for q in ded[1:-1]:
            seg.append(f(round(q[0]-prev[0], prec)) + ' ' + f(round(q[1]-prev[1], prec))); prev = q
        out.append(s + ' '.join(seg) + 'z')
    return ''.join(out)
others = []
for pid, blob in c.execute("select PDOid, Shape from EU_PDO where PDOid like 'PDO-FR-%'"):
    if pid in old['apps']: continue
    g = geom(blob); a = g.area / 1e6
    tol, prec = (400, 1) if a < 120 else ((1000, 0) if a < 1500 else ((2500, 0) if a < 12000 else (5000, 0)))
    s = g.simplify(tol, preserve_topology=True).buffer(0)
    d = path(s, (tol * 2.5) ** 2, prec)
    if not d: d = path(g.simplify(tol / 3).buffer(0), 0, 1)
    big = max(polys(s) or polys(g), key=lambda p: p.area); rp = big.representative_point()
    x0, y0, x1, y1 = g.bounds
    others.append([pid.replace('PDO-FR-', ''), names[pid][0], d, round(rp.x/1000), round(Y0-rp.y/1000), round(a), (gi[pid].get('euProtectionDate') or '')])
others.sort(key=lambda o: -o[5])
print(len(others), sum(len(o[2]) for o in others), file=sys.stderr)
json.dump({'v': 1, 'cc': 'FR', 'o': others}, open('others.json', 'w'), ensure_ascii=False, separators=(',', ':'))
