# FC Friday · Premier League · 19–21 December 2026

[Get the complete example ZIP](https://raw.githubusercontent.com/ddevetak/football-charts-examples/main/weekend/FC-weekend-19-21-Dec-2026.zip) · [View the weekend CSV](weekend.csv)

Ten upcoming matches and 1,089 past examples. You can run this exercise locally without an account. The files use FC results through Monday 14 December and the fixture list checked on 15 December. Check for schedule changes before using them.

## What changed on Monday?

Hull beat Tottenham 2–0. In the last five league matches Hull now have 13 points, ten goals scored and three conceded. Both teams have five days between league matches. The Sunday snapshot still showed gaps of 14 days for Hull and 13 for Tottenham because Monday's game had yet to be played.

When we added that result and reran the example, the estimate for a Manchester City win at home to Hull moved from 43.9% to 31.8%. This model only sees recent league form and days between league games. It cannot tell a title contender from a newly promoted team with the same recent numbers. Try adding a longer measure of team strength and test it on an earlier season.

## Choose a starting point

- **Spreadsheet.** Open [weekend.csv](weekend.csv) and compare the home and away teams in each row. The file also works with a model of your own.
- **Python.** Run `python3 example.py` with scikit-learn installed. It reads [train.csv](train.csv) and [weekend.csv](weekend.csv) from the same directory. It needs no API key. It fits a simple example model, separate from FC's published probabilities.
- **Data analysis chat.** Attach the two CSV files and use the prompt below.

> Train a multinomial logistic regression for home win, draw and away win. Use only the ten numeric columns beginning home_ or away_. Fit the standardisation and model on 2023/24 and 2024/25. Compare log loss against the earlier outcome frequencies on 2025/26. Then refit on all the training rows and give home, draw and away probabilities for the ten upcoming fixtures. Explain one limitation of the inputs.

## Reading the columns

Each row uses five earlier Premier League games from the same season, across home and away fixtures. Teams with fewer than five previous matches are skipped. The five inputs per side are league points, goals scored, goals conceded, clean sheets and calendar days since the last league fixture. Cup and European games are outside the calculation. The training file includes the outcome as H, D or A. The weekend file has no outcome column.

The 2025/26 check has 330 eligible fixtures. Each prediction uses only earlier dates. The model stays fixed through that evaluation season and team form changes with each completed game. This is an educational exercise. The inputs omit injuries, team selection and other information that matters before kickoff.

Data by [football-charts.com](https://www.football-charts.com). We calculated the older seasons' inputs from the [October 2026 open release](https://doi.org/10.5281/zenodo.23348754) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The current season is from the Football Charts Premier League results and fixtures snapshot of 15 December 2026. The open release licence applies to that release only.

[Get current results and fixtures for another league](https://www.football-charts.com/developers?ref=weekend-20261219&utm_source=github#key).
