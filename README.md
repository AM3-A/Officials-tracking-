# Government officials directory

A searchable page and Excel file of heads of state, ministers, central bank governors and ambassadors
for 199 governments. It updates itself every day at about 05:23 Riyadh time.

- **Source:** CIA World Leaders public pages, and nothing else.
- **Arabic names:** your corrections, then Wikidata, then automatic spelling (marked `~` on the page, `auto` in Excel).
- **Google:** every person has a search link.

## Set it up

### Option A: with Claude Code (easiest)
1. Create a free account at github.com.
2. Unzip this folder, open it in Claude Code, and paste:

> Publish this folder as a new public GitHub repository called officials-tracker. Set GitHub Pages to deploy from
> GitHub Actions, run the "Daily update" workflow, watch it until it finishes, fix anything that fails, and give me
> the page link.

Claude Code will ask you to sign in to GitHub.

### Option B: by hand
1. On GitHub, create a new **public** repository called `officials-tracker`.
2. Choose **Add file > Upload files** and drag in everything from this folder.
3. Check that `.github/workflows/update.yml` arrived. Mac hides folders that start with a dot: press Cmd+Shift+. to show them.
   If it is missing, use **Add file > Create new file**, name it `.github/workflows/update.yml` and paste the content.
4. **Settings > Pages > Source:** choose **GitHub Actions**.
5. **Actions > Daily update > Run workflow.**

The first run takes one to two hours: the CIA site asks automated readers to wait 10 seconds between pages, and
each Arabic name is looked up once. Later runs take about 35 to 45 minutes. Your page is then at
`https://YOUR-USERNAME.github.io/officials-tracker/`.

## Correct an Arabic name
Edit `data/arabic_names.csv` and add a line. The correction always wins from the next update.

    country,name,name_ar
    "Gambia, The",Seedy Keita,سيدي كيتا

Write the country and name as they appear on the page. Leave the country empty to apply it everywhere.

## Know the limits
- The directory is as current as the CIA. A red date means that country has not been updated for over 180 days: verify first.
- The CIA lists foreign governments only, so the United States is missing. Palestine is not listed either.
- If the CIA page for one country fails, yesterday's rows stay. If many fail, or the site refuses access, the update stops,
  the old data stays, and GitHub emails you.

## Files
| Path | What it is |
|---|---|
| `scripts/update.py` | The daily job |
| `scripts/cia.py` | Reads the CIA pages |
| `scripts/arabic.py` | Arabic names |
| `scripts/excel.py` | Builds the Excel file |
| `site/index.html` | The web page |
| `data/officials.json` | Latest data (created by the first run) |
| `data/changes.csv` | Every change noticed, with its date |
