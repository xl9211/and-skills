"""Offline replay of the 4.0 pilot. Never execute recorded shell commands."""
import argparse
import json
import math
import sqlite3
from pathlib import Path
from statistics import median

from engineering import HERE
from series import DEV, validate
from trial import oracle


def load(file, series=False, routing=False):
    rows = [json.loads(line) for line in file.read_text(encoding='utf-8').splitlines()]
    expected = {(g,n) for g in ('ABC' if series else 'ABCD')
                for n in range(1,9 if series else 4)}
    actual = {(r['group'],r['step']) for r in rows}
    if routing:
        from routing import before
        expected = {(g,n,r) for g in 'CT' for n in (1,7) for r in (1,2,3)}
        actual = {(r['group'],r['step'],r['repeat']) for r in rows}
    if len(rows)!=len(expected) or actual!=expected:
        raise ValueError('missing or duplicate measurements; inspect partial run')
    states = {g:{} for g in 'ABC'}
    for r in sorted(rows,key=lambda x:x['step']):
        if type(r['passed']) is not bool or not math.isfinite(r['seconds']) or r['seconds']<0:
            raise ValueError('invalid measurement')
        if 'input_tokens' in r:
            if (r['turns']!=1 or any(type(r[k]) is not int or r[k]<0 for k in
                    ('input_tokens','output_tokens','cached_input_tokens'))
                    or r['cached_input_tokens']>r['input_tokens']):
                raise ValueError('invalid counters')
        ok = False
        if 'answer' in r:
            try:
                if routing:
                    validate(r['step'],r['answer'],before(r['step']))
                elif series:
                    validate(r['step'],r['answer'],states[r['group']])
                else:
                    oracle(2,r['answer'],extended=True)
                ok = True
            except (ValueError,KeyError,TypeError,AttributeError,sqlite3.Error):
                pass
        if ok != r['passed']:
            raise ValueError('verdict disagrees with replay')
        if series and r['step'] in DEV and not ok:
            raise ValueError('unfinished development sequence')
    return rows


def metrics(rows):
    n = sum(r['passed'] for r in rows)
    seconds = [r['seconds'] for r in rows]
    m = dict(attempts=len(rows), passed=n, seconds=round(sum(seconds),3),
             seconds_per_pass=round(sum(seconds)/n,3) if n else None,
             median_seconds=median(seconds), range_seconds=[min(seconds),max(seconds)])
    if all('input_tokens' in r for r in rows):
        totals = [r['input_tokens']+r['output_tokens'] for r in rows]
        cached = sum(r['cached_input_tokens'] for r in rows)
        commands = [c for r in rows for c in r['commands']]
        m.update(tokens=sum(totals), median_tokens=median(totals), range_tokens=[min(totals),max(totals)],
                 tokens_per_pass=round(sum(totals)/n,1) if n else None,
                 fresh=sum(totals)-cached, turns=sum(r['turns'] for r in rows),
                 tools=sum(len(r['tools']) for r in rows), commands=len(commands),
                 nonzero_or_unknown=sum(c['exit']!=0 for c in commands),
                 returned_chars=sum(c['chars'] for c in commands))
    return m


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--focus', type=Path, default=HERE/'focus-v4.0.0.jsonl')
    parser.add_argument('--series', type=Path, default=HERE/'series-v4.0.0.jsonl')
    parser.add_argument('--routing', type=Path, default=HERE/'routing-v4.0.0.jsonl')
    args = parser.parse_args()
    for sequence,file in ((False,args.focus),(True,args.series)):
        data = load(file,sequence)
        for group in sorted({r['group'] for r in data}):
            print(file.name,group,metrics([r for r in data if r['group']==group]))

    routes = load(args.routing,routing=True)
    for step in (1,7):
        for group in 'CT':
            batch = [r for r in routes if r['step']==step and r['group']==group]
            print(args.routing.name,step,group,metrics(batch))
