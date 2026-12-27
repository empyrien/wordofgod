"""Only after confirmation. Archive positions and statistics, keep all wording private.
python3 -B read_call.py RAW OUT PRIVATE_WORD_PATH
"""
from confirm_call import (qualifies,flag,raw_sets,scan,evaluate,PI,N,Path,
                         csv,sys,np,c,dump,log2)
from audit import inputs,t,RESEARCH
from functools import partial
from itertools import permutations
import gzip,json


def assessment(out):
    report=[]
    for q in csv.DictReader((out/'call-confirm.csv').open()):
        report.append({k:int(v)if v.isdigit()else v for k,v in q.items()})
    if not qualifies(report,'intact','four'):
        raise SystemExit('Confirmation failed. Other volumes stay closed.')
    return report[0]['lag']>=64,qualifies(report,'intact','eight')


def material(raw,labels,host):
    index=json.load(gzip.open(RESEARCH/'tablet-order/sequence/sequence-positions.json.gz'))['books']
    names,books,_,_=inputs(raw,False)
    seen=set()
    allbooks={}
    sources={}
    supply=[]
    for label,book in zip(names,books,strict=True):
        a=[];pins=[]
        k=0;last=None
        for (page,_,_),h in index[label]:
            if last is not None and page-last>4:
                assert book[k]is None
                k+=1
            last=page
            row=book[k];k+=1
            x=[]
            if row:
                assert row[0]==h
                s=[t.fold(z)for _,w in row[3]for z in w if z]
                shingles=t.shingles(s)
                if row[2]=='ar' and not t.dup(shingles,seen):x=s
                seen.update(shingles)
            a.append(x)
            pins.append((h,page))
        assert k==len(book)
        if label=='INBA34':
            assert a==host
            continue
        T=c.table(a,labels)
        size=sum(map(bool,T))
        use=size>=N
        supply.append(dict(volume=label,indexed=len(a),arabic=sum(map(bool,a)),
                           offered=size,starts=sum(map(len,T)),eligible=int(use)))
        if use:
            allbooks[label]=T
            sources[label]=a,pins
    return allbooks,sources,supply


def top(orders,lift,pi=PI):
    return max(((s,name,path)for name,F in orders.items()for s,path in [scan(F,pi,lift)]),key=lambda x:x[0])


def run(raw,out,words):
    require,robust=assessment(out)
    fit,host,_=raw_sets(raw)
    lift,skip=c.assoc(fit,1),c.assoc(fit,2)
    labels=c.choose_labels(fit)
    assert set(labels)==set(PI)
    books,sources,supply=material(raw,labels,host)
    dump(out/'call-volumes.csv',supply)
    if not books:
        print('No eligible volume.');return
    s,name,path=top(books,lift)
    if not path:
        print('No eligible path.');return
    F=books[name]
    starts=sum(sum(map(len,v))for v in books.values())
    net=s-log2(starts)
    winner=[F[i][v]for i,v in path]
    a,pins=sources[name]
    sites=[]
    for k,(i,v)in enumerate(path):
        h,p=pins[i]
        j=next(j for j,w in enumerate(a[i][:-1])if c.value(w)==v)
        assert a[i][j+1]==winner[k]
        sites.append(dict(step=k+1,volume=name,index=i+1,work=h,page=p,call=v,marker=j+1,
                          word=j+2,state=c.state(winner[k])))
    assert all(PI[sites[i-1]['state']]==sites[i]['call']for i in range(1,N))
    assert len(sites)==N
    dump(out/'call-positions.csv',sites)
    with words.open('x',encoding='utf-8')as f:
        for i,w in enumerate(winner,1):print(i,w,file=f)
    order=evaluate(winner,lift,skip,np.random.default_rng(27434),True)
    enough=flag(order)[1]
    lag=sum(c.bits(F,u,l,partial(skip,a),partial(lift,b))
            for (u,l),a,b in zip(path[2:],winner,winner[1:]))
    rank=sum(top(books,lift,q)[0]>=s-1e-10 for q in permutations(PI))
    print('volumes',len(books),'starts',starts,'map rank',rank,flush=True)
    rng=np.random.default_rng(27435)
    comparisons=[]
    for fn in [c.reorder,c.relabel]:
        ge=0
        for b in range(999):
            rotated={n:fn(H,rng)for n,H in books.items()}
            value=top(rotated,lift)[0]
            ge+=value>=s-1e-10
            comparisons.append(dict(draw=b+1,control=fn.__name__,maximum=round(value,7),
                              at_least=int(value>=s-1e-10)))
            if b%200==199:
                print(fn.__name__,b+1,flush=True)
                lift.cache_clear()
    dump(out/'call-banks.csv',comparisons)
    hits=[sum(v['at_least']for v in comparisons if v['control']==fn.__name__)
          for fn in (c.reorder,c.relabel)]
    passed=int(net>=10 and not any(hits)and rank==1 and enough and (not require or lag>=4.3))
    result=dict(volume=name,eligible_volumes=len(books),starts=starts,score=round(s,7),net=round(net,7),
                rank_through=rank,order_ge=hits[0],labels_ge=hits[1],lag=round(lag,7),
                lag_required=int(require),sensitive_eights=int(robust),**order,passed=passed)
    print({k:v for k,v in result.items()if len(k)>6 or k in ['net','score','lag','two_2','two_4','two_8']})
    dump(out/'call-evaluation.csv',[result])


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
