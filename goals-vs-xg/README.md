# We added xG to 4,102 football predictions. It fixed 127 picks and cost us 127.

When is expected goals (xG) worth adding to a football model? We tested one simple change in England, France, Germany, Italy and Spain, across three completed seasons.

**Both versions got 2,034 results right.** They disagreed on 344 games. Adding past xG fixed 127 mistakes, changed 127 correct picks into misses, and left 90 misses wrong in a different way.

| Season | Fixtures tested | Goals only, correct | Goals + xG, correct | Goals only, log loss | Goals + xG, log loss |
|---|---:|---:|---:|---:|---:|
| 2023/24 | 1,366 | 673 | 673 | 1.02293 | 1.02342 |
| 2024/25 | 1,368 | 684 | 694 | 1.02490 | 1.02135 |
| 2025/26 | 1,368 | 677 | 667 | 1.03401 | 1.03432 |
| **All three** | **4,102** | **2,034** | **2,034** | **1.02728** | **1.02636** |

A pick is the most likely of home win, draw and away win. Log loss also rewards the probability assigned to the actual result. Calling something 90% likely and getting it wrong costs much more than a miss at 51%. Lower is better.

The blend reduced average log loss by just **0.09%**. It helped in seven of the 15 league seasons. The advantage disappeared in the latest season and when we gave more weight to the league-wide prior. This particular test gives little reason to expect an automatic improvement from adding xG.

## What accuracy missed

In 3,758 matches the most likely result stayed the same. Those matches accounted for 75.9% of the small net improvement in log loss. A forecast can give the winning team a higher probability without changing its pick.

[Open the Python notebook](same-picks.ipynb) to separate the games where the pick changed from the games where it stayed the same. No API key or extra Python packages are needed to run the calculations. Use the CSV in this folder or let the notebook fetch the public file.

## Check the results for free

Download this directory and run the following from it with Python 3.9 or later. It uses only the standard library, local files and no account.

```sh
python3 check_picks.py
```

The script rebuilds every scores-only forecast from [the scores](free-scores.csv). It then checks the actual outcomes and scores [both sets of probabilities](paired-forecasts.csv). You can also open the files in a spreadsheet. H, D and A stand for home win, draw and away win.

## Test a league you follow

The model averages each team's last eight league matches for goals scored and conceded. The second version replaces half of each earlier score with that team's xG from the same earlier match. Both versions ignore the current game's goals and xG until all games on that date have been forecast. We restart each season with empty histories. [The method](method.md) gives the exact formula and sensitivity checks.

Start with a full season of results. To run both models, use a file with `date`, `home_team`, `away_team`, `home_goals`, `away_goals`, `home_xg` and `away_xg`. Use YYYY-MM-DD dates, one league season per file and a consistent name for each team. Missing xG pairs fall back to the score for that match.

```sh
python3 goals_or_xg.py free-scores.csv
python3 goals_or_xg.py my-season.csv
```

Already have xG? Use your own data. If you're missing it, [check coverage for your league and season on Football Charts](https://www.football-charts.com/xg-data?ref=goals-xg-example&utm_source=github#coverage). The free results are enough for the baseline. Match-level xG requires a paid plan at FC. The Results CSV includes the columns the script reads.

## Scope and data

Data by [football-charts.com](https://www.football-charts.com). The free file selects the regular-season matches from FC's [October 2026 open release](https://doi.org/10.5281/zenodo.23348754), retaining seven fields under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We verified the free file yields the same scores-only probabilities as FC's 15 December 2026 extract. Two dates differed by one day without changing team histories or results.

The second set of forecasts uses the 15 December FC snapshot. Of 5,256 games, 5,254 had xG for both sides. The underlying match-level xG is separate from the published probabilities. The history may include later corrections. This is a retrospective test of one model, and it makes no claim about future returns.
