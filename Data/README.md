# Data

| Folder | Contents |
|---|---|
| `raw/` | Unmodified files from [openfootball/worldcup.json](https://github.com/openfootball/worldcup.json/tree/master/2026) (CC0 1.0, public domain). |
| `processed/` | CSVs written by `Scripts/process_data.py`. |
| `reference/` | Scores and records copied by hand from third-party pages, used only for cross-checks. |

## Columns
- `all_104_results.csv`: scores after 90 or 120 minutes; `team1_pens` and `team2_pens` are shoot-out scores, kept separate. `row` is not the FIFA match number.
- `team_standings.csv`: `Pts` = 3 per win and 1 per draw in every match (a comparison measure in knockouts); shoot-out matches are draws; `WP` = win %; `CS` = clean sheets.
- `top_scorers.csv`, `assist_leaders.csv`: assist values come from the source named in each row. Goals and appearances come from the match data.

## Reference sources
- `footgoal_results.txt`: <https://footgoal.pro/world-cup-2026-fixtures-and-dates/>
- `wikipedia_group_records.txt`, `wikipedia_team_totals.txt`: <https://en.wikipedia.org/wiki/2026_FIFA_World_Cup>
- `worldcupranking_knockout.txt`: <https://worldcupranking.com/blog/world-cup-2026-bracket/>
