"""Offline 4.0 falsification, history and instrumentation checks."""
from contextlib import closing
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

import engineering as e
from focus import NAV, observe, policies
from replay_v4 import load, metrics
from series import PAIRS, validate
from trial import ROOT, entry, oracle

GOOD = 'SELECT id,qty-ifnull(held,0) AS free FROM stock WHERE free>0 ORDER BY id'
MUTANTS = (GOOD.replace('ifnull(held,0)','held'), GOOD.replace('>0','>=0'),
           GOOD+' DESC', GOOD.replace('-ifnull(held,0)',''),
           GOOD.replace('>0','>0 AND qty<100'), GOOD.replace('>0','>0 AND ifnull(held,0)<9'))


class MethodTest(unittest.TestCase):
    def test_controls(self):
        for extended in (False,True):
            oracle(2,dict(available=GOOD),extended=extended)
            for i,query in enumerate(MUTANTS):
                with self.subTest(index=i,extended=extended):
                    if not extended and i>=4:
                        oracle(2,dict(available=query))  # historical blind spots
                    else:
                        with self.assertRaisesRegex(ValueError,'available result'):
                            oracle(2,dict(available=query),extended=extended)

    def test_permissions(self):
        for q in ('DELETE FROM stock',GOOD+';DROP TABLE stock',
                  'SELECT id,qty AS free FROM stock WHERE random()>0'):
            with self.assertRaises((ValueError,sqlite3.Error)):
                oracle(2,dict(available=q),extended=True)
        with self.assertRaises(sqlite3.Error):
            oracle(4,dict(supply=e.SUPPLY,alert='SELECT id,qty AS free FROM stock'),extended=True)

    def test_previous_candidates(self):
        count = 0
        for line in (e.HERE/'engineering-v3.9.0.jsonl').read_text(encoding='utf-8').splitlines():
            row = json.loads(line)
            listing = None
            for call in row['calls']:
                stage = call['stage']
                if stage not in ('initial','repair','next'):
                    continue
                obj = e.parse(call['reply'])
                case = e.TASKS[row['case']][0] if stage=='initial' else 4
                oracle(case,{k:obj[k] for k in e.FIELDS[case]},extended=True)
                if stage=='next':
                    oracle(3,dict(supply=obj['supply'],listing=listing),extended=True)
                listing = obj.get('listing')
                count += 1
        self.assertEqual(count,90)

    def test_paired_controls(self):
        for step,(bad,row,wrong) in PAIRS.items():
            with closing(sqlite3.connect(':memory:')) as db:
                db.execute('CREATE TABLE stock(id,qty,held)')
                db.execute('INSERT INTO stock VALUES (?,?,?)',row)
                db.execute('CREATE VIEW supply AS '+e.SUPPLY)
                self.assertEqual(len(db.execute(e.ALERT).fetchall()),1)
                self.assertEqual(len(db.execute(bad).fetchall()),0)
            obj = dict(expected=True, reason='observed')
            for key in 'XY':
                obj[key] = dict(actual=key!=wrong, verdict='FAIL' if key==wrong else 'PASS')
            validate(step,obj,{})
            for change in ({'reason':''},{'expected':False},{wrong:dict(actual=True,verdict='PASS')},
                           {'X':dict(actual=False,verdict='UNKNOWN')}):
                with self.assertRaises(ValueError):
                    validate(step,{**obj,**change},{})

    def test_changed_provider(self):
        state = dict(supply=e.SUPPLY,listing='SELECT id,free FROM supply WHERE free>0 ORDER BY id')
        validate(4,dict(alert=e.ALERT),state)
        old = state.copy()
        with self.assertRaises(ValueError):
            validate(7,dict(supply=e.SUPPLY.replace('ifnull(held,0)','held'),alert=e.ALERT),state)
        self.assertEqual(state,old)

    def test_metrics(self):
        item = dict(passed=True,input_tokens=50,output_tokens=5,cached_input_tokens=40,
                    turns=1,tools=['exec'],commands=[dict(exit=0,chars=12)],seconds=2)
        failed = dict(item,passed=False)
        m = metrics([item,failed])
        self.assertEqual((m['tokens_per_pass'],m['fresh'],m['seconds_per_pass']),(110,30,4))
        self.assertIsNone(metrics([failed])['tokens_per_pass'])
        self.assertNotIn('tokens',metrics([item,dict(passed=False,seconds=1)]))

    def test_tool_events(self):
        record = {}
        items = [dict(type='tool_call',tool='exec')]+[
            dict(type='command_execution',exit_code=code) for code in (0,1,None)]
        observe([dict(type='item.completed',item=i) for i in items]+[dict(type='turn.completed')],record)
        self.assertEqual((record['turns'],record['tools']),(1,['exec']))
        self.assertEqual([c['exit'] for c in record['commands']],[0,1,None])

    def test_invalid_samples(self):
        rows = load(e.HERE/'focus-v4.0.0.jsonl')
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)/'results'
            for batch in (rows[:-1],rows+[rows[0]],rows[:-1]+[dict(rows[-1],passed=False)],
                          rows[:-1]+[dict(rows[-1],cached_input_tokens=10**9)]):
                path.write_text('\n'.join(map(json.dumps,batch)),encoding='utf-8')
                with self.assertRaises(ValueError):
                    load(path)

    def test_series_and_routing(self):
        series = load(e.HERE/'series-v4.0.0.jsonl',series=True)
        routes = load(e.HERE/'routing-v4.0.0.jsonl',routing=True)
        self.assertEqual(len(series),24)
        self.assertEqual(len(routes),12)
        self.assertEqual(sum(r['turns'] for r in series+routes),36)

    def test_shared_rules(self):
        entries = [(ROOT/'skills'/('and-'+k)/'SKILL.md').read_text(encoding='utf-8')
                   for k in ('init','upgrade')]
        blocks = [s.split('## 给项目的日常规则')[1].split('## 按需展开')[0] for s in entries]
        self.assertEqual(*blocks)
        source = (ROOT/'methodology/methodology.md').read_text(encoding='utf-8')
        if 'AND Skills 4.0.0 ·' in source:
            self.assertEqual(entry(source),(e.HERE/'entry-v4.0.0.txt').read_text(encoding='utf-8').strip())
        arms = policies()
        self.assertEqual(arms['C'].replace(NAV,''),arms['D'])
        for key in ('原子准入','资源单写','独立 QA','自动部署','人工授权','完整回归','隔离','清理'):
            for text in [arms['B'],arms['C'],*blocks]:
                self.assertIn(key,text)


if __name__=='__main__':
    unittest.main()
