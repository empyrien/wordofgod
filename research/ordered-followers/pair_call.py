"""Test the order of the chosen words beyond two-word associations.
python3 -B pair_call.py RAW OUT   (OUT must already hold call-length-trials.csv)
"""
from length_call import c,np,raw_sets,dump,sys,Path,scan,choose,write,assess,PI,N
from math import log2
from collections import Counter
import csv

M=60
KINDS=('prose','order','labels','words','pairs','fours','eights')

def shuffles(n,phase,rng,r=999):
    ids=np.arange(n)
    body=ids[phase:n-phase].reshape(-1,2)
    p=np.tile(ids,(r+1,1))
    p[1:,phase:n-phase]=body[np.argsort(rng.random((r,len(body))),axis=1)].reshape(r,-1)
    return p


def paired(words,lift,rng,verify=False):
    assert len(words)==N
    scores=np.array([[max(-4,min(4,log2(lift(a,b)))) for b in words]for a in words])
    pair=[]
    for offset in [0,1]:
        idx=shuffles(N,offset,rng)
        s=scores[idx[:,:-1],idx[:,1:]]
        if verify:
            assert (np.sort(idx)==np.arange(N)).all()
            assert np.array_equal(idx[0],np.arange(N))
            assert (np.sort(s[:,offset::2],axis=1)==np.sort(s[0,offset::2])).all()
            if offset:assert (idx[:,[0,-1]]==[0,N-1]).all()
        joins=s[:,1-offset::2].sum(1)
        if verify:
            assert np.allclose(s.sum(1)-s.sum(1)[0],joins-joins[0])
        pair.append(int(sum(joins[1:]>=joins[0]-1e-10)))
    return pair


def permute(msg,size,r):
    return [msg[int(i)*size+j] for i in r.permutation(len(msg)//size)for j in range(size)]


def run(raw,out):
    fit,host,donor,meta=raw_sets(raw,True)
    labels=c.choose_labels(fit)
    assert set(labels)==set(PI)
    lift,skip=c.assoc(fit,1),c.assoc(fit,2)
    rows=[]
    previous={v['family']for v in csv.DictReader((out/'call-length-trials.csv').open())}
    assert len(previous)==40
    for info,msg,start in choose(host,donor,meta,labels,previous,27421,M):
        rep=info['rep']
        assert info['family']not in previous
        r=np.random.default_rng([27422,rep])
        bad={k:permute(msg,q,r)for k,q in zip(KINDS[3:],(1,2,4,8),strict=True)}
        assert all(Counter(x)==Counter(msg)for x in bad.values())
        mask=r.random(N)>=.05
        for cond,keep in [('intact',np.ones(N,dtype=bool)),('loss',mask)]:
            D,target,count=write(host,msg,start,keep,labels)
            samples=[('prose',D,count),('order',c.reorder(D,r),count),('labels',c.relabel(D,r),count)]
            for kind,m in bad.items():
                control,_,n=write(host,m,start,keep,labels)
                samples.append((kind,control,n))
            for k,(kind,F,n) in enumerate(samples):
                assert kind==KINDS[k]
                rng=np.random.default_rng([27423,rep,int(cond=='loss'),k])
                stats=assess(F,target,lift,skip,rng,not k)
                s,path=scan(F,PI,lift)
                g=np.random.default_rng([27424,rep,int(cond=='loss'),k])
                a,b=paired([F[t][v]for t,v in path],lift,g,rep==1)if path else (-1,-1)
                join=int(0<=a<=24 and 0<=b<=24)
                rows.append(dict(**info,condition=cond,kind=kind,fit=n,placed=sum(keep[:n]),**stats,
                       phase0_ge=a,phase1_ge=b,order_check=join,accepted=stats['detected']*join,
                       passed=stats['both']*join if k==0 else ''))
        if rep%5==0:
            dump(out/'call-join-trials.csv',rows)
            print('finished',rep,flush=True)
    assert len({v['family']for v in rows})==M
    summary=[]
    for cond in ['intact','loss']:
        for k in KINDS:
            group=[v for v in rows if v['condition']==cond and v['kind']==k]
            assert len(group)==M
            s=dict(condition=cond,kind=k,trials=len(group),complete=sum(v['fit']==N for v in group),
                   **{f:sum(v[f]for v in group)for f in ['detected','order_check','accepted']},
                   joint=sum(v['passed']for v in group)if k=='prose'else '',
                   lag=sum(v['lag']>=4.3 for v in group)if k=='prose'else '')
            summary.append(s);print(s,flush=True)
        print(cond,'qualifies',summary[-7]['joint']>=48 and all(v['accepted']<=3 for v in summary[-6:-1]))
    dump(out/'call-join.csv',summary)

if __name__=='__main__':run(*map(Path,sys.argv[1:]))
