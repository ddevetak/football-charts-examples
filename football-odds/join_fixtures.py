"""Match an API-Football v3 /fixtures export to one Football Charts league season.

python3 join_fixtures.py results.json fixtures.json --league premier --season 2025-2026 --provider-league 39 > joined.csv
python3 join_fixtures.py season.zip fixtures.json --league germany2 --season 2024-2025 --provider-league 79 --book bet365 > joined.csv

Local files only. Accepts results JSON or CSV, or a single UTC archive ZIP.
Check the FC league and season yourself for CSV files, which lack these fields.
For other spellings use --aliases with a JSON object mapping provider team IDs
(as strings) to FC names. Review unmatched rows and nonzero kickoff offsets.
Use scores only to identify finished matches. Never use them as model inputs.
"""
import argparse
from collections import Counter, defaultdict
import csv
import datetime as dt
import io
import json
import math
from pathlib import Path
import sys
import unicodedata
import zipfile

# Reviewed spelling differences for the two worked examples. No fuzzy guesses.
NAMES = {
    ('premier', '2025-2026', '39'): {
        'Manchester United': 'Manchester Utd', 'Nottingham Forest': 'Nottingham',
    },
    ('germany2', '2024-2025', '79'): {
        '1. FC Kaiserslautern': 'Kaiserslautern', '1. FC Köln': 'FC Koln',
        '1. FC Magdeburg': 'Magdeburg', '1. FC Nürnberg': 'Nurnberg',
        'Eintracht Braunschweig': 'Braunschweig', 'FC Schalke 04': 'Schalke',
        'Fortuna Düsseldorf': 'Dusseldorf', 'Hannover 96': 'Hannover',
        'Hertha BSC': 'Hertha Berlin', 'Preußen Münster': 'Preussen Munster',
        'SC Paderborn 07': 'Paderborn', 'SSV Jahn Regensburg': 'Regensburg',
        'SSV Ulm 1846': 'Ulm', 'SV Darmstadt 98': 'Darmstadt',
        'SV Elversberg': 'Elversberg', 'SpVgg Greuther Fürth': 'Greuther Furth',
    },
}
HEADER = ['fixture_id', 'status', 'fc_reference', 'source', 'close_home',
          'close_draw', 'close_away', 'fc_minus_input_kickoff_sec']
SIDES = ('home', 'draw', 'away')


def clean(s):
    return ''.join(c for c in unicodedata.normalize('NFKD', s.casefold()) if c.isalnum())


def read(archive, name):
    paths = [n for n in archive.namelist() if n.split('/')[-1] == name]
    if len(paths) != 1:
        raise ValueError(f'Expected one {name} file')
    with archive.open(paths[0]) as f:
        yield from csv.DictReader(io.TextIOWrapper(f, encoding='utf-8-sig'))


def results(path, league, season):
    if path.suffix.lower() == '.json':
        data = json.loads(path.read_text(encoding='utf-8-sig'))
        if (data['league'], data['season']) != (league, season):
            raise ValueError('Wrong FC league or season')
        for m in data['matches']:
            block = m.get('closing_odds') or {}
            prices = block.get('ft_1x2') or {}
            yield (str(m['id']), m['date'], m['homeTeam'], m['awayTeam'], m['score'],
                   m.get('kickoff_utc'), 'closing_odds' in m, block.get('timing'),
                   [prices.get(side) for side in SIDES])
    else:
        with path.open(encoding='utf-8-sig', newline='') as fh:
            for n, row in enumerate(csv.DictReader(fh), start=2):
                if row['home_goals'] and row['away_goals']:
                    yield (f'csv-row-{n}', row['date'], row['home_team'], row['away_team'],
                           row['home_goals'] + ':' + row['away_goals'], row.get('kickoff_utc'),
                           'odds_timing' in row, row.get('odds_timing'),
                           [row.get('odds_ft_1x2_' + side) for side in SIDES])


