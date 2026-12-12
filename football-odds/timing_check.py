"""Check when full-time 1X2 prices in a recent FC archive last moved.

    python3 timing_check.py season.zip --minutes 60 30 10

Uses UTC-format bundles only. Each observation is one bookmaker on one match.
No network requests. A move before cutoff does not establish availability.
"""
import argparse
import csv
import datetime as dt
import io
import zipfile
from collections import defaultdict


def rows(archive, name):
    paths = [n for n in archive.namelist() if n.split('/')[-1] == name]
    if len(paths) != 1:
        raise ValueError(f'Expected one {name} file. Use one season bundle.')
    with archive.open(paths[0]) as f:
        yield from csv.DictReader(io.TextIOWrapper(f, encoding='utf-8-sig'))


def check(path, minutes):
    with zipfile.ZipFile(path) as archive:
        times = {}
        for row in rows(archive, 'matches.csv'):
            key = row['op_id']
            if not key or key in times:
                raise ValueError('Missing or duplicate match ID')
            start = row['match_date'] + 'T' + row['kickoff_time'] + '+00:00'
            times[key] = int(dt.datetime.fromisoformat(start).timestamp()) if row['kickoff_time'] else None
        gaps = defaultdict(list)
        seen = set()
        for row in rows(archive, 'odds_1x2.csv'):
            if row['scope'] != 'ft':
                continue
            key, book = row['op_id'], row['bookmaker']
            if (key, book) in seen:
                raise ValueError('Duplicate full-time match and bookmaker')
            seen.add((key, book))
            gap = None
            if times[key] is not None and row['close_ts']:
                gap = times[key] - int(row['close_ts'])
            gaps[book].append(gap)
    print(f'{path.name} | {len(times)} matches | {len(seen)} bookmaker-match rows')
    print('Last move relative to scheduled kickoff. At or after kickoff is separate.')
    print('Book | timed | missing | at | after | ' +
          ' | '.join(f'last {m}m (strict)' for m in minutes))
    by_book = [('All', [v for g in gaps.values() for v in g])] + sorted(gaps.items())
    for book, values in by_book:
        timed = [v for v in values if v is not None]
        print(book, len(timed), len(values)-len(timed), timed.count(0),
              sum(v < 0 for v in timed),
              *(sum(0 < v < m*60 for v in timed) for m in minutes), sep=' | ')
    print('Strict counts exclude both endpoints. No intermediate prices inferred.')


if __name__ == '__main__':
    from pathlib import Path
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archives', nargs='+', type=Path)
    parser.add_argument('--minutes', type=int, nargs='+', default=[60, 30, 10])
    args = parser.parse_args()
    if min(args.minutes) <= 0:
        parser.error('Minutes must be positive')
    for path in args.archives:
        check(path, args.minutes)
