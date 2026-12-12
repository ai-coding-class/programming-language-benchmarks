import ast
import json
import unittest
from audit import verify_rows
from oracles import MILLION
from protocol import ROOT, SEED, STEPS, cases, parse, schedule, timeout_for


class Checks(unittest.TestCase):
    def test_bad_answers(self):
        for answer in (STEPS[10**9], [[0, 0], [1, -40]], MILLION):
            row = json.dumps([9,answer])
            self.assertEqual(parse(row, answer), [9])
            bad = json.loads(row)
            if isinstance(answer, int):
                bad[1] += 1
            elif answer == MILLION:
                bad[1][1] += 2**32
            else:
                bad[1][1][1] += 1
            with self.assertRaises(ValueError):
                parse(row+'\n'+json.dumps(bad), answer, 2)
        self.assertEqual(parse('33 0 0 1 -40', [[0,0],[1,-40]]), [33])
        with self.assertRaises(ValueError):
            parse('33 0 1 1 -40', [[0,0],[1,-40]])
        with self.assertRaises(ValueError):
            parse('0 3', 3)

    def test_schedule(self):
        tree = ast.parse((ROOT/'matrix/run.py').read_text())
        labels = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
                  and isinstance(n.func,ast.Name) and n.func.id=='register']
        for mode, rounds in [('rehearse',1),('measure',7)]:
            inputs = cases(mode, [[42,-123]])
            rows = []
            for r, pos, (name,job,method) in schedule(labels,mode):
                repeats = 5 if method=='warmed_work' else 1
                rows.append(dict(round=r,position=pos,worker=name,workload=job,method=method,
                    wall_ns=99,ns=9 if repeats==5 else 99,warmup_ns=[9]*(repeats-1),in_process_ns=9,
                    stdout=(json.dumps([9,inputs[job][1]])+'\n')*repeats,
                    timeout_s=timeout_for(name,job),load=dict(load_average_1_5_15m=[1,2,3])))
            self.assertEqual(len(rows),262*rounds)
            self.assertEqual(len(verify_rows(iter(rows),labels,mode,inputs)),262)
            for wrong in (rows[:-1],rows+[rows[0]],list(reversed(rows)),
                          [dict(rows[0],ns=-1),*rows[1:]], [dict(rows[0],stdout="3 123"),*rows[1:]]):
                with self.assertRaises(ValueError):
                    verify_rows(iter(wrong), labels,mode,inputs)


if __name__ == '__main__':
    unittest.main()