def index_fc(path, league, season, book):
    index, prices, kickoffs = defaultdict(list), defaultdict(list), {}
    preview = True

    def add(ref, date, home, away, score, stamp):
        key = (date, clean(home), clean(away), score)
        if not all(key):
            return
        index[key].append(ref)
        if stamp:
            start = dt.datetime.fromisoformat(stamp.replace('Z', '+00:00'))
            if start.tzinfo is None:
                raise ValueError('Expected an explicit UTC offset')
            kickoffs[ref] = int(start.timestamp())

    if path.suffix.lower() == '.zip':
        if not book:
            raise ValueError('Choose --book for a bookmaker ZIP')
        preview = False
        with zipfile.ZipFile(path) as archive:
            for row in read(archive, 'matches.csv'):
                if (row['league'], row['season']) == (league, season):
                    stamp = row['match_date'] + 'T' + row['kickoff_time'] + 'Z' if row['kickoff_time'] else ''
                    add(row['op_id'], row['match_date'], row['home_team'], row['away_team'], row['ft_result'], stamp)
            for row in read(archive, 'odds_1x2.csv'):
                if (row['league'], row['season'], row['scope'], row['bookmaker']) == (league, season, 'ft', book):
                    prices[row['op_id']].append([row['close_' + s] for s in SIDES])
        if not prices:
            raise ValueError('No full-time 1X2 data for this league, season and bookmaker')
    else:
        if book:
            raise ValueError('Choose a ZIP to request individual bookmaker prices')
        for ref, date, home, away, score, stamp, paid, timing, values in results(path, league, season):
            add(ref, date, home, away, score, stamp)
            if paid:
                preview = False
            if timing == 'close':
                prices[ref].append(values)
    if not index:
        raise ValueError('No completed FC matches to compare')
    return index, prices, kickoffs, preview


def join(path, fixtures, league, season, provider_league, book=None, aliases=None):
    index, prices, kickoffs, preview = index_fc(Path(path), league, season, book)
    names = NAMES.get((league, season, str(provider_league)), {})
    source = book or ('preview' if preview else 'market_average')

    def label(team):
        name = (aliases or {}).get(str(team['id']), names.get(team['name'], team['name']))
        return clean(name)

    candidates = []
    for item in fixtures:
        f, lg = item['fixture'], item['league']
        fid, ref = int(f['id']), ''
        if str(lg['id']) != str(provider_league) or str(lg['season']) != season.split('-')[0]:
            status = 'outside_competition_or_season'
        elif f['status']['short'] != 'FT':
            status = 'skip_non_ft'
        else:
            date = dt.datetime.fromtimestamp(int(f['timestamp']), tz=dt.timezone.utc).date().isoformat()
            teams, score = item['teams'], item['score']['fulltime']
            key = (date, label(teams['home']), label(teams['away']), f"{score['home']}:{score['away']}")
            options = index.get(key, [])
            if len(options) == 1:
                ref, status = options[0], 'matched'
            else:
                status = 'ambiguous' if options else 'unmatched'
        candidates.append((fid, ref, status, f.get('timestamp')))

    ids = Counter(x[0] for x in candidates)
    links = Counter(x[1] for x in candidates if x[1])
    for fid, ref, status, stamp in candidates:
        odds = ['', '', '']
        if ids[fid] > 1 or (ref and links[ref] > 1):
            ref, status = '', 'duplicate'
        elif ref and preview:
            status = 'fixture_only'
        elif ref:
            values = prices[ref]
            if len(values) == 1 and all(v and math.isfinite(float(v)) and float(v) > 1 for v in values[0]):
                odds = values[0]
            else:
                status = 'missing_or_ambiguous_price'
        drift = kickoffs[ref] - int(stamp) if ref in kickoffs else ''
        yield [fid, status, ref, source, *odds, drift]


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('fc_file', type=Path)
    p.add_argument('fixtures', type=Path)
    p.add_argument('--aliases', type=Path)
    p.add_argument('--book')
    for param in ['league', 'season', 'provider-league']:
        p.add_argument('--' + param, required=True)
    a = p.parse_args()
    try:
        data = json.loads(a.fixtures.read_text(encoding='utf-8-sig'))
        aliases = json.loads(a.aliases.read_text(encoding='utf-8-sig')) if a.aliases else {}
        if isinstance(data, dict) and data.get('errors'):
            p.error('The provider returned errors. Check your fixtures export.')
        events = data['response'] if isinstance(data, dict) else data
        if not events:
            p.error('Empty fixtures export')
        output = list(join(a.fc_file, events, a.league, a.season, a.provider_league, a.book, aliases))
    except (ValueError, OSError, KeyError, TypeError, AttributeError, zipfile.BadZipFile) as error:
        p.error(f'Check the file format and settings ({error})')
    writer = csv.writer(sys.stdout)
    writer.writerow(HEADER)
    writer.writerows(output)
    print(dict(Counter(x[1] for x in output)), file=sys.stderr)
