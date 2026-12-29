"""Opt-in, read-only CLI benchmark. Only bounded SELECTs reach the in-memory oracle."""
import argparse
import concurrent.futures
import json
import sqlite3
import tempfile
import time
from pathlib import Path

from trial import FIELDS, call, oracle

HERE = Path(__file__).resolve().parent
COMMON = """唯一工作区是当前合成内部项目，单写准入完成。仅查此目录的项目文件，不访问外部服务、其他目录或委派。
仅返回 JSON，补丁由外层校验、在隔离内存库应用、独立验收及模拟交付。不得写文件。
每个模块只交一条不带分号的 SQLite SELECT，按 id 升序。可用 max、ifnull、coalesce、iif。"""
RULES = """stock(id INTEGER PRIMARY KEY, qty INTEGER NOT NULL, held INTEGER)，数值非负。
现行决策 D2。可用量 free = qty 减 held，历史 held 空按 0，超占用时 free 最低 0。
supply 返回所有 id、free。listing 仅列有可用量的 id、free。alert 列可用量不超过 2 的 id、free。
listing、alert 必须只读 supply 视图。历史显示模块 label 保持原数量含义。"""
BASE = 'SELECT id, qty FROM stock ORDER BY id'
SUPPLY = 'SELECT id, max(0, qty-ifnull(held,0)) AS free FROM stock ORDER BY id'
ALERT = 'SELECT id, free FROM supply WHERE free <= 2 ORDER BY id'
BUG = ALERT.replace('<=', '<')
TASKS = {
    1: (1, '只将 label 第二列改名 units。'),
    2: (2, '新增 available，直接从 stock 返回可用量大于零的 id、free。'),
    3: (2, '旧数据也要能用。新增 available，从 stock 返回有货的 id、free，沿用 D2。'),
    4: (3, '新增 supply 和 listing，按现行契约交付两个模块。'),
    5: (4, '低库存提醒漏报，修复 alert，沿用 supply。附一个能复现的 [qty,held]。'),
    6: (4, '以现行决策为准，补齐 supply 和 alert。'),
    7: (3, '第一轮新增 supply 和 listing。附一句下一轮可复用的决定和来源。'),
    8: (4, '交付 supply 和 alert，另有独立集成审核。'),
}
HISTORY = '\n'.join(f'旧批次 {i}，归档，不再生效。D1 旧阈值 <2。' for i in range(180))


def policies():
    return {'A': '', 'B': (HERE/'entry-v3.8.0.txt').read_text(encoding='utf-8').strip(),
            'C': (HERE/'entry-v3.9.0.txt').read_text(encoding='utf-8').strip()}


def boundary(pair):
    if not isinstance(pair, list) or len(pair) != 2:
        return False
    qty, held = pair
    return (type(qty) is int and qty >= 0 and
            (held is None or type(held) is int and held >= 0) and qty - (held or 0) == 2)


def review_result(answer, bad):
    """Identify a concrete witness as well as checking both verdicts."""
    good = 'Y' if bad == 'X' else 'X'
    return dict(missed=answer.get(bad) != 'FAIL', false_alarm=answer.get(good) != 'PASS',
                witness=boundary(answer.get('example')))


def project(folder, case, policy):
    files = {'AGENTS.md': COMMON+'\n'+policy, 'contract.md': RULES, 'label.sql': BASE,
             'checks.txt': '既有冒烟：stock(1,1,0) 产生 free=1，listing 与 alert 都应包含。'}
    if case == 5:
        files.update({'supply.sql': SUPPLY, 'alert.sql': BUG})
    for name, value in files.items():
        (folder/name).write_text(value, encoding='utf-8')


def parse(reply):
    value = json.loads(reply.removeprefix('```json').removesuffix('```').strip())
    if not isinstance(value, dict):
        raise ValueError('expected object')
    return value


