"""Run the matrix auditor on a small synthetic schedule, without installing any SDKs."""
from contextlib import redirect_stdout
import csv
import hashlib
import io
import json
from pathlib import Path
import random
import tempfile
import unittest
from unittest.mock import patch

from matrix import audit
import pilot


class AuditTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name).resolve()
        self.output = root / 'out'
        self.output.mkdir()
        (root/'matrix').mkdir()
        for name in ('pilot.py','pixi.lock','pixi.toml','run-linux.sh','kernels.c',
                     'kernels.h','worker.c','worker.py','worker.mjs'):
            (root/name).touch()
        labels = ['Test','Bash','COBOL','Luau (module input)','R (vectorized report)']
        (root/'matrix/run.py').write_text(''.join(f'register({name!r})\n' for name in labels))
        sources = {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
                   for p in root.rglob('*') if p.is_file()}
        data = b'03\t-000100\n'
        patches = [patch.object(audit,'ROOT',root),patch.object(pilot,'make_fixture',return_value=data),
                   patch.object(pilot,'STEPS',17)]
        for item in patches:
            item.start()
            self.addCleanup(item.stop)
        cases = {'loop': [['loop','17',str(pilot.SEED)],pilot.loop_oracle(17,pilot.SEED)],
                 'report': [['report','data.tsv'],pilot.report_oracle(data)]}
        self.info = dict(sources=sources,cases=cases,fixture_sha256=hashlib.sha256(data).hexdigest(),
                         shuffle_seed=pilot.SHUFFLE_SEED)
        self.verification = dict(approved=labels,tools={k:{} for k in labels},errors={})
        schedule = [(label,job,mode) for label in labels for job in cases
                    for mode in ('fresh_process','warmed_work')
                    if not (label in ('Bash','COBOL') and mode=='warmed_work')
                    if not (label=='Luau (module input)' and job=='report' and mode=='fresh_process')
                    if not (label=='R (vectorized report)' and job=='loop')]
        self.rows = []
        self.summary = [['worker','workload','method','n','median_ms','q1_ms','q3_ms','min_ms','max_ms']]
        for key in schedule:
            self.summary.append([*key,7,4,2.5,5.5,1,7])
        rng = random.Random(pilot.SHUFFLE_SEED)
        for r in range(1,8):
            rng.shuffle(schedule)
            for i,(label,job,mode) in enumerate(schedule,1):
                fresh = mode == 'fresh_process'
                ns = r*1000000
                self.rows.append(dict(worker=label,workload=job,method=mode,round=r,position=i,
                                      ns=ns,wall_ns=ns if fresh else 6*ns,in_process_ns=ns//2 if fresh else ns,
                                      warmup_ns=[] if fresh else [ns]*4))

    def check(self):
        out = self.output
        (out/'verification.json').write_text(json.dumps(self.verification))
        (out/'inputs.json').write_text(json.dumps(self.info))
        (out/'samples.jsonl').write_text(''.join(json.dumps(row)+'\n' for row in self.rows))
        with (out/'summary.csv').open('w') as f:
            csv.writer(f).writerows(self.summary)
        with redirect_stdout(io.StringIO()):
            audit.audit(out)

    def test_complete(self):
        self.check()

    def test_partial(self):
        self.rows.pop()
        with self.assertRaisesRegex(ValueError,'partial'):
            self.check()

    def test_order(self):
        self.rows[0],self.rows[1] = self.rows[1],self.rows[0]
        with self.assertRaisesRegex(ValueError,'order'):
            self.check()

    def test_clock(self):
        self.rows[0]['ns'] += 1
        with self.assertRaisesRegex(ValueError,'boundary'):
            self.check()

    def test_median(self):
        self.summary[1][4] = 99
        with self.assertRaisesRegex(ValueError,'median'):
            self.check()

    def test_missing_source(self):
        del self.info['sources']['worker.c']
        with self.assertRaisesRegex(ValueError,'incomplete source'):
            self.check()

    def test_incorrect_output(self):
        self.info['cases']['report'][1][3][1] += 1
        with self.assertRaisesRegex(ValueError,'report reference'):
            self.check()


if __name__ == '__main__':
    unittest.main()
