"""Propose pairs of runs using gap sizes without identifiers.
python3 -B page_gaps.py COMPILED_PAGE_NULL OUT
"""
import sys,json,gzip,subprocess
from itertools import combinations
from no_labels import Path,write,shuffle,runs,np

SOURCE=Path(__file__).resolve().parents[1]/'tablet-order/sequence/sequence-positions.json.gz'


def gaps():
    books=json.load(gzip.open(SOURCE))['books']
    return {k:np.diff([p[0]for p,_ in books[k]])for k in sorted(books)if k.startswith('INBA')}


def score(a,b):
    d=abs(a[:,None]-b[None,:])
    return np.where(d==0,2,np.where((d<=1)|(4*d<=np.maximum(a[:,None],b[None,:])),0,-4)).astype(np.int32)


def propose(g):
    for a,b in combinations(g,2):
        i,j,k,v=runs(score(g[a],g[b]))
        yield dict(a=a,b=b,i=i+1 if k else '',j=j+1 if k else '',links=k,entries=k+1 if k else 0,score=v)


def sample(prog,g,local,N=999):
    vals=np.unique(np.concatenate(list(g.values())))
    assert min(vals)>=0
    inp=[str(N+1),str(len(g)),*(str(len(x))for x in g.values()),str(len(vals))]
    inp.append(' '.join(map(str,score(vals,vals).ravel())))
    rng=np.random.default_rng(31844+int(local))
    draws={}
    for b,v in g.items():
        seed=int(rng.integers(2**50))
        orders=shuffle(len(v),20 if local else len(v),seed,N)
        draws[b]=np.vstack([v,v[orders]])
    dat=np.searchsorted(vals,np.column_stack(list(draws.values())))
    txt=' '.join(inp)+'\n'+'\n'.join(' '.join(map(str,z))for z in dat)+'\n'
    proc=subprocess.run([str(prog)],input=txt,text=True,capture_output=True,check=True)
    top=list(map(int,proc.stdout.split()))
    assert len(top)==N+1
    for t,best in enumerate(top[:3]):
        assert best==max(r['score']for r in propose({k:v[t]for k,v in draws.items()}))
    return np.array(top[1:])


def go(prog,out):
    g=gaps()
    rows=sorted(propose(g),key=lambda r:-r['score'])
    assert len(rows)==741
    print(len(g),sum(map(len,g.values())),rows[:5],flush=True)
    bg=[sample(prog.resolve(),g,l)for l in [False,True]]
    for r in rows:
        for q,u in zip(('global_p','local_p'),bg):
            r[q]=(1+int((u>=r['score']).sum()))/(len(u)+1)
        r['keep']=int(r['links']>0 and max(r['global_p'],r['local_p'])<=.01)
    write(out/'page-spans.csv',rows)
    write(out/'page-null.csv',[dict(draw=i+1,anywhere=a,local=b)for i,(a,b)in enumerate(zip(*bg))])
    print('retained',sum(r['keep']for r in rows))


if __name__=='__main__':go(*map(Path,sys.argv[1:]))
