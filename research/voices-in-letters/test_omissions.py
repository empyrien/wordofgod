"""Run Claude's paired omission study.
PYTHONHASHSEED=112 python3 -B test_omissions.py RAW QURAN_JSON OUT
Outputs use zero-based letter offsets within a work, end exclusive.
"""
import json,sys,os
from collections import Counter
from pathlib import Path
from itertools import chain
from bisect import bisect_right
import omissions as m
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'nineteen-rivers'))
from test_roles import primary,fold,write,read


def quran(path):
    a=json.loads(path.read_text())
    z=[]
    for ch in a:
        for v in ch['verses']:
            tokens=[fold(x) for x in v['text'].split() if fold(x)]
            z.append((int(ch['id'])*1000+int(v['id']),tokens))
    assert len(z)==6236
    yield 'QU',None,'ar',z


def run(raw,qpath,out):
    assert os.environ.get('PYTHONHASHSEED')=='112'
    m.selftest()
    m.EXCLUDE.update(r['pin'] for r in read(raw/'records.csv') if r['family']=='BH01771')
    assert m.EXCLUDE=={'BH01771'}
    s=m.Corpus(chain(primary(raw),quran(qpath)))
    print('letters, words, works, index',len(s.X),len(s.W),len(s.meta),len(s.post),flush=True)
    print('records',Counter(r[0][:2] for r in s.meta),flush=True)
    tests,sites,summary,losses=[],[],[],[]
    def pos(i):
        k=bisect_right(s.W,i)-1
        w,f,low,hi=s.meta[s.wk[k]]
        assert low<=i<hi
        return w+'.'+str(s.par[k])+'@'+str(i-low)
    for key,quoters in [('main',('BH','BB')),('comparison',('AB',))]:
        def log(arm,x,z,y):
            e,le,b,lb=z
            assert s.ref(e-1)[0]==s.ref(e-le)[0] and s.ref(b)[0]==s.ref(b+lb-1)[0]
            tests.append(dict(series=key,arm=arm,quoter=pos(x-1),left=pos(e-le),
                              len_l=le,right=pos(b),len_r=lb,found=pos(y) if y else ''))
        def save(x,src,A,C):
            assert x==A[1] and s.meta[src][0]==s.ref(A[3])[0]
            sites.append(dict(series=key,quote=pos(A[0]),l=A[1]-A[0],join=pos(C[0]),r=C[1]-C[0],
                  source=pos(A[2]),begin=pos(A[3]),stop=pos(C[2]),size=C[2]-A[3],last=pos(C[3]-1)))
        result=m.run(s,quoters,log,save)
        a=result.pop('cases')
        g,n=result.pop('natural')
        b=result.pop('tally')
        h=result.pop('hits')
        print(key,result, (g,n),h,b,flush=True)
        for k,v in sorted(b.items()):losses.append(dict(series=key,reason=k,n=v))
        r=dict(series=key,**result,positive=g,halves=n,**{arm:h.get(arm,0) for arm in 'FRPN'})
        assigned=[v for v in tests if v['series']==key]
        assert len(assigned)==4*result['pairs']+n
        assert len(a)==sum(bool(v['found']) for v in assigned)
        summary.append(r)
    for nm,t in [('summary',summary),('sites',sites),('tests',tests),('losses',losses)]:
        if t:write(out/f'omitted-{nm}.csv',' '.join(t[0]),t)


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
