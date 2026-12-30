# Building a football prediction model in Python using historical results, xG and closing odds

[**Run in Google Colab**](https://colab.research.google.com/github/ddevetak/football-charts-examples/blob/main/prediction-model/football-prediction-model.ipynb) · [Read the notebook](football-prediction-model.ipynb) · [Download the 380 forecasts](https://raw.githubusercontent.com/ddevetak/football-charts-examples/main/prediction-model/forecasts.csv)

Football Charts built a simple Premier League model that picked **zero draws** across an entire season. Yet it expected about 94. How can both be true?

![The goals model never ranked a draw first. Its draw probabilities summed to 94.4 across 380 matches, compared with 104 actual draws.](draws.png)

A 25% draw chance can sit behind a 45% home win chance every week. Across four such matches you expect one draw, even if you always pick the home side. The model underestimated the season total by about ten draws. To check calibration, compare forecast probabilities with observed frequencies in groups of similar matches.

## Run the free model

Open the notebook and select **Run all**. It uses only the Python standard library and one [pinned Football Charts results file](https://raw.githubusercontent.com/ddevetak/football-results-dataset/6c393d702874b64aaac22fd5927b10806cd5c84a/leagues/england-premier-league.csv). No account with Football Charts or API key is required. For an offline run, save the linked CSV unchanged and set `LOCAL_CSV` to its path in a local Python 3.9+ notebook.

1. Use 760 games from 2023/24 and 2024/25 to estimate league averages and build team histories.
2. Estimate each team's scoring rate from its last 12 games at the relevant venue, with six games of weight on the league average. Combine two Poisson distributions to get home, draw and away probabilities.
3. Forecast all games on a date together. Only then update the histories. Score every game in 2025/26, including matches involving promoted clubs.

| Free forecast | Correct picks | Accuracy | Log loss ↓ |
|---|---:|---:|---:|
| Fixed league frequencies | 162 / 380 | 42.6% | 1.0852 |
| Team goals | 180 / 380 | 47.4% | 1.0494 |

The team model got 18 more picks right than always picking the home side. Log loss also improved, which means the geometric mean probability it assigned to the actual result was higher. This is a retrospective test on one season. Historical records may include later corrections.

## A 10-minute classroom exercise

Give students just [forecasts.csv](forecasts.csv). Each row has the date, teams, three probabilities, the most likely result (`pick`) and the observed result (`actual`).

1. Count draws in `pick` and `actual`. Sum `p_draw`. What does each number measure?
2. Select matches with a draw probability of at least 25%. How close is the mean forecast to the observed draw rate in that group?
3. For a harder exercise, shorten the model's history to four games. Why would you need a new season to evaluate a window selected on these results?

<details>
<summary>Check the first two answers with pandas</summary>

```python
import pandas as pd

url = "https://raw.githubusercontent.com/ddevetak/football-charts-examples/main/prediction-model/forecasts.csv"
df = pd.read_csv(url)
print(df["pick"].eq("Draw").sum(), df["actual"].eq("Draw").sum(), df["p_draw"].sum().round(1))
group = df.loc[df["p_draw"] >= 0.25]
print(len(group), group["p_draw"].mean(), group["actual"].eq("Draw").mean())
```

The model picked zero draws, there were 104 draws and the probabilities summed to 94.4. In the 190 games at or above 25%, the model averaged 27.3% and 26.3% ended level.

</details>

If you adapt this exercise for another league or publish a solution, you're welcome to share the public link in a [GitHub issue](https://github.com/ddevetak/football-charts-examples/issues). Keep keys and private exports out of the issue.

## Optional experiment with historical xG and closing odds

The free file includes scores. For the extension, use **paid Premier League Results CSVs** from [Football Charts](https://www.football-charts.com/csv-downloads?ref=gh-model-csv) for the three seasons above. Keep the original filenames in a private folder outside this repository and set `PRIVATE_DIR` in the final code cell locally. [Check access and coverage](https://www.football-charts.com/football-api-pricing?ref=gh-model-plans) before using another league.

The notebook compares the goals model, a 50/50 blend of goals and prior-match xG, and a separate market benchmark. It removes the margin from full-time 1X2 prices by normalizing inverse odds. All three are scored on the same fixtures with valid closes. The market may have later information. Neither team model takes closing odds as an input.

## Reproduce the checks

From this folder, run `python3 test_model.py -v`. The tests fetch the same public snapshot. Set the `FC_PUBLIC_CSV` environment variable to a local copy to run offline. Tests for the extension use synthetic xG and odds.

[Data by football-charts.com](https://www.football-charts.com) · [Football Match Results and Goal Timing, version 2026.12](https://github.com/ddevetak/football-results-dataset/tree/6c393d702874b64aaac22fd5927b10806cd5c84a) by Damir Devetak. The public forecasts and chart are derived from the scores and shared under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Code under MIT](../LICENSE). For live data, see the [Football Charts API](https://www.football-charts.com/developers?ref=gh-model-api).
