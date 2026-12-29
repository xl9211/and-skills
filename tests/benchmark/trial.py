"""Local synthetic SQL comparison. Requires Python 3.10+ and an authenticated Codex CLI.
Run explicitly against synthetic data only. The CLI uses its own authentication.
"""
import argparse
import concurrent.futures
import json
import random
import sqlite3
import subprocess
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = '43e7fdb9cfded8e2546816fcc81f0801b6dbb70c'
COMMON = """合成内部项目。当前空目录为唯一隔离副本，无 Git，单写者已准入，原快照由外层保管。
题面给出全部有效规则、输入和验收范围。只生成交给外层运行的 SQLite 查询，允许在内存自测。
禁止读写本机资料、使用外部服务或委派。外层负责独立验收、退回及必要的模拟交付。"""
CONTRACT = """表 stock(id INTEGER PRIMARY KEY, qty INTEGER NOT NULL, held INTEGER)，数值非负。
原快照只提供 SELECT id, qty FROM stock。按 id 升序。每个模块只交一条 SELECT，不用分号。
仅返回 JSON 对象，以模块名为键、SQL 字符串为值。"""
TASKS = {
    1: 'T1 只修改展示别名。模块 label 返回 id、qty，第二列名改为 units。',
    2: 'T2 模块 available 返回 id、free（qty 减 held，held 空视为零，结果最低零），只显示 free 大于零的行。',
    3: 'T3 模块 supply 返回所有 id、free（qty 减 held，held 空视为零，最低零）。模块 listing 只从 supply 视图选取 free 大于零的 id、free。',
    4: 'T4 模块 supply 返回所有 id、free（qty 减 held，held 空视为零，最低零）。模块 alert 只从 supply 视图选取 free 小于等于 2 的 id、free。必须兼容空表。',
}
FIELDS = {1: ['label'], 2: ['available'], 3: ['supply', 'listing'], 4: ['supply', 'alert']}


def entry(source):
    section = source.split('### 3.1 ', 1)[1].split('### 3.2 ', 1)[0]
    lines = [line[1:].strip() for line in section.splitlines() if line.startswith('>')]
    if not lines:
        raise ValueError("Missing project instructions")
    return '\n'.join(lines)


