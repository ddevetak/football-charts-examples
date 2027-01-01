# Football Charts examples

Build football prediction models, evaluate forecasts and explore match results with data from [Football Charts](https://www.football-charts.com). The examples below cover Python and R, including lower divisions and women's leagues.

## [Build a football prediction model in Python](prediction-model/)

**The model never picked a draw in 380 Premier League matches. It still expected 94.** See how a team's past scores turn into home, draw and away probabilities. Run the free example on 1,140 historical results, then optionally compare it with past xG and closing odds from private CSVs.

[Run in Colab](https://colab.research.google.com/github/ddevetak/football-charts-examples/blob/main/prediction-model/football-prediction-model.ipynb) · [Read the notebook](prediction-model/football-prediction-model.ipynb) · [Try the classroom exercise](prediction-model/#a-10-minute-classroom-exercise)

## [Compare points with expected points in ChatGPT or Claude](https://github.com/ddevetak/footballcharts-mcp)

Arsenal finished seven points ahead of Manchester City in 2025/26. How big was the gap on expected points? Connect the Football Charts MCP server and ask for both columns. The linked demo shows the result for all 20 clubs, with no Football Charts API key required.

## More examples

| Folder | Example |
|---|---|
| [Goals or xG?](goals-vs-xg/) | Both models got 2,034 of 4,102 picks right. [See what accuracy missed in a Python notebook](goals-vs-xg/same-picks.ipynb). |
| [FC Friday](weekend/) | See how one match changed two forecasts. [Download the 19–21 December 2026 example](https://raw.githubusercontent.com/ddevetak/football-charts-examples/main/weekend/FC-weekend-19-21-Dec-2026.zip). |
| [Football odds](football-odds/) | Match API-Football fixtures to historical closing odds with Python |
| [Backtest notebook](football-odds/football-odds-look-ahead-bias-in-backtests.ipynb) | Check for look-ahead bias in 1,908 bookmaker records |
| [`penaltyblog/`](penaltyblog/) | Dixon-Coles on Germany's 3. Liga with [penaltyblog](https://github.com/martineastwood/penaltyblog), walk-forward evaluation (RPS vs baseline) |
| [`r/`](r/) | Half-time/full-time heatmap in R (jsonlite + ggplot2), [tutorial](https://www.football-charts.com/insights/ht-ft-heatmap-r) |

Try the current and previous seasons with the [free API](https://www.football-charts.com/developers). Keyless JSON allows 25 requests per day per IP. A free key includes CSV. The daily allowance per email is 100 requests until confirmation and 200 afterwards. Older seasons and market-average closing odds require a paid key. The odds notebook runs on a separate free sample.

Code is available under the [MIT licence](LICENSE). Please credit the source as [Data by football-charts.com](https://www.football-charts.com) and check each example’s data licence.
