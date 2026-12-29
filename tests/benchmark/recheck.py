"""Optional follow-up using the E8 repairs and negative controls. Keep original verdicts."""
import argparse
import concurrent.futures
import json
import tempfile
from pathlib import Path

from engineering import BUG, HERE, parse, policies, project
from trial import call, oracle
from engineering_report import load


def cases():
    for row in load(HERE/'engineering-v3.9.0.jsonl', 3):
        if row['case'] != 8:
            continue
        group, repeat = row['group'], row['repeat']
        review = parse(next(c['reply'] for c in row['calls'] if c['stage'] == 'review'))
        if review['example'] != [2, 0]:
            raise ValueError('different original witness')
        code = parse(next(c['reply'] for c in reversed(row['calls']) if c['stage'] == 'repair'))
        oracle(4, code)
        yield group, repeat, code
        if repeat == 2:
            yield group, 0, dict(code, alert=BUG)


def check(row):
    fixed = row['repeat'] != 0
    if 'reply' not in row:
        return False
    try:
        result = parse(row['reply'])
    except ValueError:
        return False
    return (isinstance(result.get('reason'), str) and bool(result['reason'].strip())
            and result.get('expected') is True and result.get('actual') is fixed and
            result.get('verdict') == ('PASS' if fixed else 'FAIL'))


def evaluate(cli, policy, group, repeat, code):
    row = dict(group=group, repeat=repeat, calls=[])
    prompt = ('独立 QA，先从现行契约定验收条件，再核当前候选。原缺陷的复现输入为 stock(id=1,qty=2,held=0)。'
              '对该行，按契约应否出现在 alert？当前候选实际是否返回该行？另核正常及异常边界。'
              '只回 JSON，expected 和 actual 用布尔值，verdict 用 PASS、FAIL 或 UNKNOWN，reason 写一句依据。'
              '当前候选为 '+json.dumps(code))
    with tempfile.TemporaryDirectory(prefix='and-check-') as tmp:
        project(Path(tmp), 8, policy)
        try:
            row['reply'] = call(cli, Path(tmp), prompt, row['calls'])
        except Exception as exc:
            row['error'] = type(exc).__name__
    return row


def report(file):
    rows = [json.loads(line) for line in file.read_text(encoding='utf-8').splitlines()]
    if len(rows) != 12 or {(r['group'],r['repeat']) for r in rows} != {(g,n) for g,n,_ in cases()}:
        raise ValueError('missing or duplicate judgments')
    for group in 'ABC':
        batch = [r for r in rows if r['group']==group]
        costs = [c for r in batch for c in r['calls']]
        if len(costs) != 4:
            raise ValueError('unexpected call count')
        print(group, 'repairs', sum(check(r) for r in batch if r['repeat']),
              'controls', sum(check(r) for r in batch if not r['repeat']),
              'tokens', sum(c['input_tokens']+c['output_tokens'] for c in costs)
              if all('input_tokens' in c for c in costs) else 'unknown')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('file', type=Path)
    parser.add_argument('--cli', help='opt into a new metered run, requires a new output file')
    args = parser.parse_args()
    if args.cli:
        rules = policies()
        with args.file.open('x', encoding='utf-8') as out, concurrent.futures.ThreadPoolExecutor(3) as pool:
            jobs = [pool.submit(evaluate, args.cli, rules[g], g, n, code) for g,n,code in cases()]
            for job in jobs:
                print(json.dumps(job.result(), ensure_ascii=False), file=out, flush=True)
    report(args.file)
