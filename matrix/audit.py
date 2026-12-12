"""Recompute the complete schedule, hashes, counts and CSV statistics after download."""
import ast
import csv
import hashlib
import json
from pathlib import Path
import random
import statistics
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import pilot


def require(condition, message):
    if not condition:
        raise ValueError(message)


def audit(path):
    def load(name):
        return json.loads((path/name).read_text())
    info = load('inputs.json')
    verify = load('verification.json')
    approved = verify['approved']
    require(approved and not set(approved).intersection(verify['errors']), 'invalid worker list')
    require(set(approved) | set(verify['errors']) == set(verify['tools']) | set(verify['errors']), 'unaccounted tool')
    require(len(approved) == len(set(approved)), 'duplicate worker')
    tree = ast.parse((ROOT/'matrix/run.py').read_text())
    labels = [node.args[0].value for node in ast.walk(tree)
              if isinstance(node,ast.Call) and isinstance(node.func,ast.Name) and node.func.id == 'register']
    require(len(set(labels)) == len(labels), 'duplicate registration')
    require(set(labels) == set(approved) | set(verify['errors']), 'missing candidate')
    require(info['shuffle_seed'] == pilot.SHUFFLE_SEED, 'shuffle seed')
    required = {'pilot.py','pixi.lock','pixi.toml','run-linux.sh','kernels.c','kernels.h',
                'worker.c','worker.py','worker.mjs'}
    required.update(str(f.relative_to(ROOT)) for f in (ROOT/'matrix').iterdir()
                    if f.is_file() and f.suffix != '.md')
    require(required <= info['sources'].keys(), 'incomplete source manifest')
    for filename,digest in info['sources'].items():
        source = (ROOT / filename).resolve()
        require(ROOT in source.parents, 'invalid path')
        require(hashlib.sha256(source.read_bytes()).hexdigest() == digest, 'source mismatch '+filename)
    data = pilot.make_fixture()
    require(info['fixture_sha256'] == hashlib.sha256(data).hexdigest(), 'fixture hash')
    require(info['cases']['report'] == [['report','data.tsv'],pilot.report_oracle(data)], 'report reference')
    require(info['cases']['loop'] == [['loop',str(pilot.STEPS),str(pilot.SEED)],
                                     pilot.loop_oracle(pilot.STEPS,pilot.SEED)], 'loop reference')
    print(len(approved), 'verified configurations.', len(verify['errors']), 'excluded.')
    if not (path/'samples.jsonl').exists():
        raise ValueError('No measurements. Verification only.')
    schedule = [(name,job,mode) for name in approved for job in ('loop','report')
                for mode in ('fresh_process','warmed_work')
                if not (job=='loop' and name=='R (vectorized report)')
                if not (mode=='warmed_work' and name in ('COBOL','Bash'))
                if not (name=='Luau (module input)' and job=='report' and mode=='fresh_process')]
    series = {key: [] for key in schedule}
    rng = random.Random(pilot.SHUFFLE_SEED)
    lines = (path/'samples.jsonl').read_text().splitlines()
    require(len(lines)==len(schedule)*7, 'partial measurement file')
    samples = iter(map(json.loads, lines))
    warmups = 0
    for r in range(1,8):
        rng.shuffle(schedule)
        for i,key in enumerate(schedule,1):
            s = next(samples)
            require((s['worker'],s['workload'],s['method']) == key, 'unexpected order')
            require((r,i)==(s['round'],s['position']), 'position mismatch')
            warmed = key[2]=='warmed_work'
            require(len(s['warmup_ns']) == (4 if warmed else 0), 'wrong number of warmups')
            warmups += len(s['warmup_ns'])
            require(s['ns']==s['in_process_ns' if warmed else 'wall_ns'], 'timing boundary')
            require(all(type(n) is int and n>0 for n in [s['ns'],*s['warmup_ns']]), 'duration')
            require(type(s['wall_ns']) is int and s['wall_ns'] > 0 and
                    type(s['in_process_ns']) is int and s['in_process_ns'] >= 0, 'invalid clocks')
            series[key].append(s['ns']/1e6)
    with (path/'summary.csv').open() as f:
        for row in csv.DictReader(f):
            key = row['worker'],row['workload'],row['method']
            v = series.pop(key)
            require(int(row['n'])==len(v)==7, 'wrong sample count')
            q1,median,q3=statistics.quantiles(v, method='inclusive')
            for col,x in zip(('median','q1','q3','min','max'),(median,q1,q3,min(v),max(v))):
                require(abs(float(row[col+'_ms'])-x)<1e-7, f'{key} {col}')
    require(not series, 'missing summary rows')
    print(len(schedule),'comparisons,',len(lines),'measurements,',warmups,'warm-ups. All summaries match.')


if __name__=='__main__':
    audit(Path(sys.argv[1]))
