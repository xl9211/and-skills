"""Offline validation and metrics for a three-round synthetic benchmark."""
import argparse
import json
import statistics
from collections import defaultdict
from pathlib import Path

from context_trial import BAD
from trial import oracle


def summarize(data):
    groups = defaultdict(list)
    seen = set()
    for line in data.read_text(encoding='utf-8').splitlines():
        row = json.loads(line)
        key = row.get('case', 0), row['group'], row['repeat']
        case, group, _ = key
        if key in seen:
            raise ValueError(f'duplicate sample {key}')
        seen.add(key)
        if not row['passed']:
            raise ValueError(f'retain failure, results incomplete: {key}')
        calls = row['calls']
        if len(calls) != {0: 1, 1: 1, 2: 2, 3: 2, 4: 4}[case]:
            raise ValueError(f'missing stage {key}')
        if case:
            oracle(case, row['initial'])
            if case == 4:
                oracle(case, row['repair'])
        elif group.startswith('dev'):
            oracle(4, json.loads(row['reply'].removeprefix('```json').removesuffix('```')))
        elif not (row['reply'].startswith('FAIL') and '2' in row['reply']):
            raise ValueError(f'check QA counterexample {key}')
        if any(not 0 <= c['cached_input_tokens'] <= c['input_tokens'] for c in calls):
            raise ValueError(f'invalid usage {key}')
        total = sum(c['input_tokens'] + c['output_tokens'] for c in calls)
        fresh = total - sum(c['cached_input_tokens'] for c in calls)
        groups[case, group].append((total, fresh, row['seconds']))
    expected = ([(i, g) for i in range(1, 5) for g in 'ABC'] if any(k[0] for k in seen)
                else [(0, g) for g in ('dev-full','dev-min','dev-summary','qa-full','qa-min')])
    if seen != {(i, g, r) for i, g in expected for r in (1, 2, 3)}:
        raise ValueError('incomplete three-round sample')
    for case, group in expected:
        cols = list(zip(*groups[case, group]))
        print(case, group, *(f'{statistics.median(v)} [{min(v)}, {max(v)}]' for v in cols))
    for group in 'ABC':
        values = [v for (case, g), vs in groups.items() if g == group for v in vs]
        if values:
            print('sum', group, *(round(sum(v), 3) for v in zip(*values)))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('files', nargs='+', type=Path)
    try:
        oracle(4, BAD)
    except ValueError as exc:
        if str(exc) != 'alert result':
            raise
    else:
        raise AssertionError('missed injected boundary error')
    for file in parser.parse_args().files:
        summarize(file)