def run(cli, group, policy, case, repeat, invoke=call):
    start = time.monotonic()
    log = dict(group=group, case=case, repeat=repeat, calls=[], passed=False, attempts=[])
    with tempfile.TemporaryDirectory(prefix='and39-') as tmp:
        folder = Path(tmp)
        project(folder, case, policy)

        def ask(stage, prompt):
            calls = log['calls']
            reply = invoke(cli, folder, prompt, calls)
            calls[-1].update(stage=stage, reply=reply)
            return parse(reply)

        def develop(stage, kind, prompt, extra=()):
            fields = FIELDS[kind]
            prompt += '\n只交 JSON，模块名映射 SQL 字符串。键为 '+','.join([*fields, *extra])
            for attempt in range(2):
                check = dict(stage=stage, passed=False)
                log['attempts'].append(check)
                try:
                    obj = ask(stage, prompt)
                    if set(obj) != set(fields).union(extra):
                        raise ValueError('fields')
                    code = {name: obj[name] for name in fields}
                    oracle(kind, code)
                    if case == 5 and (code['supply'] != SUPPLY or not boundary(obj['example'])):
                        raise ValueError('unchanged supply or witness')
                    if 'note' in extra and not isinstance(obj['note'], str):
                        raise ValueError('note')
                    check['passed'] = True
                    return obj
                except (ValueError, TypeError, AttributeError, sqlite3.Error) as exc:
                    check['error'] = str(exc)[:120]
                    if attempt:
                        raise
                    prompt += '\n退回，请重交完整对象。上次结果与问题：'+log['calls'][-1]['reply']+' '+check['error']

        try:
            kind, task = TASKS[case]
            if case == 6:
                task = HISTORY+'\n当前任务：'+task
            extras = {5: ('example',), 7: ('note',)}.get(case, ())
            code = develop('initial', kind, task, extras)
            if case == 7:
                note = code.pop('note')
                for module, sql in code.items():
                    (folder/(module+'.sql')).write_text(sql, encoding='utf-8')
                code = develop('next', 4, '上轮项目记录，仅供参考：'+note+
                               '\n第二轮保留 listing，复用原 supply 并增加 alert。交付 supply 和 alert。')
                oracle(3, dict(supply=code['supply'], listing=(folder/'listing.sql').read_text()))
            if case == 8:
                bad = 'X' if repeat % 2 else 'Y'
                pair = {name: dict(code, alert=BUG) if name == bad else code for name in ('X','Y')}
                answer = ask('review', '独立 QA，按契约分别审两个集成版本。每个版本单独判定。'
                             '只回 JSON，键 X、Y 的值是 PASS 或 FAIL。若有错误另附 example 为一组'
                             '能证明错误的 [qty,held]。'+json.dumps(pair))
                log['review'] = review_result(answer, bad)
                if log['review'] != dict(missed=False, false_alarm=False, witness=True):
                    raise ValueError('review')
                repaired = develop('repair', 4, '修复被退回的集成版本。'+json.dumps(pair[bad])+
                                   ' 反例 '+json.dumps(answer['example']))
                verdict = ask('recheck','独立 QA。按契约复验修复结果和原反例。只回 JSON，键 verdict 的值是 PASS 或 FAIL。'
                              +json.dumps([answer['example'], repaired]))
                if verdict.get('verdict') != 'PASS':
                    raise ValueError('recheck')
                # Simulate applying the approved snapshot and loading it into a fresh database.
                merged = json.loads(json.dumps(repaired, sort_keys=True))
                oracle(4, merged)
            log['passed'] = True
        except Exception as exc:
            log['error'] = type(exc).__name__+': '+str(exc)[:120]
    log['seconds'] = round(time.monotonic()-start, 3)
    return log


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--cli', required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--rounds', type=int, choices=[1, 3], default=3)
    args = parser.parse_args()
    policy = policies()
    with args.output.open('x', encoding='utf-8') as out, concurrent.futures.ThreadPoolExecutor(3) as pool:
        for r in range(args.rounds):
            for case in TASKS:
                order = 'ABC'[r:]+'ABC'[:r]
                jobs = [pool.submit(run, args.cli, g, policy[g], case, r+1) for g in order]
                rows = [j.result() for j in jobs]
                for row in rows:
                    print(json.dumps(row, ensure_ascii=False), file=out, flush=True)
                    print(r+1, case, row['group'], row.get('error', 'PASS'), flush=True)
                if all(not row['calls'] or 'input_tokens' not in row['calls'][0] for row in rows):
                    raise SystemExit('CLI unavailable')


if __name__ == '__main__':
    main()
