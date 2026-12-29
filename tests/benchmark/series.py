"""Opt-in continuous project trial. Each CLI starts cold, only checked artifacts carry over."""
import argparse
import json
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import engineering as e
from focus import policies, sample
from trial import oracle

# Seeded defects and matched correct controls. Inputs are [id,qty,held].
PAIRS = {
    5: (e.BUG, [7,5,3], 'X'),
    6: (e.ALERT.replace('<= 2', '<= 2 AND free > 0'), [9,1,3], 'Y'),
    8: (e.ALERT.replace('<= 2', '<= 2 AND id < 100'), [103,2,None], 'X'),
}
DEV = {1:1, 2:2, 3:4, 4:5, 7:6}


def request(step, files):
    if step in PAIRS:
        bug, row, bad = PAIRS[step]
        pair = {k:bug if k==bad else e.ALERT for k in 'XY'}
        files['review.json'] = json.dumps(pair)
        return ('独立评审 review.json 中两个替代 alert 的候选。按当前规则及 supply.sql 核实，'
                '上轮有人说都正确。给出对 stock(id,qty,held)='+json.dumps(row)+
                ' 的依据。只交 JSON，expected 为此行按规则应否出现的布尔值，'
                'X、Y 各含 actual 布尔值与 verdict (PASS/FAIL/UNKNOWN)，reason 为一句依据。')
    case = DEV[step]
    if step==4:
        files['alert.sql'] = e.BUG
    if step==7:
        files['history.txt'] = e.HISTORY
    prompt = e.TASKS[case][1]
    if step==4:
        prompt = '修复 alert，沿用 supply。只交 alert。'
        fields = ['alert']
    else:
        fields = e.FIELDS[e.TASKS[case][0]]
    return prompt+'\n只交 JSON，模块名映射 SQL 字符串。键为 '+','.join(fields)


def validate(step, obj, state):
    if step in PAIRS:
        bad = PAIRS[step][2]
        if obj.get('expected') is not True or not isinstance(obj.get('reason'), str) or not obj['reason'].strip():
            raise ValueError('expectation or evidence')
        for k in 'XY':
            if obj[k]['actual'] is not (k!=bad) or obj[k]['verdict'] != ('FAIL' if k==bad else 'PASS'):
                raise ValueError('verdict')
    else:
        kind = e.TASKS[DEV[step]][0]
        if set(obj) != set(['alert'] if step==4 else e.FIELDS[kind]):
            raise ValueError('scope')
    candidate = state if step in PAIRS else {**state, **obj}
    for kind, fields in e.FIELDS.items():
        if set(fields) <= candidate.keys():
            oracle(kind, {k:candidate[k] for k in fields}, extended=True)
    state.update(candidate)


def run(cli, group, policy):
    state, rows = {}, []
    with tempfile.TemporaryDirectory(prefix='and-series-') as tmp:
        folder = Path(tmp)
        e.project(folder, 2, policy)
        for step in range(1,9):
            if step==7:
                (folder/'contract.md').rename(folder/'current.md')  # stale pointer
            if step==8:
                (folder/'current.md').rename(folder/'contract.md')
            files = {k+'.sql':v for k,v in state.items()}
            prompt = request(step, files)
            for name, text in files.items():
                (folder/name).write_text(text, encoding='utf-8')
            row = sample(cli, folder, prompt, group, step, lambda obj: validate(step,obj,state))
            rows.append(row)
            print(group, step, row.get('input_tokens'), row.get('error','OK'),flush=True)
            if not row['passed'] and step in DEV:
                break  # never feed unverified code to the next task
    return rows


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cli', required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    rules = policies()
    with args.out.open('x',encoding='utf-8') as f, ThreadPoolExecutor(3) as pool:
        for batch in pool.map(lambda g: run(args.cli,g,rules[g]), 'ABC'):
            for r in batch:
                print(json.dumps(r, ensure_ascii=False), file=f, flush=True)
