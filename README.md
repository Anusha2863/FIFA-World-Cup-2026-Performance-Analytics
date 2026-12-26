# FIFA World Cup 2026: Football Performance Analytics

An independent football analytics project by **Chukka Anusha**, covering all 104 matches of the 2026 FIFA World Cup in a six-page dashboard report.

> This project is not affiliated with, endorsed by or audited by FIFA.

**Reports:** [Main report (6 pages)](Reports/FIFA_World_Cup.pdf) · [Methodology and match results (3 pages)](Reports/FIFA_World_Cup_2026_Supplement.pdf)

![Tournament overview](Dashboard/screenshots/02_overview.png)

## Objectives
- Compare team performance: results, goals, defence and group standings.
- Analyse player scoring, assists and appearances.
- Examine how matches were decided and when goals were scored.
- Trace the tournament from 48 teams to one champion.

## Key findings
- **Spain** won, beating Argentina 1–0 after extra time, and conceded one goal in eight matches.
- **308 goals in 104 matches** (2.96 per match). Group matches averaged 2.99, knockouts 2.91.
- **England and France** scored the most (20 each); they finished third and fourth.
- **Kylian Mbappé** scored 10 goals; **Michael Olise** led with 7 assists.
- **81 goals (26%)** came from the 76th minute to the end of second-half stoppage time.
- Europe had 16 of the 48 teams and 13 of the last 32.

## Tools
Python 3.12, HTML/CSS/SVG, Playwright (Chromium) for PDF export, pypdf and pypdfium2 for checks, pandas and Jupyter for exploration, [flag-icons](https://github.com/lipis/flag-icons) (MIT) for flags. The stadium illustration is original vector art. Fonts: Inter and Anton.

## Data
| Data | Source |
|---|---|
| Results, scorers, line-ups, attendance | [openfootball/worldcup.json](https://github.com/openfootball/worldcup.json/tree/master/2026) (CC0 1.0) |
| Assists | FIFA key statistics (Olise and top-10 scorers); LiveScore (other players) |
| Group tables, final standings, awards | Wikipedia |
| Cross-checks | FootGoal, World Cup Ranking |

Full links are in the supplement. Column definitions are in [Data/README.md](Data/README.md).

## Method
1. **Clean:** match team names across files, ignore accents when matching player names, label stages and sort by kick-off.
2. **Compute:** team records, goals, clean sheets and player appearances from match events and line-ups. Extra-time wins count as wins; shoot-outs count as draws and their kicks are not goals.
3. **Validate:** data invariants, cross-checks against published lists and text checks on the PDFs.
4. **Present:** render the dashboards from one code base.

## Run it
You need Python 3.12, Node.js, and the Inter and Anton fonts installed (both free on Google Fonts; other fonts will change the layout).

```bash
pip install -r requirements.txt
python -m playwright install chromium
npm install
python Scripts/process_data.py      # writes Data/processed/
python Scripts/build_report.py      # writes build/FIFA_World_Cup.pdf
python Scripts/build_supplement.py  # writes build/FIFA_World_Cup_2026_Supplement.pdf
python Scripts/validate.py          # checks the data and the PDFs in Reports/
jupyter notebook Notebooks/analysis.ipynb   # optional; needs the Jupyter Notebook package
```

The build scripts write to `build/`, so the published PDFs in `Reports/` are never overwritten.

## Repository layout
```
Data/        raw, processed and reference data
Notebooks/   exploratory analysis
Scripts/     data cleaning, statistics, PDF builds, validation
Dashboard/   theme and page screenshots
Reports/     final PDFs
```

## Limitations
- Penalty goals, goal timings, appearances and per-match attendance rest on the openfootball data alone.
- Assists for players on 3 or 4, other than Mbappé and Messi, rest on LiveScore. Another published table also credits Cucurella, Olmo and Dumfries with 3.
- Total tournament assists is unavailable.
- Messi has 8 appearances in the line-ups; a source cited by Wikipedia says 7.
- Reference lists were copied by hand. Agreement between published sources is not an official audit.
- Narrative text and some figures on the dashboards are written into the code, so new data would need manual review.
- Some chart labels are small; zoom in on phones.
- Flags stand in for team crests, and there are no player photographs.
