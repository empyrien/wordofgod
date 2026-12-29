"""Autonomous equal-value word relay. No wording output.
python3 -B relay.py RAW OUT Ara|Per [variant_forms_dir|unmarked]
"""
import numpy as np
from page_words import Path,read,write,sys,defaultdict
from collections import Counter
import relay_proposal as m

N=m.L+m.M


def corpus(raw,out,lang,variant=''):
    tag={'Ara':'ar','Per':'fa'}[lang]
    meta={r['PIN']:r['Language']for r in read(raw/'catalog.csv')}
    order=sorted(read(raw/'records.csv'),key=lambda r:r['pin'])
    selected={};split={};ns=0
    for r in order:
        h=r['pin'];f=r['family']
        if f in selected or not h.startswith('BH')or tag!=r['lang']or lang!=meta[h]:continue
        selected[f]=h
        if int(r['paragraphs'])>=N:split[h]='test'
        else:
            ns+=1
            split[h]='fit'if ns%5 else 'plant'
    assert Counter(split.values())['test']=={'Ara':135,'Per':18}[lang]
    if variant=='unmarked':
        affected={r['work']for r in read(out/'apparatus.csv')}
        split={k:v for k,v in split.items()if k not in affected}
    root=Path(variant)if variant not in ('','unmarked')else raw
    docs=defaultdict(list)
    for s in (root/'forms.tsv').open():
        if s[:7]not in split:continue
        h,p,*w=s.split()
        x=m.words(' '.join(w))
        if x:docs[split[h]].append((h,int(p),x))
    for z in docs.values():z.sort()
    return docs


def setup(docs):
    m.lex=['']+sorted({y for z in docs.values()for _,_,w in z for y in w})
    m.V=len(m.lex)
    ix={w:i for i,w in enumerate(m.lex)}
    def asids(w):return np.array([ix[a]for a in w])
    z=docs['test']
    t=np.concatenate([np.append(0,asids(x))for _,_,x in docs['fit']])
    m.C=np.bincount(t,minlength=m.V)*1.
    m.T2=np.unique(m.H(t[:-1],t[1:]),return_counts=True)
    m.T3=np.unique(m.H(t[:-2],t[1:-1],t[2:]),return_counts=True)
    pick=np.array([m.look(m.T2,m.H(np.full(m.V,f),np.arange(m.V)))/m.C[f]for f in np.argsort(-m.C)[:40]])
    m.ROLE=np.where(pick.max(0)>0,pick.argmax(0),40)
    R=np.zeros((m.V,41));np.add.at(R,(t[:-1],m.ROLE[t[1:]]),1)
    base=(R.sum(0)+1)/(R.sum()+41)
    m.LIFT=np.log((R+10*base)/(R.sum(1,keepdims=True)+10)/base)
    m.TOK=np.concatenate([asids(x)for _,_,x in z])
    sizes=[len(x)for _,_,x in z]
    m.para=np.repeat(np.arange(len(z)),sizes)
    m.seq=np.repeat(np.unique([h for h,_,x in z],return_inverse=True)[1],sizes)
    m.sig=np.unique([''.join(sorted(m.LOAN.get(c,c)for c in w))for w in m.lex],return_inverse=True)[1]
    m.val=values(m.AB)
    assert np.all(m.val[1:]>0)
    m.strata=np.log2(np.bincount(m.TOK,minlength=m.V)+1).astype(int)*10+np.minimum([len(w)for w in m.lex],9)
    return [(h,p,asids(w))for h,p,w in docs['plant']if len(w)>=N+4]


def values(code):
    return np.array([sum(code[m.LOAN.get(c,c)]for c in w)for w in m.lex])


def alternate(kind,rng):
    if kind=='matched':
        x=np.lexsort((rng.random(m.V),m.strata))
        return m.val[x][np.argsort(np.argsort(m.strata,kind='stable'))]
    if kind=='letters':
        v=np.array(list(m.AB.values()))
        a=np.concatenate([rng.permutation(v[i:j])for i,j in [(0,9),(9,18),(18,28)]])
        return values(dict(zip(m.AB,a)))
    raise ValueError(kind)


