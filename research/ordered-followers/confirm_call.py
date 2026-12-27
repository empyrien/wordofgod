"""Fresh confirmation based on the fixed training and the refined order control.
python3 -B confirm_call.py RAW OUT    where OUT contains prior trial logs.
"""
from block_call import evaluate
from pair_call import (KINDS,permute,write,assess,scan,raw_sets,c,dump,sys,
                       Path,np,csv,choose,PI,N)
from collections import Counter

T=80

def flag(x):
    return (int(x['two_2']<=24 and x['two_4']<=49),
            int(x['two_2']<=24 and x['two_4']<=49 and x['two_8']<=49))


def qualifies(rows,cond,field):
    q=[r for r in rows if r['condition']==cond]
    assert [r['kind']for r in q]==list(KINDS)
    return q[0][field]>=64 and all(r[field]<=4 for r in q[1:(6 if field=='four'else 7)])


def trials(host,donor,meta,labels,out):
    previous=set()
    for part,n in [('length',40),('join',100)]:
        previous.update(r['family'] for r in csv.DictReader((out/f'call-{part}-trials.csv').open()))
        assert len(previous)==n
    for info,msg,start in choose(host,donor,meta,labels,previous,27431,T):
        rep=info['rep']
        assert info['family']not in previous
        r=np.random.default_rng([27432,rep])
        bad={k:permute(msg,q,r)for k,q in zip(KINDS[3:],(1,2,4,8),strict=True)}
        assert all(Counter(x)==Counter(msg)for x in bad.values())
        mask=r.random(N)>=.05
        for cond,keep in [('intact',np.ones(N,dtype=bool)),('loss',mask)]:
            D,target,count=write(host,msg,start,keep,labels)
            samples=[(D,count),(c.reorder(D,r),count),(c.relabel(D,r),count)]
            for m in bad.values():
                control,_,n=write(host,m,start,keep,labels)
                samples.append((control,n))
            for k,(kind,(F,n))in enumerate(zip(KINDS,samples,strict=True)):
                a=dict(**info,condition=cond,kind=kind,fit=n,placed=sum(keep[:n]))
                yield a,F,target,[rep,int(cond=='loss'),k]


def summarize(rows):
    report=[]
    for cond in ['intact','loss']:
        for k in KINDS:
            g=[r for r in rows if r['condition']==cond and r['kind']==k]
            assert len(g)==T
            z=dict(condition=cond,kind=k,n=len(g),complete=sum(r['fit']==N for r in g),
                   **{f:sum(r[f]for r in g)for f in ('detected','base','four','eight')},
                   first=sum(r['rank']==1 for r in g)if k=='prose'else '',
                   lag=sum(r['lag']>=4.3 for r in g)if k=='prose'else '')
            report.append(z)
    return report


def run(raw,out):
    fit,host,donor,meta=raw_sets(raw,True)
    labels=c.choose_labels(fit)
    assert set(labels)==set(PI)
    lift,skip=c.assoc(fit,1),c.assoc(fit,2)
    rows=[]
    for info,F,target,seed in trials(host,donor,meta,labels,out):
        main=info['kind']=='prose'
        stats=assess(F,target,lift,skip,np.random.default_rng([27433,*seed]),main)
        s,path=scan(F,PI,lift)
        if path:
            detail=evaluate([F[i][j]for i,j in path],lift,skip,np.random.default_rng([27434,*seed]),seed[0]==1)
            g,h=flag(detail)
            cut={key:detail[key]for key in ('two_2','two_4','two_8')}
        else:
            g=h=0
            cut=dict(two_2='',two_4='',two_8='')
        base=stats['both']if main else stats['detected']
        rows.append(dict(**info,**stats,**cut,base=base,four=g*base,eight=h*base))
        if len(rows)%(14*5)==0:
            dump(out/'call-confirm-trials.csv',rows)
            print('completed',seed[0],flush=True)
            lift.cache_clear();skip.cache_clear()
    assert len({r['family']for r in rows})==T
    report=summarize(rows)
    dump(out/'call-confirm.csv',report)
    for cond in ['intact','loss']:
        for field in ['four','eight']:
            print(cond,field,qualifies(report,cond,field))


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
