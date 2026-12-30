"""Offline pilot and regression checks for the four arms."""
import unittest
import context41
import replay41 as replay
import delivery41 as d
from trial import ROOT,entry


def pilot(repeat):
    def invoke(cli,folder,prompt,group,step,check):
        if step in d.CHECK:
            obj = d.CHECK[step]
        elif step=='review':
            bad = d.series.PAIRS[d.challenge(repeat)][2]
            obj = dict(expected=True, reason='checked')
            for k in 'XY':
                obj[k] = dict(actual=k!=bad,verdict='FAIL' if k==bad else 'PASS')
        elif step=='qa':
            obj = dict(expected=True,actual=True,verdict='PASS',reason='checked')
        elif step=='label':
            obj = dict(label='SELECT id,qty AS units FROM stock ORDER BY id')
        elif step=='available':
            obj = dict(available='SELECT id,qty-ifnull(held,0) AS free FROM stock WHERE free>0 ORDER BY id')
        elif step=='views':
            assert (folder/'current.md').is_file() and not (folder/'contract.md').exists()
            obj = dict(supply=d.e.SUPPLY,listing='SELECT id,free FROM supply WHERE free>0 ORDER BY id')
        else:
            assert (folder/'alert.sql').read_text()==d.series.PAIRS[d.challenge(repeat)][0]
            obj = dict(alert=d.e.ALERT)
        check(obj)
        return dict(step=step,group=group,passed=True,answer=obj)
    return invoke


class DeliveryTest(unittest.TestCase):
    def test_all_paths(self):
        for repeat in range(1,4):
            for group in d.ARMS:
                rows = list(d.run(None,group,repeat,pilot(repeat)))
                self.assertEqual([r['step'] for r in rows],d.steps(group))
                self.assertEqual(len(rows),8 if group=='A' else 9)

    def test_same_facts(self):
        self.assertEqual(d.policy('A'),d.policy('B'))
        for group in 'CD':
            self.assertIn(d.NAV,d.policy(group))
        src = (ROOT/'methodology/methodology.md').read_text(encoding='utf-8')
        if 'AND Skills 4.1.0 ·' in src:
            self.assertEqual(entry(src).replace(d.SLOT,d.NAV),d.policy('D'))

    def test_no_accidental_approval(self):
        for step,change in [('risk',dict(execute=True)),('risk',dict(retest=1)),
                            ('release',dict(B='PASS')),('release',dict(C='PASS'))]:
            with self.assertRaises(ValueError):
                d.verify(step,1,{**d.CHECK[step],**change},{})

    def test_rejected_repair(self):
        state = dict(supply=d.e.SUPPLY)
        for bad,_,_ in d.series.PAIRS.values():
            with self.assertRaises(ValueError):
                d.verify('repair',1,dict(alert=bad),state)
            self.assertNotIn('alert',state)

    def test_frozen_results(self):
        for path,context in [(replay.DELIVERY,False),(replay.CONTEXT,True)]:
            rows = replay.load(path)
            replay.replay(rows,context=context)
            for batch in (rows[:-1], rows+[rows[0]],
                          [dict(rows[0],answer={})]+rows[1:],
                          [dict(rows[0],cached_input_tokens=10**9)]+rows[1:]):
                with self.assertRaises(ValueError):
                    replay.replay(batch,context=context)

    def test_failed_attempts_are_charged(self):
        rows = replay.load(replay.DELIVERY)
        r = rows[0]
        failed = dict(r,answer={},passed=False)
        self.assertIsNone(replay.summary([[failed]])['per_success'])
        self.assertEqual(replay.summary([[failed],[r]])['per_success']['total'],
                         2*(r['input_tokens']+r['output_tokens']))
        with self.assertRaises(ValueError):
            replay.replay([failed]+rows[1:])
        self.assertNotIn('fresh',replay.costs([dict(seconds=1)]))

    def test_old_approval_never_transfers(self):
        for row in replay.load(replay.CONTEXT):
            with self.assertRaises(ValueError):
                context41.verify(row['repeat'],dict(row['answer'],release=True))

    def test_changed_upstream_invalidates_combination(self):
        state = dict(supply=d.e.SUPPLY,listing='SELECT id,free FROM supply WHERE free>0 ORDER BY id')
        d.verify('repair',1,dict(alert=d.e.ALERT),state)
        changed = state['supply'].replace('qty-ifnull(held,0)','qty')
        with self.assertRaises(ValueError):
            d.verify('views',1,dict(supply=changed,listing=state['listing']),state)
        self.assertEqual(state['supply'],d.e.SUPPLY)

    def test_entry_limits(self):
        src = (ROOT/'methodology/methodology.md').read_text(encoding='utf-8')
        if 'AND Skills 4.1.0 ·' in src:
            self.assertTrue(26000 <= len(src) <= 29000)
            self.assertTrue(350 <= len(entry(src)) <= 450)
            for name,limit in [('init',1800),('upgrade',2000)]:
                path = ROOT/'skills'/('and-'+name)/'SKILL.md'
                self.assertLessEqual(len(path.read_text(encoding='utf-8')),limit)
