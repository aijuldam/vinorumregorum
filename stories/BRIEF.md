# Story brief (for whoever fills in stories.csv)

One row per wine place. Fill in the empty columns for rows with status `todo`. Leave `id`, `country`, `appellation`, `lies_within`, `same_area_as` untouched. Rows marked `example` show the standard; rows marked `done` are already written.

## What to write

- **history_en / history_fr**: 2 to 4 sentences, 60 to 90 words. A real story about the place: a person, an event, a dispute, a legend. Not the year it became an appellation, unless that is the story.
- **pairings_en / pairings_fr**: one line of specific dishes, taken from a named source. If the source separates red and white, keep that; if not, do not guess.
- **sources**: every source used, as `Name | URL`, separated by ` ; `.
- **notes**: anything uncertain, or where two sources disagree.
- Set **status** to `draft` when a row is filled in.

## Rules

1. No source, no fact. Every date, name and claim must be on a page listed in `sources`.
2. Allowed sources: the official appellation or regional wine body, the national quality institute (INAO in France, and its equivalents), government sites, Hachette Vins, university or museum pages, established reference works and serious press.
3. Not allowed: wine shops, merchants, auction houses, estate marketing pages, Wikipedia, travel blogs, AI summaries.
4. A legend is welcome if it is labelled as a legend. If the record contradicts it, say so (see the Sauternes and Champagne examples).
5. If two good sources disagree on a date, use the more official one and put the other in `notes`.
6. If nothing reliable and interesting can be found, leave the history empty and write `nothing found` in `notes`. A thin true line beats a rich invented one.
7. Write the French yourself; do not machine-translate names of dishes, people or places that have an established French form.
8. Do not copy sentences from the source. Rewrite in your own words.
