"""4.0 paired E2 test. A fresh synthetic folder per independent trial."""
import argparse
import json
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import engineering as e
from trial import call, oracle

SLOT = '〈任务→权威入口〉'
NAV = '库存见contract.md。'
PROMPT = e.TASKS[2][1]+'\n只交 JSON，模块名映射 SQL 字符串。键为 available'


def policies():
    text = (e.HERE/'entry-v4.0.0.txt').read_text(encoding='utf-8').strip()
    if text.count(SLOT) != 1:
        raise ValueError('missing project slot')
    return dict(A='', B=e.policies()['C'], C=text.replace(SLOT, NAV), D=text.replace(SLOT, ''))


def observe(events, record):
    items = [v['item'] for v in events if v['type'] == 'item.completed']
    record['tools'] = [i.get('tool') for i in items if i['type']=='tool_call']
    record['commands'] = [dict(exit=i.get('exit_code'), chars=len(i.get('aggregated_output') or ''),
                               files=[f for f in ('contract.md','label.sql','checks.txt','AGENTS.md')
                                      if f in i.get('command','')])
                          for i in items if i['type']=='command_execution']
    record['turns'] = sum(v['type']=='turn.completed' for v in events)


def sample(cli, folder, prompt, group, step, check):
    result = dict(group=group, step=step, passed=False)
    calls = []
    try:
        reply = call(cli, folder, prompt, calls, observe)
        result['answer'] = e.parse(reply)
        check(result['answer'])
        result['passed'] = True
    except Exception as exc:
        result['error'] = type(exc).__name__
    if calls:
        result.update(calls[0])
    return result


def run(cli, group, policy, step):
    with tempfile.TemporaryDirectory(prefix='and40-') as d:
        e.project(Path(d), 2, policy)
        return sample(cli, Path(d), PROMPT, group, step, lambda x: oracle(2,x,extended=True))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cli', required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    rules = policies()
    with args.out.open('x',encoding='utf-8') as f, ThreadPoolExecutor(2) as pool:
        for step, order in enumerate(('ABCD','DCBA','CADB'),1):
            for r in pool.map(lambda g: run(args.cli,g,rules[g],step), order):
                print(json.dumps(r, ensure_ascii=False), file=f, flush=True)
                print(step,r['group'],r.get('input_tokens'),r.get('error','OK'),flush=True)


if __name__=='__main__':
    main()
