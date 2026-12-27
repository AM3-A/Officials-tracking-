# Notes for Claude Code
- Test: `python -m unittest discover -s tests`. Quick live trial, writes nothing: `python scripts/update.py --only gambia-the,libya`.
- Rebuild without reading the CIA site: `python scripts/update.py --rebuild --wikidata-minutes 0`.
- CIA World Leaders is the base. `scripts/merge.py` replaces a name only with evidence that it is newer: keep that rule.
- Started within 12 hours of a full reading, the update reuses the saved CIA pages. Use `--full` to force a new reading.
- `data/sources.json` > `lists` shows how each source was read. A failing source keeps its last good copy for 30 days.
- Respect cia.gov/robots.txt: HTML pages only (`.json` files are disallowed) and 10 seconds between pages. If the site
  refuses access, stop and tell the owner. Do not disguise the user agent or route around the block.
- Never overwrite `data/arabic_names.csv`: it holds the owner's corrections.
- The Wikipedia, World Bank and Wikidata minister readers were tested on copies of the page layouts, not on live requests.
  Check the `SOURCE` and `MERGE` lines in the first run.
