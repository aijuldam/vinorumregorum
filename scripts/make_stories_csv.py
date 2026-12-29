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
EX = {
 'A1359': dict(
  history_en="Dom Pierre Pérignon (1638–1715), a Benedictine monk, ran the cellars of the Abbey of Hautvillers for 47 years. Legend makes him the inventor of sparkling champagne; in fact he saw bubbles as a fault and worked to get rid of them. His real achievement was to perfect the region's wines, above all by blending grapes from different vineyards, and they were sold under his own name. The inventor story was spread in the 1820s by Dom Grossard, a later monk of the same abbey.",
  history_fr="Dom Pierre Pérignon (1638-1715), moine bénédictin, a dirigé pendant 47 ans les caves de l'abbaye d'Hautvillers. La légende en fait l'inventeur du champagne mousseux ; en réalité, il tenait les bulles pour un défaut et cherchait à les éliminer. Son vrai mérite est d'avoir perfectionné les vins de la région, surtout par l'assemblage de raisins de vignobles différents, au point qu'on les vendait sous son nom. Le récit de l'« invention » a été répandu dans les années 1820 par Dom Grossard, un moine de la même abbaye.",
  pairings_en="", pairings_fr="",
  sources="GuildSomm (Tom Stevenson) | https://www.guildsomm.com/public_content/features/articles/b/tom_stevenson/posts/dom-perignon ; The Conversation | https://theconversation.com/champagne-is-deeply-french-but-the-english-invented-the-bubbles-208569 ; National Geographic | https://www.nationalgeographic.com/history/history-magazine/article/origin-champagne-france-bubbles ; World History Encyclopedia | https://www.worldhistory.org/article/1913/the-history-of-champagne",
  notes="EXAMPLE. History done; pairings still to add from a named source."),
 'A0993': dict(
  history_en="The town is named after Émilion, a monk born in the early 8th century who lived as a hermit in a cave here and died in 767. In 1199 John Lackland, king of England, granted the town its liberties and founded the Jurade, a council that judged the wine and branded the barrels it approved; abolished at the Revolution, it was revived in 1948. In 1884 the growers founded France's first winegrowers' union.",
  history_fr="La ville doit son nom à Émilion, moine né au début du VIIIe siècle, qui vécut en ermite dans une grotte et mourut en 767. En 1199, Jean sans Terre, roi d'Angleterre, accorde à la ville ses franchises et fonde la Jurade, conseil qui jugeait les vins et marquait au fer les barriques approuvées ; dissoute à la Révolution, elle renaît en 1948. En 1884, les vignerons créent le premier syndicat viticole de France.",
  pairings_en="Red meat, pheasant with grapes, squab and other feathered game.",
  pairings_fr="Viande rouge, faisan aux raisins, pigeonneau et autres gibiers à plume.",
  sources="Conseil des Vins de Saint-Émilion | https://vins-saint-emilion.com/en/unesco-heritage/the-history-of-saint-emilion-winegrowing/ ; Hachette Vins | https://hachette-vins.com/tout-sur-le-vin/appellations-vins/50/saint-emilion-grand-cru",
  notes="EXAMPLE. Complete."),
 'A0819': dict(
  history_en="A fable told to every visitor says a Lur Saluces of Yquem came back late from a bear hunt in Russia in the mid-19th century, found his grapes rotten, had them picked anyway, and so discovered Sauternes. The family's own archives say it is false. Late picking here is far older: it is recorded at Barsac on 10 October 1657, and in 1666 François de Sauvage of Yquem defended it as the way to make good wine. By 1784 Thomas Jefferson ranked Yquem above every other wine of the region.",
  history_fr="Une fable que l'on raconte à chaque visiteur veut qu'un Lur Saluces d'Yquem, rentré trop tard d'une chasse à l'ours en Russie au milieu du XIXe siècle, ait trouvé ses raisins pourris, les ait fait cueillir malgré tout et ait ainsi découvert le sauternes. Les archives de la famille la démentent. La vendange tardive est bien plus ancienne : elle est attestée à Barsac le 10 octobre 1657 et, en 1666, François de Sauvage d'Yquem la défend comme le moyen de faire du bon vin. En 1784, Thomas Jefferson place Yquem au-dessus de tous les vins de la région.",
  pairings_en="Foie gras, roast chicken, white meat or fine fish in a cream sauce, duck with peaches, Roquefort, and fruit desserts such as pineapple tart.",
  pairings_fr="Foie gras, poulet rôti, viande blanche ou poisson fin à la crème, canard aux pêches, roquefort, desserts aux fruits comme la tarte à l'ananas.",
  sources="Académie Internationale du Vin (Ph. de Lur Saluces) | https://academievin.org/wp-content/uploads/2025/12/presentation-pls_aiv_decembre-2025-version-pls..pdf ; Hachette Vins | https://hachette-vins.com/tout-sur-le-vin/appellations-vins/18/sauternes",
  notes="EXAMPLE. Complete. Shows how to handle a legend: tell it, then say what the record shows."),
}
DONE = ['A0685','A1021','A1017','A0589','A0650','A0718','A0198','A0500','A0193','A0168','A0144']
COLS = ['id','country','appellation','lies_within','same_area_as','status','history_en','history_fr','pairings_en','pairings_fr','sources','notes']
rows = []
for pid, v in names.items():
    _, cc, s = pid.split('-', 2)
    if cc == 'FR' and s in twin: continue
    r = dict.fromkeys(COLS, ''); r.update(id=pid, country=cc, appellation=v[0], status='todo')
    if cc == 'FR':
        r['lies_within'] = ' > '.join(nm('FR', p) for p in reversed([p for p in A.get(s, []) if kc.get(p, 0) >= 5]))
        r['same_area_as'] = ', '.join(nm('FR', t) for t in T.get(s, []))
        if s in EX: r.update(EX[s]); r['status'] = 'example'
        elif s in DONE: r['status'] = 'done'; r['notes'] = 'Already written and live on the map prototype; skip.'
    rows.append(r)
order = {'example': 0, 'done': 1, 'todo': 2}
rows.sort(key=lambda r: (order[r['status']], r['country'] != 'FR', r['country'], r['appellation'].lower()))
with open('stories/stories.csv', 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=COLS); w.writeheader(); w.writerows(rows)
from collections import Counter
print(len(rows), Counter(r['status'] for r in rows), sorted(Counter(r['country'] for r in rows).items()))
