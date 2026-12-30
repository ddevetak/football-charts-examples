"""Run with Python 3.9+ using unittest. Set FC_PUBLIC_CSV for an offline run."""
import contextlib
import csv
import io
import json
import math
import os
from pathlib import Path
import tempfile
import unittest


NOTEBOOK = Path(__file__).with_name("football-prediction-model.ipynb")


def setUpModule():
    global model
    model = {}
    cells = json.loads(NOTEBOOK.read_text(encoding="utf-8"))["cells"]
    for cell in cells:
        if cell["cell_type"] != "code":
            continue
        source = "".join(cell["source"])
        if cell["id"] == "snapshot" and os.getenv("FC_PUBLIC_CSV"):
            source = source.replace("LOCAL_CSV = None", f"LOCAL_CSV = {os.environ['FC_PUBLIC_CSV']!r}")
        if cell["id"] == "comparison":
            # Never read someone's private CSVs when running the tests.
            source = source.split("\nPRIVATE_DIR =")[0]
        with contextlib.redirect_stdout(io.StringIO()):
            exec(compile(source, cell["id"], "exec"), model)


class ForecastTest(unittest.TestCase):
    def test_published_results(self):
        games = model["test"]
        self.assertEqual(len(games), 380)
        for name, right, loss in (("fixed", 162, 1.0852), ("form", 180, 1.0494)):
            correct, observed = model["evaluate"](games, model[name])
            self.assertEqual(correct, right)
            self.assertAlmostEqual(observed, loss, places=4)
        self.assertEqual(model["draws"], 104)
        self.assertEqual(round(sum(p[1] for p in model["form"]), 1), 94.4)
        self.assertTrue(all(p[1] < max(p) for p in model["form"]))

    def test_classroom_export(self):
        self.assertEqual(model["classroom"], NOTEBOOK.with_name("forecasts.csv").read_text(encoding="utf-8"))
        rows = list(csv.DictReader(io.StringIO(model["classroom"])))
        self.assertEqual(len(rows), 380)
        self.assertEqual(sum(r["actual"] == "Draw" for r in rows), 104)
        self.assertEqual(sum(r["pick"] == "Draw" for r in rows), 0)
        self.assertEqual(round(sum(float(r["p_draw"]) for r in rows), 1), 94.4)

    def test_probabilities(self):
        p = model["probabilities"](1.3, 1.3)
        self.assertAlmostEqual(p[0], p[2])
        for triple in model["form"]:
            self.assertTrue(math.isclose(sum(triple), 1.0))
            self.assertGreater(min(triple), 0)

    def test_order(self):
        result = model["backtest"](list(reversed(model["matches"])))
        self.assertEqual(result, (model["fixed"], model["form"]))

    def test_no_future_scores_or_xg(self):
        cutoff = model["test"][96]["day"]
        end = sum(r["day"] <= cutoff for r in model["test"])
        rows = [dict(r, xg=(1.0, 1.0)) for r in model["matches"]]
        original = model["backtest"](rows, xg_weight=0.5)[1]
        for k, value in (("goals", (7, 0)), ("xg", (0.1, 4.0))):
            altered = [dict(r, **{k: value}) if r["day"] >= cutoff else r for r in rows]
            new = model["backtest"](altered, xg_weight=0.5)[1]
            self.assertEqual(new[:end], original[:end])
            self.assertNotEqual(new[end:], original[end:])

    def test_no_market_as_feature(self):
        rows = [dict(r, close=(0.99, 0.005, 0.005)) for r in model["matches"]]
        self.assertEqual(model["backtest"](rows, xg_weight=0.5)[1], model["form"])

    def test_bad_inputs(self):
        rows = model["matches"]
        for bad in (rows[:-1], rows[:-1] + [rows[0]], rows[:-1] + [rows[-2]]):
            with self.assertRaises(ValueError):
                model["checked"](bad)
        with tempfile.TemporaryDirectory() as folder:
            file = Path(folder) / "example.csv"
            file.write_bytes(b"wrong data")
            with self.assertRaises(ValueError):
                model["load_public"](file)

    def test_market_rules(self):
        market = model["closing_market"]
        row = dict(zip(model["ODDS"], ("2.0", "3.0", "4.0")), odds_timing="close")
        self.assertAlmostEqual(market(row)[0], 6 / 13)
        self.assertIsNone(market(dict(row, odds_timing="pre_match")))
        self.assertIsNone(market(dict(row, odds_backup_markets="ht_1x2;ft_1x2")))
        self.assertEqual(market(row), market(dict(row, odds_backup_markets="ht_1x2")))
        for value in ("", "NaN", "inf", 1, 1.01, 8):
            self.assertIsNone(market(dict(row, odds_ft_1x2_home=value)))

    def test_optional_files(self):
        # Synthetic values only. One unavailable close and one missing half of an xG pair.
        with tempfile.TemporaryDirectory() as folder:
            for season in model["SEASONS"]:
                path = Path(folder) / f"football-charts_premier_{season}_results.csv"
                games = [r for r in model["matches"] if r["season"] == season]
                with path.open("w", newline="", encoding="utf-8-sig") as f:
                    writer = csv.writer(f)
                    writer.writerow(["date", "home_team", "away_team", "home_goals", "away_goals",
                                     "home_xg", "away_xg", "odds_timing", *model["ODDS"]])
                    for i, r in enumerate(games):
                        writer.writerow([r["day"], r["home"], r["away"], *r["goals"],
                                         "" if i == 0 else "1.2", "0.8",
                                         "close" if i else "pre_match", "2", "3", "4"])
            rows = model["read_private"](folder)
            self.assertIsNone(rows[0]["xg"])
            self.assertIsNone(rows[0]["close"])
            self.assertNotEqual(model["backtest"](rows, xg_weight=0.5)[1], model["form"])
            with contextlib.redirect_stdout(io.StringIO()) as out:
                model["compare_private"](folder)
            self.assertIn("379/380", out.getvalue())
            self.assertIn("Goals + past xG", out.getvalue())


if __name__ == "__main__":
    unittest.main()
