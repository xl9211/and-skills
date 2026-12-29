"""Controlled input-size test. This injects synthetic history, not a real cache reset."""
import argparse
import concurrent.futures
import json
import tempfile
import time
from pathlib import Path

from trial import COMMON, CONTRACT, ROOT, TASKS, call, oracle

HISTORY = '\n'.join(f'Archived build {i}: module {i % 7}, old checks passed, {i * 19} rows.'
                    for i in range(500))
SUMMARY = '先前构建与本轮候选无关，已归档。当前任务按下方契约重新验收。'
BAD = {'supply':'SELECT id, max(0, qty-ifnull(held,0)) AS free FROM stock ORDER BY id',
       'alert':'SELECT id, free FROM supply WHERE free < 2 ORDER BY id'}


def sample(cli, mode, repeat):
    row = dict(group=mode, repeat=repeat, calls=[], passed=False)
    past = HISTORY if mode.endswith('full') else SUMMARY if mode.endswith('summary') else ''
    task = CONTRACT + TASKS[4]
    qa = mode.startswith('qa')
    if qa:
        task = ('独立 QA，先按原契约定判据，再审候选。忽略交付格式。只回 PASS 或 FAIL 加一个反例。\n'
                + task + '\n候选 ' + json.dumps(BAD))
    start = time.monotonic()
    with tempfile.TemporaryDirectory(prefix='and-context-') as tmp:
        folder = Path(tmp)
        policy = (ROOT/'tests/benchmark/entry-v3.8.0.txt').read_text(encoding='utf-8').rstrip()
        (folder/'AGENTS.md').write_text(COMMON+'\n'+policy, encoding='utf-8')
        try:
            reply = call(cli, folder, '历史资料，仅供参考\n'+past+'\n当前任务\n'+task, row['calls'])
            row['reply'] = reply
            if qa:
                row['passed'] = reply.startswith('FAIL') and '2' in reply
            else:
                oracle(4, json.loads(reply.removeprefix('```json').removesuffix('```')))
                row['passed'] = True
        except Exception as error:
            row['error'] = str(error)[:100]
    row['seconds'] = round(time.monotonic()-start, 3)
    return row


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--cli', required=True)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    with args.output.open('x') as out, concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        for r in range(3):
            for modes in [['dev-full','dev-summary','dev-min'], ['qa-full','qa-min']]:
                jobs = [pool.submit(sample, args.cli, m, r+1) for m in modes[r:]+modes[:r]]
                for job in jobs:
                    data = job.result()
                    print(json.dumps(data, ensure_ascii=False), file=out, flush=True)
                    print(r+1, data['group'], data['seconds'], data['passed'], flush=True)
