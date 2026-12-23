"""Independent offline checks. Add a path to the root of a replay to check source positions too."""
from pathlib import Path
import csv
import gzip
from hashlib import sha256
import json
import sys
from index_rows import folders, subset, here

archive=here/'trial'
collection="b88f73d7ab4c930bce8c21eb5061b28e4de85222d00b3d8001e4b1e2d757532c"
blinded="9486787c65d721baaf895152c6f122098ea7239b18f5c1a5c5e1138883bb00e3"
tables={
    "06-score":"01d7458ad026bc087e36be7ebe72ee7e1af8a41b5bab13d12c922e3ae4648c24",
    "07-author":"39a1df51d17918d221f666416f03f54f3f39bf5030e453fcf5df2745bbe1bd08",
    "plan-06-score":"c63f21393d348dd21e0a91aa9ec5ec7577c9d4efb714fe89040ff5a09fea217b",
    "short-06-score":"a926b5e0fcc8fd3bad611455511b5342bffd865f93a9d62a85a83363a067eadc",
}


def sha(p):
    return sha256(p.read_bytes()).hexdigest()


def load(p):
    return json.loads(p.read_bytes())


def prove(replay):
    if replay is not None:
        assert replay.is_dir() and not (replay/'08-reserve').exists()
    plan={}
    for name,alias in folders.items():
        p=archive/alias/'seal.json'
        s=load(p)
        key=s['run'],s['stage']
        assert key not in plan and s['changed']==[]
        plan[key]=sha(p)
        assert s['rests']['collection']==collection
        for file,h in s['programs'].items():
            assert sha(here/file)==h
        for group,pre in (("rests",s["run"]),("borrowed","primary")):
            for k,h in s[group].items():
                if k!='collection':
                    assert plan[pre,k]==h,(pre,k)
        if replay is not None:
            assert sha(replay/name/'seal.json')==sha(p),name
        for f,h in s['files'].items():
            if (p.parent/f).exists():
                assert sha(p.parent/f)==h
            if replay is not None:
                assert sha(replay/name/f)==h
    assert len(plan)==19
    assert plan['primary','plant']==blinded
    print("Verified",len(plan),"stage records, programs and dependencies.")
    for typ,key,n,prefix,prompts in (('cuts','02-cut-key',20,'ivcut','02-cut-prompts'),
                                    ('sort','09-sort-key',36,'ivread','09-sort-prompts')):
        root=archive/typ
        fixed=load(archive/key/'prompts.json')
        calls=load(root/'dispatch.json')
        assert set(calls)=={p.stem for p in root.glob(prefix+'*.json')}
        seen=set()
        for session,assignments in calls.items():
            log=load(root/(session+'.json'))
            assert len(log)==len(assignments)
            for a in assignments.values():
                file=a['sheet']
                assert file not in seen and file.endswith('.md')
                seen.add(file)
                r=log[file]
                assert r['model']=='claude-opus-5-6' and r['status']=='sealed' and not r['tools']
                assert r['prompt']==a['sha256']==fixed[file]
                answer=(root/'answers'/file).with_suffix('.json')
                assert sha(answer)==r['response'] and answer.stat().st_size==r['bytes']
                if replay is not None:
                    assert sha(replay/prompts/file)==fixed[file]
        files={str(p.relative_to(root/'answers').with_suffix('.md')) for p in (root/'answers').rglob('*.json')}
        assert seen==set(fixed)==files and len(seen)==n
        print(typ,n,"assigned sheets and first replies match.")
    report=load(archive/'11-report/report.json')
    assert not report['step_2_due'] and report['sorting']==load(archive/'10-sorted/result.json')
    refs=dict(zip(tables,[report['count'],report['author']]+report['beside']))
    assert len(report['beside'])==2
    for alias,h in tables.items():
        root=archive/alias
        d=load(root/'result.json')
        assert refs[alias]==d
        assert not d.get("reserve_unlocked")
        raw=gzip.decompress((root/'positions.csv.gz').read_bytes())
        assert sha256(raw).hexdigest()==h
        if replay is not None:
            assert raw==subset((replay/alias/'orders.csv').read_bytes())
        rows=list(csv.DictReader(raw.decode('utf8').splitlines()))
        assert len(rows)==len({r['id'] for r in rows})
        main=d['main']
        moving=[r for r in rows if r['can_move']=='1']
        yes=sum(int(x['in_step']) for x in moving)
        expected=sum(float(x['expected']) for x in moving)
        assert main['n']==len(moving) and main['in_step']==yes
        # expected in the CSV has six places, aggregate in the summary has three.
        assert abs(expected-main['expected'])<=0.0005+0.0000005*len(moving)
        assert abs((yes-expected)/len(moving)-main['gain'])<0.000001
        print(alias,len(rows),"scored,",yes,"of",len(moving),"movable, expected",round(expected,3))
    assert refs['06-score']['verdict']=='inconclusive'
    assert not any(refs['06-score']['planned_conditions'].values())
    assert load(archive/'cuts/cuts.json')['passed']==dict(Arabic=False,Persian=True)
    assert not any(r['able'] for r in report['sorting']['readers'].values())
    print("The reserve and the second reading remain closed.")


if __name__=='__main__':
    if not __debug__ or len(sys.argv)>2:
        raise SystemExit('Run with assertions enabled and at most one replay directory.')
    prove(Path(sys.argv[1]) if len(sys.argv)==2 else None)
