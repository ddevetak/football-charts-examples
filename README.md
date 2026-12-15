# Football Charts examples

Runnable examples for the [Football Charts](https://www.football-charts.com) API: results, half-time scores and goal minutes for 98 football leagues, including lower divisions and women's leagues.

**FC Friday** · [Premier League weekend file](weekend/) · [Download 19–21 December 2026](https://raw.githubusercontent.com/ddevetak/football-charts-examples/main/weekend/FC-weekend-19-21-Dec-2026.zip)

Ten fixtures, five-game form and 1,089 training examples. No account needed.

| Folder | Example |
|---|---|
| [Goals or xG?](goals-vs-xg/) | Check 4,102 predictions. Adding expected goals fixed 127 picks and cost 127 others. |
| [FC Friday](weekend/) | Refit a simple model with the latest Premier League results and see how one match changed two forecasts. |
| [Football odds](football-odds/) | Match API-Football fixtures to historical closing odds with Python |
| [Backtest notebook](football-odds/football-odds-look-ahead-bias-in-backtests.ipynb) | Check for look-ahead bias in 1,908 bookmaker records |
| [`penaltyblog/`](penaltyblog/) | Dixon-Coles on Germany's 3. Liga with [penaltyblog](https://github.com/martineastwood/penaltyblog), walk-forward evaluation (RPS vs baseline) |
| [`r/`](r/) | Half-time/full-time heatmap in R (jsonlite + ggplot2), [tutorial](https://www.football-charts.com/insights/ht-ft-heatmap-r) |

Try the current and previous seasons with the [free API](https://www.football-charts.com/developers). Keyless JSON allows 25 requests per day. A free key includes CSV and 200 requests per day. Older seasons and market-average closing odds require a paid key. The odds notebook runs on a separate free sample.

Code: MIT licence. Data: attribution required, "Data by football-charts.com".
