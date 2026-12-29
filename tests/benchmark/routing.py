"""Follow up on two expensive steps using identical frozen pre-change inputs."""
import argparse
import json
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import engineering as e
from focus import NAV, policies, sample
from series import request, validate

TARGETED = '展示列见 label.sql。库存口径见 contract.md，断链按现行决策定位，跳过归档。'


def before(step):
    state = {}
    for line in (e.HERE/'series-v4.0.0.jsonl').read_text(encoding='utf-8').splitlines():
        row = json.loads(line)
        if row['group']=='C' and row['step']<step:
            validate(row['step'],row['answer'],state)
    return state


def run(cli, step, group, repeat):
    state = before(step)
    policy = policies()['C']
    if group=='T':
        policy = policy.replace(NAV,TARGETED)
    with tempfile.TemporaryDirectory(prefix='and-routing-') as tmp:
        folder = Path(tmp)
        e.project(folder,2,policy)
        files = {k+'.sql':v for k,v in state.items()}
        if step==7:
            (folder/'contract.md').rename(folder/'current.md')
            request(6,files)
        prompt = request(step,files)
        for name,text in files.items():
            (folder/name).write_text(text,encoding='utf-8')
        row = sample(cli,folder,prompt,group,step,lambda obj: validate(step,obj,state))
        row['repeat'] = repeat
        return row


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cli', required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    jobs = [(step,g,r) for r in (1,2,3) for step in (1,7)
            for g in ('CT' if (step==1)==(r%2==1) else 'TC')]
    with args.out.open('x',encoding='utf-8') as f, ThreadPoolExecutor(2) as pool:
        for row in pool.map(lambda job: run(args.cli,*job),jobs):
            print(json.dumps(row,ensure_ascii=False),file=f,flush=True)
            print(row['step'],row['group'],row.get('input_tokens'),row.get('error','OK'),flush=True)