def paths(tok,nxt,verify=False):
    # Same ranking as the submitted version, with the donor locations retained.
    n=len(tok)
    T=np.append(tok,0)
    P=np.tile(np.arange(n+1),(N,1))
    for i in range(1,N):P[i]=nxt[P[i-1]]
    live=P[-1]<n
    report={f'length{i}':int((P[i-1]<n).sum())for i in (1,2,3,5,8,10,14,18)}
    if not live.any():
        return dict(**report,finalists=0,opening='',score=-9.,tri=-9.),np.empty(0,dtype=int)
    # No scores involving the boundary marker can affect a living route.
    g=m.gain(T,T[nxt],T[nxt[nxt]])
    score=np.where(live,m.gain(T,T,T[nxt])[0]+g.sum(0)[P[:m.L-2]].sum(0),-np.inf)
    order=np.argsort(-score)[:live.sum()]
    best=order[np.sort(np.unique(P[m.L-1,order],return_index=True)[1])][:m.TOP]
    con=g[:,P[m.L-2:N-2][:,best]].mean(1)
    k=con.sum(0).argmax()
    i=best[k];pos=P[:,i]
    total,tri=con[:,k].sum(),con[1,k]
    if verify:
        ref=m.read(tok,nxt)
        assert np.allclose(ref[:2],[total,tri])and np.array_equal(ref[2],T[pos])and ref[3]==live.sum()
    return dict(**report,finalists=len(best),opening=float(score[i]),score=float(total),tri=float(tri)),pos


def role_transfer(tok,nxt):
    t=np.flatnonzero((nxt[:-1]<len(tok))&(m.C[tok]>=20))
    if not len(t):return dict(sources=0,pairs=0,roles=0,role=0.)
    left=tok[t];right=tok[nxt[t]-1]
    return dict(sources=len(np.unique(left)),pairs=len(np.unique(m.H(left,right))),
                roles=len(t),role=float(m.transfer(tok,nxt)))


def five(docs,q,nondonor=False):
    if not len(q):return 0
    words=tuple(m.lex[k]for k in q)
    keys={words[j:j+5]for j in range(len(words)-4)}
    hits=set()
    for part,rows in docs.items():
        if nondonor and part=='plant':continue
        for _,_,x in rows:
            for i in range(len(x)-4):
                w=tuple(x[i:i+5])
                if w in keys:hits.add(w)
    return len(hits)


def evaluate(docs,lang,out,prefix,draws=99):
    rng=np.random.default_rng({'Ara':108,'Per':109}[lang])
    result=[];pathsaved=[]
    for kind in ('abjad','same','further','matched','letters'):
        control=kind in ('matched','letters')
        for i in range(1,(draws if control else 1)+1):
            v=alternate(kind,rng)if control else np.arange(m.V)if kind=='same'else m.val
            link=m.links(m.TOK,v,same=kind=='same',shift=2 if kind=='further'else 0)
            alive=np.flatnonzero(link[:-1]<len(m.TOK))
            assert np.all((m.para[link[alive]]>m.para[alive])&(m.seq[link[alive]]==m.seq[alive]))
            row,pos=paths(m.TOK,link,not control)
            result.append(dict(language=lang,kind=kind,draw=i,**role_transfer(m.TOK,link),**row))
            if not control:
                print(kind,result[-1],flush=True)
                for j,x in enumerate(pos):
                    p=int(m.para[x]);h,k,_=docs['test'][p]
                    pathsaved.append(dict(kind=kind,index=j+1,work=h,paragraph=k,
                         position=int(x-np.searchsorted(m.para,p)+1),absolute=int(x)))
            if kind=='abjad':
                overlap=five(docs,m.TOK[pos])
            if control and i%20==0:print(kind,i,flush=True)
    write(out/(prefix+'-positions.csv'),pathsaved)
    write(out/(prefix+'-comparisons.csv'),result)
    summary=[]
    for kind in ('matched','letters'):
        z=[r for r in result if r['kind']==kind]
        t={}
        for name in ('role','score'):
            x=np.array([r[name]for r in z])
            t[name+'_ge']=int((x>=result[0][name]).sum())
            t[name+'_p']=(1+t[name+'_ge'])/(len(z)+1)
            t[name+'_mean']=float(x.mean());t[name+'_max']=float(x.max())
        delta=result[1]['role']-t['role_mean']
        share=(result[0]['role']-t['role_mean'])/delta if delta>0 else ''
        summary.append(dict(language=lang,comparison=kind,**t,share=share,any=sum(r['length18']>0 for r in z),
                          same_present=int(result[1]['length18']>0),
                          tri_pass=int(result[0]['tri']>result[1]['tri']and result[1]['length18']>0),
                          shared_fives=overlap))
    write(out/(prefix+'-summary.csv'),summary)
    return result


def source_counts(docs):
    return [dict(scope=part,works=len({h for h,p,w in z}),paragraphs=len(z),words=sum(len(w)for h,p,w in z))
            for part,z in sorted(docs.items())]


def run(raw,out,lang,variant=''):
    prefix='relay-'+lang+('-unmarked'if variant=='unmarked'else '-clean'if variant else '')
    docs=corpus(Path(raw),Path(out),lang,variant)
    sizes=source_counts(docs)
    write(Path(out)/(prefix+'-source.csv'),sizes)
    print(sizes,flush=True)
    setup(docs)
    evaluate(docs,lang,Path(out),prefix)


if __name__=='__main__':run(*sys.argv[1:])
