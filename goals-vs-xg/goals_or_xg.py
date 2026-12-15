"""Does prior xG help? Run with Python 3.9+ and FC Results CSV files.

    python3 goals_or_xg.py premier.csv
    python3 goals_or_xg.py premier.csv bundesliga.csv --json

Supply one unmodified league-season per file, with original dates and team
names. Put your own league/season labels in the file names. Or pass a
combined CSV with explicit league and season columns. No network or key.
"""
import argparse
from collections import defaultdict, deque
import csv
from datetime import date
from itertools import groupby
import json
import math
from pathlib import Path
from statistics import mean

def read_files(files):
    seen = set()
    days = set()
    results = []
    for path in map(Path, files):
        with path.open(encoding="utf-8-sig", newline="") as f:
            rows = csv.DictReader(f)
            required = {"date","home_team","away_team","home_goals","away_goals"}
            if not required <= set(rows.fieldnames or []):
                raise ValueError("Use a Football Charts Results CSV with team names, date and scores.")
            for row in rows:
                if row.get("stage") not in (None,"","league"):
                    continue
                group = (row.get("league") or path.stem, row.get("season") or "")
                d = date.fromisoformat(row["date"])
                h, a = row["home_team"].strip(), row["away_team"].strip()
                if not h or not a or h == a or (d,h,a) in seen:
                    raise ValueError("Duplicate or invalid match in %s, %s" % (path.name,d))
                if (group,d,h) in days or (group,d,a) in days:
                    raise ValueError("One team has two matches on %s. Check league-season boundaries." % d)
                seen.add((d,h,a))
                days.update(((group,d,h),(group,d,a)))
                g = (int(row["home_goals"]), int(row["away_goals"]))
                if min(g) < 0:
                    raise ValueError("Scores must be non-negative")
                x = None
                if row.get("home_xg") and row.get("away_xg"):
                    x = (float(row["home_xg"]), float(row["away_xg"]))
                    if not all(math.isfinite(v) and v >= 0 for v in x):
                        raise ValueError("Invalid xG value")
                    if x == (0,0):
                        x = None
                results.append((group,d,h,a,g,x))
    return sorted(results)

def poisson(rate):
    terms = [math.exp(-rate)]
    for i in range(1,61):
        terms.append(terms[-1]*rate/i)
        if i >= 12 and i > rate and terms[-1] < 1e-15:
            break
    if abs(sum(terms)-1) > 1e-12:
        raise ValueError("Implausible scoring rate")
    return terms

def probabilities(home, away):
    left, right = poisson(home), poisson(away)
    win = draw = below = 0.
    for i, p in enumerate(left):
        q = right[i] if i < len(right) else 0
        win += p*below
        draw += p*q
        below += q
    return (win,draw,1-win-draw)

def predict(home, away, weight, mix):
    def avg(history, side):
        observed = sum((1-mix)*goals[side]+mix*xg[side] for goals,xg in history)
        return (observed+weight*1.35)/(len(history)+weight)
    left = (avg(home,0)+avg(away,1))/2
    right = (avg(away,0)+avg(home,1))/2
    return probabilities(1.1*left,0.9*right)

def forecast(games, lookback=8, weight=4):
    """Return paired probabilities, outcome and fixture details for each eligible match."""
    for group, season in groupby(sorted(games), key=lambda r:r[0]):
        past = defaultdict(lambda: deque(maxlen=lookback))
        for _, day in groupby(season, key=lambda r:r[1]):
            today = list(day)
            for _, d, h, a, goals, _ in today:
                if min(len(past[h]),len(past[a])) < lookback:
                    continue
                p = predict(past[h],past[a],weight,0.)
                q = predict(past[h],past[a],weight,.5)
                outcome = 0 if goals[0]>goals[1] else 1 if goals[0]==goals[1] else 2
                yield (group,d,h,a,p,q,outcome)
            for _, _, h, a, goals, xg in today:
                x = xg or goals
                past[h].append((goals,x))
                past[a].append((goals[::-1],x[::-1]))

def stats(rows):
    if not rows:
        raise ValueError("No eligible fixtures. Use a full league season.")
    result = {"matches":len(rows)}
    for idx, name in ((4,"scores"),(5,"blend")):
        result[name+"_loss"] = mean(-math.log(r[idx][r[6]]) for r in rows)
        result[name+"_right"] = sum(max(range(3),key=r[idx].__getitem__)==r[6] for r in rows)
    result["loss_reduction_pct"] = (1-result["blend_loss"]/result["scores_loss"])*100
    return result

def summary(games,lookback=8,weight=4):
    pairs = list(forecast(games,lookback,weight))
    out = {"rows":len(games), "xg_pairs":sum(row[5] is not None for row in games),
           "combined":stats(pairs)}
    for label, key in (("league",lambda r:r[0][0]), ("season",lambda r:r[0][1]),
                       ("league_season",lambda r:" ".join(r[0]).strip())):
        out[label] = {k:stats(list(group)) for k, group in groupby(sorted(pairs,key=key),key=key)}
    return out

def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("files",nargs="+")
    parser.add_argument("--json",action="store_true")
    args = parser.parse_args()
    try:
        games = read_files(args.files)
        result = summary(games)
    except (OSError,ValueError,TypeError) as e:
        parser.error(str(e))
    if args.json:
        print(json.dumps(result,indent=2))
        return
    print(f"{len(games):,} league matches read. Both xG fields present in {result['xg_pairs']:,}.")
    if not result["xg_pairs"]:
        print("Scores only. This file can test the baseline. Add a Results CSV with both xG columns for the comparison.")
    print("Average log loss for the home win, draw and away win. Lower is better.")
    for key,row in [*result["league_season"].items(),("Combined",result["combined"])]:
        label = f"{key:26} {row['matches']:5,} matches   scores {row['scores_loss']:.5f}"
        if result["xg_pairs"]:
            label += f"   with xG {row['blend_loss']:.5f}   loss reduction {row['loss_reduction_pct']:+.2f}%"
        print(label)
    print("Both teams need eight earlier matches in the season. Missing xG falls back to goals.")

if __name__ == "__main__":
    main()
