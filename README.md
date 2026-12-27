# Government officials directory

A searchable page and Excel file of heads of state, ministers, central bank governors and ambassadors
for 199 governments. It updates itself every day at about 05:23 Riyadh time.

- **Main source:** CIA World Leaders public pages.
- **Newer names:** Wikipedia's lists of current leaders and of foreign, finance, defence and interior ministers (CC BY-SA 4.0),
  the World Bank's list of governors (finance ministers and central banks), and Wikidata (other ministers).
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

## Which name wins
The CIA name stays unless another source is demonstrably newer:

1. The person took office after the CIA last updated that country, or
2. the World Bank's dated list, published after the CIA's update, names someone else, or
3. Wikipedia's protected leaders page names someone else and gives no start date.

If Wikipedia and the World Bank disagree, the World Bank wins unless Wikipedia's person started less than 60 days before
the list. A new minister on Wikipedia or Wikidata must still be there on the next day's reading before it counts, because
anyone can edit those sites. Every replaced name shows its source, its start date and the name the CIA still has.

| On the page | Meaning |
|---|---|
| Tick | A second source has the same person |
| Updated / Added from ... | A newer name, or a post the CIA does not list |
| Likely outdated | The leader changed after the CIA's update and nobody confirms this minister |
| Sources disagree | Another source has a different name but no proof of being newer |

## Know the limits
- The directory is as current as the CIA. A red date means that country has not been updated for over 180 days: verify first.
- The CIA does not list the United States or Palestine. They show leaders and main ministers only, from the other sources.
- Ministers outside foreign, finance, defence and interior depend on Wikidata, which is patchy. Many still come from the CIA alone.
- If the CIA page for one country fails, yesterday's rows stay. If many fail, or the site refuses access, the update stops,
  the old data stays, and GitHub emails you.

## Files
| Path | What it is |
|---|---|
| `scripts/update.py` | The daily job |
| `scripts/cia.py` | Reads the CIA pages |
| `scripts/sources.py` | Reads Wikipedia, the World Bank and Wikidata |
| `scripts/merge.py` | Decides which name is the newest |
| `scripts/arabic.py` | Arabic names |
| `scripts/excel.py` | Builds the Excel file |
| `site/index.html` | The web page |
| `data/officials.json` | Latest data (created by the first run) |
| `data/cia.json` | What the CIA pages said, before merging |
| `data/sources.json` | What the other sources said, and how each reading went |
| `data/changes.csv` | Every change noticed, with its date |
