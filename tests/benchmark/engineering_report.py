"""Re-evaluate saved engineering replies offline, keeping failures in denominators."""
import argparse
import json
import math
from pathlib import Path
from statistics import median

from engineering import TASKS, parse, run


def replay(row):
    calls = row['calls']
    if type(row['passed']) is not bool or not math.isfinite(row['seconds']) or row['seconds'] < 0:
        raise ValueError('invalid result or elapsed time')
    if not calls or not row['attempts']:
        raise ValueError('missing call evidence')
    for c in calls:
        if 'reply' not in c:
            if row['passed'] or c is not calls[-1] or not row.get('error'):
                raise ValueError('missing reply')
            if 'input_tokens' not in c:
                continue
        if (not all(type(c.get(k)) is int and c[k] >= 0 for k in
                    ('input_tokens', 'cached_input_tokens', 'output_tokens'))
                or c['cached_input_tokens'] > c['input_tokens']):
            raise ValueError('invalid usage')

    def recorded(cli, folder, prompt, dest):
        record = calls[len(dest)]
        dest.append({})
        if 'reply' not in record:
            raise RuntimeError('missing CLI outcome')
        return record['reply']

    # No model or network. Regenerate the sequence, recheck the SQL, QA and follow-up.
    result = run(None, row['group'], '', row['case'], row['repeat'], invoke=recorded)
    keys = ('passed', 'review', 'attempts')
    if 'reply' in calls[-1]:
        keys += ('error',)
    if (any(result.get(k) != row.get(k) for k in keys)
            or [c.get('stage') for c in result['calls']] != [c.get('stage') for c in calls]):
        raise ValueError('result or stage mismatch')


def load(file, rounds):
    rows = [json.loads(line) for line in file.read_text(encoding='utf-8').splitlines()]
    keys = {(r['case'], r['group'], r['repeat']) for r in rows}
    expected = {(c, g, n) for c in TASKS for g in 'ABC' for n in range(1, rounds+1)}
    if len(keys) != len(rows) or keys != expected:
        raise ValueError('incomplete sample or duplicate keys')
    for r in rows:
        replay(r)
    return rows


def totals(rows):
    calls = [c for r in rows for c in r['calls']]
    known = [c for c in calls if 'input_tokens' in c]
    total = sum(c['input_tokens']+c['output_tokens'] for c in known)
    cached = sum(c['cached_input_tokens'] for c in known)
    reviews = [r['review'] for r in rows if 'review' in r]
    rechecks = []
    for c in calls:
        if c.get('stage') == 'recheck':
            try:
                verdict = parse(c['reply']).get('verdict')
            except ValueError:
                continue
            if verdict in ('PASS', 'FAIL'):
                rechecks.append(verdict)
    initial = []
    for r in rows:
        elapsed = 0.0
        for attempt, c in zip(r['attempts'], r['calls']):
            if attempt['stage'] != 'initial' or 'seconds' not in c:
                break
            elapsed += c['seconds']
            if attempt['passed']:
                initial.append(elapsed)
                break
    return dict(samples=len(rows), first=sum(r['attempts'][0]['passed'] for r in rows),
                initial_cli_seconds=round(median(initial), 3) if initial else None,
                initial_measured=len(initial),
                delivered=sum(r['passed'] for r in rows), reviews=len(reviews),
                missed=sum(r['missed'] for r in reviews), false_alarm=sum(r['false_alarm'] for r in reviews),
                witnesses=sum(r['witness'] for r in reviews), rechecks=len(rechecks),
                rejected=rechecks.count('FAIL'), turns=len(calls), unknown_usage=len(calls)-len(known),
                known_tokens=total, cached=cached, fresh=total-cached,
                seconds=round(sum(r['seconds'] for r in rows), 3))


def spread(values):
    return f'{median(values)} [{min(values)}, {max(values)}]'


def report(rows):
    for group in 'ABC':
        subset = [r for r in rows if r['group'] == group]
        print(group, totals(subset))
        for case in TASKS:
            batch = [r for r in subset if r['case'] == case]
            costs = [totals([r]) for r in batch]
            tokens = ('unknown' if any(t['unknown_usage'] for t in costs)
                      else spread([t['known_tokens'] for t in costs]))
            print(case, tokens, spread([t['seconds'] for t in costs]))
        for r in subset:
            if not r['passed']:
                print('failed', r['case'], r['repeat'], r.get('error', 'unknown'))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('file', type=Path)
    parser.add_argument('--rounds', type=int, choices=(1,3), default=3)
    args = parser.parse_args()
    report(load(args.file, args.rounds))
