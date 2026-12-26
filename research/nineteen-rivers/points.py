"""Score literal readings by hand. Coordinates measured in original pixels.
python3 -B points.py OUTPUT
"""
from pathlib import Path
import sys
from springs import read,write
HERE=Path(__file__).resolve().parent/'list'


def cases():
    rows=read(HERE/'points.csv')
    assert len(rows)==20
    yield 'Paris',rows
    h=read(HERE/'hands.csv')
    r=read(HERE/'other-points.csv')
    assert [v['id'] for v in h]==[v['id'] for v in r]
    joined=[{**x,**y} for x,y in zip(h,r)]
    for src in ['P','A','F']:
        group=[x for x in joined if (x['frame'][0] if x['frame'][0] in 'AF' else 'P')==src]
        assert len(group)==10
        yield src,group


def main(out):
    results=[]
    for name,rows in cases():
        control=[r for r in rows if r['known']!='?']
        target,=[r for r in rows if r['known']=='?']
        for i in range(1,4):
            k=f'reader{i}'
            good=[r for r in control if r[k]==r['known']]
            errors=' '.join(r['id'] for r in control if r[k]!=r['known'])
            passed=5*len(good)>=4*len(control) and {r['known'] for r in good}==set('نشظ')
            results.append(dict(source=name,reader=i,known=len(control),correct=len(good),
                           wrong=errors,abstain=sum(r[k]=='?' for r in control),target=target['id'],
                           reading=target[k],qualified=int(passed)))
            print(name,i,len(good),len(control),target[k],passed,errors)
    out.mkdir(exist_ok=True,parents=True)
    write(out/'point-scores.csv',' '.join(results[0]),results)


if __name__=='__main__':main(Path(sys.argv[1]))
