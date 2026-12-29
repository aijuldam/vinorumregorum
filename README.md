# vinorumregorum

Map data and place stories for the Vinorum Maximum cellar map.

| Path | What it is |
|---|---|
| `stories/stories.csv` | One row per wine place: history, food pairings, sources. The working file for writing stories. |
| `stories/BRIEF.md` | The rules for writing a story. |
| `stories/stories.json` | The stories the site shows, keyed by short id. Built from reviewed rows. |
| `data/names.json` | Names of the 1,176 EU wine appellations that have an outline, keyed by EU register id. |
| `data/places.json` | Every place in all countries: coarse outline, centre, size, EU protection date, which place lies inside which (`a`), which share the same area (`t`), and a name index (`idx`). |
| `data/detail_<cc>.json` | Fine outlines, one file per country, loaded when a place is opened. |
| `scripts/` | The Python scripts that build the files above. |

## Sources

- Outlines: EU wine PDO outlines file `EU_PDO.gpkg` (CC0, 1,177 outlines, as of November 2021; md5 `b4cb271466d7c8b64448f862973563ee`). Not stored here because of its size (44 MB).
- Names and protection dates: EU register of geographical indications (eAmbrosia), checked 29 December 2026.
- Country shapes: Natural Earth 1:50m.

Outlines follow whole communes, not vineyards. "Lies within" means at least 80% of one outline is covered by a larger one; it is a map relationship, not a legal one.
