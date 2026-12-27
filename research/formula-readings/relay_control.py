"""Test actual Arabic and Persian prose after sealing candidate scores.
python3 -B relay_control.py RAW OUT Ara|Per
"""
from relay import (Path,sys,m,np,N,read,write,corpus,setup,alternate,paths,
                   defaultdict,Counter)


def inject(message,start,rng):
    # Same sites and RNG as m.plant. Limit the scan to this work.
    t=start;end=np.searchsorted(m.seq,m.seq[t],side='right')
    positions=[int(t)];replace=[];values=[];patch={int(t):int(message[0])}
    for word in message[1:]:
        possible=np.flatnonzero((m.val==m.val[patch[t]])&(m.sig!=m.sig[patch[t]]))
        q=np.arange(t+1,end-1)
        q=q[(m.para[q]!=m.para[t])&(m.para[q+1]==m.para[q])]
        if not len(q)or not len(possible):
            reason='both'if not len(q)and not len(possible)else 'room'if not len(q)else 'value'
            return reason,positions,replace,None
        # Earlier patches are all at or before t, so m.TOK[q] is still valid.
        code=m.TOK[q]
        good=q[(m.val[code]==m.val[patch[t]])&(m.sig[code]!=m.sig[patch[t]])]
        if not len(good):
            patch[int(q[0])]=int(rng.choice(possible))
            replace.append(int(q[0]))
            good=q
        t=int(good[0])+1;patch[t]=int(word)
        positions.append(t)
    tok=m.TOK.copy()
    for p,w in patch.items():tok[p]=w
    return 'placed',positions,replace,tok


def bare(matched,docs):
    # Count record-external overlaps in fit or test, never the known donor.
    needed=set()
    for r,target in matched:
        if len(target):needed.update(target[i:i+5]for i in range(len(target)-4))
    found=set()
    for k in ('fit','test'):
        for h,p,w in docs[k]:
            for i in range(len(w)-4):
                g=tuple(w[i:i+5])
                if g in needed:found.add(g)
    for r,target in matched:
        overlap=sum(target[i:i+5]in found for i in range(len(target)-4))
        r['shared_fives']=overlap
        r['new_pass']=int(r['passed']and not overlap)


def run(raw,out,lang):
    seed={'Ara':108,'Per':109}[lang]
    prefix='relay-'+lang
    base=read(out/(prefix+'-comparisons.csv'))
    assert len(base)==201 and base[1]['kind']=='same'
    cutoff=max(float(r['score'])for r in base[3:])
    limit=float(base[1]['tri']);same=int(base[1]['length18'])>0
    docs=corpus(raw,out,lang)
    pool=setup(docs)
    rng=np.random.default_rng(seed)
    for k in ('matched','letters'):
        for _ in range(99):alternate(k,rng)
    alt=np.random.default_rng(37000+seed)
    starts=np.flatnonzero(np.r_[True,m.seq[1:]!=m.seq[:-1]])
    log=[];matched=[];made=0
    for trial in range(1,1001):
        h,p,par=pool[rng.integers(len(pool))]
        i=rng.integers(len(par)-N-3)
        text=par[i:i+N+4]
        t=int(rng.choice(starts))
        for kind in ('prose','pairs'):
            msg=text if kind=='prose'else alt.permutation(text.reshape(-1,2)).ravel()
            state,pos,patch,tok=inject(msg,t,rng if kind=='prose'else alt)
            r=dict(lang=lang,trial=trial,kind=kind,donor=h,paragraph=p,first=int(i)+1,
                   host=docs['test'][m.para[t]][0],status=state,places=len(pos),inserted_markers=len(patch))
            log.append(r)
            if tok is None:break
            if kind=='prose':made+=1
            links=m.links(tok,m.val)
            full=np.all(links[np.array(pos[:-1])]==pos[1:])
            info,path=paths(tok,links)
            exact=next((j for j in range(5)if np.array_equal(tok[path],msg[j:j+N])),None)
            ok=bool(full and exact is not None and info['score']>cutoff and info['tri']>limit)
            r.update(path_ok=int(full),paths=info['length18'],score=info['score'],tri=info['tri'],
                     offset=exact if exact is not None else '',exact=int(exact is not None),
                     strong=int(ok),passed=int(ok and same))
            matched.append((r,tuple(m.lex[k]for k in tok[path])))
        if made==20:break
    bare(matched,docs)
    report=[]
    for k in ('prose','pairs'):
        part=[r for r in log if r['kind']==k]
        z=dict(language=lang,kind=k,attempts=len(part),same_available=int(same),
               **{s:sum(r['status']==s for r in part)for s in ('room','value','both','placed')},
               **{s:sum(r.get(s,0)for r in part)for s in ('path_ok','exact','strong','passed','new_pass')})
        print(z,flush=True);report.append(z)
    write(out/(prefix+'-trials.csv'),log)
    write(out/(prefix+'-power.csv'),report)


if __name__=='__main__':run(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3])
