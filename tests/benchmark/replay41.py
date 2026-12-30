"""Re-judge recorded synthetic answers offline. Never execute recorded shell commands."""
import json
import math
import sqlite3
from statistics import median

import context41
import delivery41 as d

DELIVERY = d.e.HERE / 'delivery-v4.1.0.jsonl'
CONTEXT = d.e.HERE / 'context-v4.1.0.jsonl'
COUNTERS = ('input_tokens', 'cached_input_tokens', 'output_tokens')


def check_measurement(row):
    if type(row['passed']) is not bool or type(row['seconds']) not in (float, int) or (
            not math.isfinite(row['seconds']) or row['seconds'] < 0):
        raise ValueError('invalid status or time')
    if any(k in row for k in COUNTERS):
        if (row.get('turns') != 1 or
                any(type(row.get(k)) is not int or row[k] < 0 for k in COUNTERS)
                or row['cached_input_tokens'] > row['input_tokens']):
            raise ValueError('inconsistent counters')


def replay(rows, *, context=False):
    groups = context41.INPUTS if context else d.ARMS
    runs = {(g, r): [] for g in groups for r in range(1, 4)}
    for row in rows:
        key = row['group'], row['repeat']
        if type(key[1]) is not int or key not in runs:
            raise ValueError('unknown trial')
        runs[key].append(row)
    for (group, repeat), batch in runs.items():
        steps = ['review'] if context else d.steps(group)
        state = {}
        if not batch or [r['step'] for r in batch] != steps[:len(batch)]:
            raise ValueError('missing, duplicate or out-of-order step')
        for row in batch:
            check_measurement(row)
            ok = False
            if 'answer' in row:
                try:
                    if context:
                        context41.verify(repeat, row['answer'])
                    else:
                        d.verify(row['step'], repeat, row['answer'], state)
                    ok = True
                except (ValueError, KeyError, TypeError, AttributeError, sqlite3.Error):
                    pass
            if ok != row['passed'] or (not ok and row is not batch[-1]):
                raise ValueError('verdict mismatch or continued after failure')
        if batch[-1]['passed'] and len(batch) != len(steps):
            raise ValueError('incomplete successful sequence')
    return runs


def load(path):
    return [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines()]


def costs(rows):
    result = dict(seconds=round(sum(r['seconds'] for r in rows), 3))
    if not all('input_tokens' in r for r in rows):
        return result
    total = sum(r['input_tokens'] + r['output_tokens'] for r in rows)
    result.update(total=total, fresh=total-sum(r['cached_input_tokens'] for r in rows),
                  turns=sum(r['turns'] for r in rows), tools=sum(len(r['tools']) for r in rows))
    return result


def summary(batches):
    rows = [r for batch in batches for r in batch]
    n = sum(batch[-1]['passed'] for batch in batches)
    totals = costs(rows)
    spread = {}
    for key in totals:
        values = [costs(batch)[key] for batch in batches]
        spread[key] = [min(values), median(values), max(values)]
    return dict(steps=len(rows), passed=sum(r['passed'] for r in rows), attempts=len(batches),
                completed=n, totals=totals, per_success={k:round(v/n,2) for k,v in totals.items()} if n else None,
                min_median_max=spread)


if __name__ == '__main__':
    for path, context in [(DELIVERY, False), (CONTEXT, True)]:
        runs = replay(load(path), context=context)
        for group in context41.INPUTS if context else d.ARMS:
            batches = [v for (g, _), v in runs.items() if g == group]
            print(group, summary(batches))
            if not context:
                for step in d.steps(group):
                    rows = [r for batch in batches for r in batch if r['step'] == step]
                    if rows:
                        print(' ', step, len(rows), costs(rows))
