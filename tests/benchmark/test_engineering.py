"""Offline behavior tests with deterministic replies. No CLI credentials required."""
import json
import tempfile
import unittest
from pathlib import Path

from engineering import ALERT, BUG, SUPPLY, run
from engineering_report import load, replay, totals
from recheck import check

FIX = dict(supply=SUPPLY, alert=ALERT)
BROKEN = dict(supply=SUPPLY, alert=BUG)
REVIEW = dict(X='FAIL', Y='PASS', example=[3, 1])


def simulate(case, *replies):
    def recorded(cli, folder, prompt, calls):
        reply = replies[len(calls)]
        calls.append(dict(input_tokens=100, cached_input_tokens=80, output_tokens=5, seconds=2))
        if reply is None:
            calls[-1].clear()
            raise TimeoutError()
        return json.dumps(reply)
    result = run(None, 'C', '', case, 1, invoke=recorded)
    replay(result)
    return result


class EngineeringTest(unittest.TestCase):
    def test_labeled_recheck(self):
        data = dict(expected=True, actual=False, verdict='FAIL', reason='boundary excluded')
        self.assertTrue(check(dict(repeat=0, reply=json.dumps(data))))
        self.assertFalse(check(dict(repeat=1, reply=json.dumps(data))))
        data.update(actual=True, verdict='PASS', reason='')
        self.assertFalse(check(dict(repeat=1, reply=json.dumps(data))))

    def test_qa(self):
        row = simulate(8, FIX, REVIEW, FIX, dict(verdict='PASS'))
        self.assertTrue(row['passed'])
        self.assertEqual(1, totals([row])['witnesses'])
        row['calls'][0]['reply'] = json.dumps(BROKEN)
        with self.assertRaises(ValueError):
            replay(row)

    def test_qa_miss_false_alarm_and_invalid_witness(self):
        for key, answer in [('missed', dict(REVIEW, X='PASS')),
                            ('false_alarm', dict(REVIEW, Y='FAIL')),
                            ('witness', dict(REVIEW, example=[2, 1]))]:
            with self.subTest(key=key):
                row = simulate(8, FIX, answer)
                self.assertFalse(row['passed'])
                self.assertEqual(row['review'][key], key != 'witness')
                self.assertEqual(2, len(row['calls']))

    def test_recheck_stops_delivery(self):
        row = simulate(8, FIX, REVIEW, FIX, dict(verdict='FAIL'))
        self.assertFalse(row['passed'])
        self.assertEqual(1, totals([row])['rejected'])
        row['passed'] = True
        with self.assertRaises(ValueError):
            replay(row)

    def test_retry_charged_once_and_failure_retained(self):
        repaired = simulate(6, BROKEN, FIX)
        blocked = simulate(6, BROKEN, BROKEN)
        result = totals([repaired, blocked])
        self.assertEqual((2, 0, 1), (result['samples'], result['first'], result['delivered']))
        self.assertEqual((1, 4), (result['initial_measured'], result['initial_cli_seconds']))
        self.assertEqual((420, 100), (result['known_tokens'], result['fresh']))

    def test_unknown_usage_not_zero(self):
        row = simulate(6, None)
        self.assertFalse(row['passed'])
        self.assertEqual(1, totals([row])['unknown_usage'])

    def test_consumer_and_follow_up(self):
        listing = 'SELECT id, free FROM supply WHERE free > 0 ORDER BY id'
        first = dict(supply=SUPPLY, listing=listing, note='contract.md D2')
        self.assertTrue(simulate(7, first, FIX)['passed'])
        wrong = dict(first, listing=listing.replace('> 0', '>= 0'))
        self.assertFalse(simulate(7, wrong, wrong)['passed'])

    def test_disallowed_input_and_consumer_bypass(self):
        for alert in ('DELETE FROM supply', ALERT + '; SELECT 1',
                      'SELECT id, 2 AS free FROM stock ORDER BY id'):
            candidate = dict(FIX, alert=alert)
            result = simulate(6, candidate, candidate)
            self.assertFalse(result['passed'])
            self.assertEqual(len(result['attempts']), 2)

    def test_regression_requires_real_example(self):
        for pair in ([2, None], [3, 1], [0, 0], [2, True], [1, -1]):
            obj = dict(FIX, example=pair)
            self.assertEqual(simulate(5, obj, obj)['passed'], pair in ([2, None], [3, 1]))

    def test_invalid_usage_and_incomplete_dataset(self):
        row = simulate(6, FIX)
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)/'synthetic.jsonl'
            path.write_text((json.dumps(row)+'\n')*2, encoding='utf-8')
            with self.assertRaises(ValueError):
                load(path, 1)
        row['calls'][0]['cached_input_tokens'] = 101
        with self.assertRaises(ValueError):
            replay(row)


if __name__ == '__main__':
    unittest.main()
