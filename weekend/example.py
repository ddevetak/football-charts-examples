"""Run with Python 3 and scikit-learn. Reads two local CSV files. No API key."""
from pathlib import Path
import csv
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import log_loss
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

BASE = Path(__file__).resolve().parent

def read(filename):
    with (BASE/filename).open() as fp:
        return list(csv.DictReader(fp))

history, matches = read('train.csv'), read('weekend.csv')
fields = [k for k in matches[0] if k.startswith(('home_','away_'))]
assert len(fields)==10 and 'result' not in matches[0]

def matrix(rows):
    return [[float(r[f]) for f in fields] for r in rows]

def fit(rows):
    model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
    return model.fit(matrix(rows), [r['result'] for r in rows])

# Fit once on the two earlier seasons. Each evaluation row contains form
# updated using earlier league dates, as in a rolling weekly exercise.
earlier = [r for r in history if r['season']<'2025-2026']
check = [r for r in history if r['season']=='2025-2026']
assert max(r['date'] for r in earlier)<min(r['date'] for r in check)
model = fit(earlier)
actual = [r['result'] for r in check]
prior = [sum(r['result']==c for r in earlier)/len(earlier) for c in model.classes_]
pred = model.predict_proba(matrix(check))
print(f'2025/26 replay on {len(check)} games. Lower log loss is better.')
print(f'  Earlier outcome frequencies    {log_loss(actual,[prior]*len(check)):.4f}')
print(f'  Five-match form model          {log_loss(actual,pred):.4f}')

# Refit on all eligible results for the ten scheduled games.
assert max(r['date'] for r in history)<min(r['date'] for r in matches)
model = fit(history)
print(f'\n{len(history):,} training matches. Educational example using results through 14 Dec 2026.')
print(f'{"Fixture":44}  Home   Draw   Away')
for row, values in zip(matches, model.predict_proba(matrix(matches))):
    prob = dict(zip(model.classes_,values))
    assert abs(sum(prob.values())-1) < 1e-9
    fixture = f"{row['date']}  {row['home']} v {row['away']}"
    print(f"{fixture:44} {prob['H']:6.1%} {prob['D']:6.1%} {prob['A']:6.1%}")
