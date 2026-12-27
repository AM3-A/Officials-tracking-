# Notes for Claude Code
- Test: `python -m unittest discover -s tests`. Quick live trial, writes nothing: `python scripts/update.py --only gambia-the,libya`.
- Rebuild without reading the CIA site: `python scripts/update.py --rebuild --wikidata-minutes 0`.
- CIA World Leaders is the single source for names and posts. Do not add others without asking the owner.
- Respect cia.gov/robots.txt: HTML pages only (`.json` files are disallowed) and 10 seconds between pages. If the site
  refuses access, stop and tell the owner. Do not disguise the user agent or route around the block.
- Never overwrite `data/arabic_names.csv`: it holds the owner's corrections.
- The live CIA and Wikidata requests were not run when this was built. Check the first workflow run closely: the page
  parser in `scripts/cia.py` expects h3 sections, h4 posts and a paragraph with the name.
