# Check football closing odds before using them in a model

Two examples use Football Charts data. Both Python scripts run locally with Python 3.10+ and the standard library. The notebook uses pandas and matplotlib.

## Are you training on information from the future?

[Read the notebook](football-odds-look-ahead-bias-in-backtests.ipynb) or download the free [2024/25 2. Bundesliga sample ZIP](https://www.football-charts.com/samples/fc-odds-archive-sample-germany2-2024-25.zip) into this folder and run the timing check.

```sh
python3 timing_check.py fc-odds-archive-sample-germany2-2024-25.zip --minutes 60 30 10
```

In 306 matches, 1,821 of 1,908 full-time 1X2 bookmaker records had their last price change inside the final hour before scheduled kickoff. The intervals exclude both endpoints. Change the minutes to test your forecast cutoff. A closing price is useful as a later benchmark. To reconstruct an earlier quote, you need snapshots or a full price history.

[See the archive and sample documentation](https://www.football-charts.com/data?ref=close-cutoff#sample).

## How to match API-Football fixture IDs with historical odds

[API-Football documents a seven-day window for pre-match odds](https://www.api-football.com/news/post/how-to-get-started-with-api-football-the-complete-beginners-guide). If you already have the fixtures, you can join them to a separate series of historical prices from Football Charts. The original API-Football prices may differ.

Use the same ZIP and the supplied one-match example. The example IDs are fictional.

```sh
python3 join_fixtures.py fc-odds-archive-sample-germany2-2024-25.zip fixtures-demo.json --league germany2 --season 2024-2025 --provider-league 79 --book bet365 > joined.csv
```

The output keeps the fixture ID, marks the row as matched and adds 2.00, 3.60 and 3.50 for home, draw and away.

### Try your own season

Save your own API-Football v3 `/fixtures` response for league 39, season 2025, as `fixtures.json`. The following example uses FC's free results JSON for the 2025/26 Premier League while it remains in the free window. No key goes into the script.

```sh
curl -fsS "https://api.football-charts.com/api/v1/leagues/premier/results/?season=2025-2026" -o results.json
python3 join_fixtures.py results.json fixtures.json --league premier --season 2025-2026 --provider-league 39 > preview.csv
```

- A `fixture_only` row confirms identity. The free results file does not contain prices.
- For market averages use a [paid results JSON or CSV](https://www.football-charts.com/developers?ref=fixture-join#pricing) as the first file. Only complete full-time 1X2 records marked `close` qualify. For one bookmaker, use the archive ZIP and `--book`.
- Match a single competition and season. Check the CSV selection yourself, since those files lack competition and season columns. CSV row references are local to that file.
- The script checks UTC day, home and away team names, and the final score. Reviewed names for the two example seasons are included. For another spelling, supply `--aliases names.json` with a JSON object mapping provider team IDs to FC names, for example `{"910001":"FC Koln"}`.
- Inspect duplicate, unmatched, ambiguous and missing-price rows. Check nonzero kickoff differences and missing times before using the timestamps. Only regulation-time FT records are eligible. Keep final scores and later data out of pre-match features.

Data by football-charts.com. The [sample licence](https://www.football-charts.com/data?ref=fixture-join#sample) permits evaluation and research. Do not redistribute the data files. Keep provider exports private.