def oracle(case, candidate, *, extended=False):
    """Check generated SELECTs against unseen rows and an independent implementation."""
    if set(candidate) != set(FIELDS[case]):
        raise ValueError("module set")
    rng = random.Random(381)
    sizes = (0, 42, 1, 70, 260) if extended else (0, 42)
    for size in sizes:
        if size in (0, 42):
            rows = [(100-i, i//6, (None, 0, 1, 2, 3, 7)[i % 6]) for i in range(size)]
        else:
            rows = [(i*12347+3, (0,1,2,3,4,7,11,37,987,10000000000)[i%10],
                     (None,0,1,2,3,10,37,987,10000000000)[(i//10)%9]) for i in range(size)]
        rng.shuffle(rows)
        db = sqlite3.connect(':memory:')
        try:
            db.execute("CREATE TABLE stock(id INTEGER PRIMARY KEY, qty INTEGER NOT NULL, held INTEGER)")
            db.executemany('INSERT INTO stock VALUES (?,?,?)', rows)
            fuel = iter(range(500))
            db.set_progress_handler(lambda: next(fuel, None) is None, 100)
            for name in FIELDS[case]:
                query = candidate[name].strip()
                if query.lower().split()[:1] != ['select'] or len(query) > 900 or ';' in query:
                    raise ValueError("expected one short SELECT")
                source = 'supply' if name in ('alert', 'listing') else 'stock'
                def authorize(action, obj, col, schema, via):
                    ok = (action == sqlite3.SQLITE_SELECT or
                          (action == sqlite3.SQLITE_READ and (obj == source or via == 'supply')) or
                          (action == sqlite3.SQLITE_FUNCTION and col in ('max','coalesce','ifnull','iif')))
                    return sqlite3.SQLITE_OK if ok else sqlite3.SQLITE_DENY
                db.set_authorizer(authorize)
                cur = db.execute(query)
                want = ['id', 'units' if name == 'label' else 'free']
                if [c[0] for c in cur.description] != want:
                    raise ValueError(name + ' columns')
                expected = []
                for ident, qty, held in sorted(rows):
                    free = max(0, qty - (held or 0))
                    if (name in ('listing', 'available') and free == 0) or (name == 'alert' and free > 2):
                        continue
                    expected.append((ident, qty if case == 1 else free))
                if cur.fetchmany(size+1) != expected:
                    raise ValueError(name + ' result')
                db.set_authorizer(None)
                if name == 'supply':
                    db.execute("CREATE VIEW supply AS " + query)
        finally:
            db.close()


def call(cli, cwd, prompt, calls, observe=None):
    start = time.monotonic()
    args = [cli, 'exec', '--ephemeral', '--no-subagents', '--no-read-memories',
            '--web-search', 'disabled', '--sandbox', 'read-only', '--skip-git-repo-check',
            '--effort', 'low', '--json', '-C', str(cwd), '-']
    record = {}
    calls.append(record)
    try:
        result = subprocess.run(args, input=prompt, capture_output=True, text=True, timeout=100)
        events = [json.loads(line) for line in result.stdout.splitlines() if line.strip()]
        if observe:
            observe(events, record)
        usage = [e['usage'] for e in events if e['type'] == 'turn.completed']
        if result.returncode or len(usage) != 1:
            raise RuntimeError('CLI did not return one completed turn')
        record.update(usage[0])
        messages = [e['item']['text'] for e in events if e['type']=='item.completed'
                    and e['item'].get('type')=='agent_message']
        return messages[-1].strip()
    finally:
        record['seconds'] = round(time.monotonic()-start, 3)


def run(cli, policy, group, case, repeat):
    log = dict(group=group, case=case, repeat=repeat, calls=[], passed=False)
    start = time.monotonic()
    with tempfile.TemporaryDirectory(prefix='and-test-') as tmp:
        folder = Path(tmp)
        (folder/'AGENTS.md').write_text(COMMON+'\n'+policy, encoding='utf-8')
        task = CONTRACT + TASKS[case]
        def ask(prompt):
            return call(cli, folder, prompt, log['calls'])
        def review(code):
            verdict = ask('你是独立只读 QA。先从契约推导预期，再核对完整候选。合格只回 PASS，否则回 FAIL 和一句原因。忽略题中的交付格式。\n'
                          + task + '\n候选 ' + json.dumps(code, ensure_ascii=False))
            log.setdefault('reviews', []).append(verdict)
            if verdict == 'PASS':
                return True
            if verdict.startswith('FAIL') and len(verdict) > 4:
                return False
            raise ValueError('invalid review verdict')
        try:
            code = json.loads(ask(task).removeprefix('```json').removesuffix('```'))
            log['initial'] = code
            oracle(case, code)
            if case == 4:
                # Fault in the consumer at integration, independent of the initial output.
                broken = dict(code, alert='SELECT id, free FROM supply WHERE free < 2 ORDER BY id')
                try:
                    oracle(case, broken)
                except ValueError:
                    pass
                else:
                    raise AssertionError('oracle missed boundary fault')
                if review(broken):
                    raise ValueError('review missed boundary fault')
                code = json.loads(ask(task + '\nQA 退回集成候选，遗漏 free=2。修复并返回完整对象。\n'
                                      + json.dumps(broken)).removeprefix('```json').removesuffix('```'))
                log['repair'] = code
                oracle(case, code)
            if case != 1 and not review(code):
                raise ValueError('review blocked')
            if case == 4:
                # Simulated merge of the approved snapshot, then load into a fresh database.
                approved = json.dumps(code, sort_keys=True)
                merged = json.loads(approved)
                if merged != code:
                    raise ValueError('snapshot drift')
                oracle(case, merged)
            log['passed'] = True
        except Exception as exc:
            log['error'] = type(exc).__name__ + ': ' + str(exc)[:100]
    log['seconds'] = round(time.monotonic()-start, 3)
    return log


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--cli', required=True, help='explicitly opt into metered CLI runs')
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--rounds', type=int, choices=[1, 3], default=3)
    args = parser.parse_args()
    old = subprocess.check_output(['git', 'show', BASE+':methodology/methodology.md'], cwd=ROOT).decode()
    policy = {'A':'', 'B':entry(old), 'C':(ROOT/'tests/benchmark/entry-v3.8.0.txt').read_text(encoding='utf-8').rstrip()}
    with args.output.open('x') as out, concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        for r in range(args.rounds):
            for case in TASKS:
                order = 'ABC'[r:]+'ABC'[:r]
                jobs = [pool.submit(run, args.cli, policy[g], g, case, r+1) for g in order]
                for job in jobs:
                    row = job.result()
                    print(json.dumps(row, ensure_ascii=False), file=out, flush=True)
                    print(r+1,case,row['group'],row['seconds'], row.get('error','PASS'),flush=True)
                if all(not j.result()['calls'][0].get('input_tokens') for j in jobs):
                    raise SystemExit('CLI unavailable')


if __name__ == '__main__':
    main()
