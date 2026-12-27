"""Two first-stage qualifications. See syntax-plan.md. No external libraries beyond NumPy.
python3 -B syntax.py RAW OUT
"""
import syntax_proposal as s
from insertion_archive import Path,sys,write,read,np,positions,letters,defaultdict,Counter
from functools import cache

norm=cache(letters)


def load(raw,out):
    items=read(out/'insertion-sites.csv')
    meta={r['pin']:r for r in read(raw/'records.csv')}
    names={r[k]for r in items for k in ('long','short')}
    banned={meta[h]['family']for h in names}|{'BH08436','BH02402'}
    language={r['PIN']:r['Language']for r in read(raw/'catalog.csv')}
    selected={}
    for h,r in sorted(meta.items()):
        if not h.startswith('BH')or r['family']in banned or r['lang']!='ar'or language[h]!='Ara':continue
        selected.setdefault(r['family'],h)
    assert not set(selected)&banned
    selected=set(selected.values());text=defaultdict(dict)
    for line in (raw/'forms.tsv').open():
        if line[:7]in names or line[:7]in selected:
            h,p,*w=line.split()
            text[h][int(p)]=[y for word in w if(y:=norm(word))]
    cal={};train=[]
    for h in sorted(selected):
        pars=list(text[h].values());length=sum(map(len,pars))
        kept=[s.toks(' '.join(w))for w in pars if len(w)>3]
        assert all(len(w)>3 for w in kept)
        if length>=700:cal[h]=kept
        elif length:train.append(kept)
    assert len(train)==3956 and len(cal)==88
    sites={}
    for arm in ['short','long']:
        v=defaultdict(list)
        for r in positions(items,arm)[0]:
            a,b,n,l,u=[int(r[k])for k in ['word','other_word','n','left','right']]
            a-=1;b-=1
            x=text[r['long']][int(r['pl'])]
            d=text[r['long']][int(r['other_p'])]
            z=[s.toks(' '.join(w))for w in (x[a-l:a],x[a:a+n],x[a+n:a+n+u],d[b:b+n])]
            assert list(map(len,z))==[l,n,u,n]
            v[r['volume']].append(z)
        sites[arm]={k:tuple(zip(*g))for k,g in v.items()if len(g)>2}
    return train,cal,sites


def allocate(cal,vs,exact):
    length={h:sum(map(len,w))for h,w in cal.items()}
    available=set(cal)
    size=lambda x:sum(len(t)+3 for t in x[1])+2*s.K
    for v,bank in sorted(vs.items(),key=lambda z:(-len(z[1][1]),-size(z[1]),z[0])):
        need=size(bank);n=len(bank[1])
        c=[(length[h],h)for h in available if length[h]>need and (not exact or len(cal[h])>=n)]
        if not c:
            yield v,n,need,'',[],0
            continue
        h=min(c)[1];available.remove(h)
        par=cal[h][:n];extra=0
        if len(par)<n:
            assert not exact
            for o in sorted(cal):
                if o==h:continue
                par+=cal[o][:n-len(par)];extra+=1
                if len(par)==n:break
        assert len(par)==n
        yield v,n,need,h,par,extra


def judge(data,ref,seed):
    rng=np.random.default_rng(seed)
    ix=rng.integers(0,len(data),(9999,len(data)))
    denom=ref[ix].sum(axis=1);safe=denom>0
    # Keep negative denominators in the diagnostic as in the proposal.
    ratio=data[ix].sum(axis=1)[denom!=0]/denom[denom!=0]
    lo,hi=np.quantile(ratio,[.05,.95]) if len(ratio)else (-np.inf,np.inf)
    return float(lo),float(hi),int((~safe).sum())


def calibrate(cal,vs,edge,arm,kind,seed):
    rng=np.random.default_rng(27215)
    s.rng=np.random.default_rng(seed)
    detail=[]
    for v,n,need,h,par,extra in allocate(cal,vs,kind=='exact'):
        line=dict(arm=arm,kind=kind,volume=v,n=n,need=need,control=h,extra=extra)
        if h:
            L,X,R,D=vs[v]
            F=s.cut_like([w for p in cal[h]for w in p],X,L)
            H=(X[0],)+R[:-1]
            scrambled=[par[i]for i in rng.permutation(n)]
            assert len(F)==n and all(len(t)>=4 for t in F)
            line.update(host=s.gain(X,H),d=s.gain(D,H),positive=s.gain(F,F),
                        adverse=s.gain(par,par),random=s.gain(scrambled,scrambled))
        detail.append(line)
    chosen=[r for r in detail if r['control']]
    a,b,c,d,e=[np.array([z[k]for z in chosen])for k in ('host','d','positive','adverse','random')]
    h,hd,u=s.pval(a),s.pval(a-b),s.pval(c)
    lo,hi,z=judge(d,c,seed+10);lo2,hi2,z2=judge(e,c,seed+20)
    enough=len(chosen)>=10 and (kind=='exact'or len(chosen)==len(vs))
    good=enough and edge>=.7 and h<=.01 and hd<=.05 and u<=.01 and hi<.5 and z<=499
    if kind=='all':good=good and hi2<.5 and z2<=499
    summary=dict(arm=arm,kind=kind,seed=seed,edge=edge,pool=len(vs),used=len(chosen),
        n=sum(r['n']for r in chosen),host=h,over_D=hd,positive=u,positive_sum=c.sum(),adverse_sum=d.sum(),
        lo=lo,hi=hi,unstable=z,random_sum=e.sum(),lo2=lo2,hi2=hi2,unstable2=z2,passed=int(good))
    return summary,detail,c


def exact_tail(x):
    # Enumerate every whole-volume reversal exactly, as a separate audit.
    sums=np.array([0.0])
    for y in x:sums=np.concatenate([sums+y,sums-y])
    return float((sums>=x.sum()-1e-9).mean())


def run(raw,out):
    train,cal,sites=load(raw,out)
    s.cal=list(cal.values())
    s.SEEN={hash(tuple(p[i:i+4]))for w in train for p in w for i in range(len(p)-3)}
    print('training',len(train),len(s.SEEN),flush=True)
    s.W,s.C=s.learn(train)
    edge=s.complete()
    print('edge',edge,flush=True)
    for arm,values in sites.items():
        print(arm,'supported',[(t,sum(int(bool(h))for _,_,_,h,_,_ in allocate(cal,values,t)))for t in (0,1)],flush=True)
    summary=[];rows=[]
    for j,(arm,values)in enumerate(sites.items()):
        checks=[]
        for k,kind in enumerate(('exact','all')):
            r,detail,ref=calibrate(cal,values,edge,arm,kind,271140+j*100+k)
            checks.append(r['passed']);summary.append(r);rows+=detail
            print(r,flush=True)
        if not all(checks):continue
        x,d=[np.array([s.gain(values[t['volume']][i],values[t['volume']][i])for t in detail])for i in (1,3)]
        lo,hi,unstable=judge(x,ref,r['seed']+30)
        p,over=s.pval(x),s.pval(x-d)
        for t,actual,control in zip(detail,x,d,strict=True):t.update(actual=actual,companion=control)
        r.update(exact_forward=exact_tail(x),exact_over=exact_tail(x-d),actual_sum=x.sum(),
                 control_sum=d.sum(),proportion=x.sum()/ref.sum(),wins=int((x>0).sum()))
        r.update(archive=p,over=over,archive_lo=lo,archive_hi=hi,unstable3=unstable,
                 positive_reading=int(p<=.005 and over<=.05 and lo>.5 and unstable<=499))
    write(out/'syntax-controls.csv',summary)
    write(out/'syntax-books.csv',rows)


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
