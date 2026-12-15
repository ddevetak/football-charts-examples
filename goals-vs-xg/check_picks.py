"""Run this file with Python 3.9+ to check every recorded forecast."""
from collections import Counter
import csv
from pathlib import Path
from goals_or_xg import read_files, forecast, stats

folder = Path(__file__).resolve().parent
games = read_files([folder / 'free-scores.csv'])
base = {(lg,season,h,a):(date,p,y) for (lg,season),date,h,a,p,_,y in forecast(games)}
pairs = []
changes = Counter()
with (folder / 'paired-forecasts.csv').open(encoding='utf-8', newline='') as f:
    for r in csv.DictReader(f):
        lg,s,h,a = (r[k] for k in ('league','season','home_team','away_team'))
        day,expected,outcome = base.pop((lg,s,h,a))
        p,q = [tuple(float(r[k+'_'+letter]) for letter in 'hda') for k in ('goals','blend')]
        if any(abs(sum(v)-1)>1e-10 or not all(0<x<1 for x in v) for v in (p,q)):
            raise ValueError("Bad probability")
        if r['result']!='HDA'[outcome] or max(abs(z-x) for z,x in zip(p,expected)) > 1e-10:
            raise ValueError("Scores-only prediction or result differs from the file")
        before,after=(max(range(3),key=probs.__getitem__) for probs in [p,q])
        if before!=after:
            changes['fixed' if after==outcome else 'lost' if before==outcome else 'both_wrong']+=1
        pairs.append(((lg,s),day,h,a,p,q,outcome))
if base or len(pairs)!=4102:
    raise ValueError("Fixture count mismatch")
print(f"Verified {len(pairs):,} scores-only predictions against the bundled scores.")
print("Scoring both sets of published probabilities. Rebuilding the second set requires past xG.")
print("                         Games   Correct picks        Mean log loss")
print("                                   Goals   Blend     Goals    Blend")
for label,rows in [('All', pairs),*[(s,[r for r in pairs if r[0][1]==s]) for s in sorted({r[0][1] for r in pairs})]]:
    m=stats(rows)
    print(f"{label:22} {len(rows):7,} {m['scores_right']:7,} {m['blend_right']:7,}  {m['scores_loss']:.5f}  {m['blend_loss']:.5f}")
print(f"Of {sum(changes.values())} changes, {changes['fixed']} fixed a miss, {changes['lost']} lost a correct pick and {changes['both_wrong']} left both wrong.")
