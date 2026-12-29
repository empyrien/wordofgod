"""Calibration with withheld paragraphs. See two-tracks-plan.md.
python3 -B two_tracks_test.py RAW OUT [PRIVATE]
"""
import sys, csv, random
from math import log, lgamma, exp, fsum
from collections import Counter
from parallel_read import vocab, normalize, Path, read, digest, write
from two_tracks import learn, readings, K, LO, HI


def pick(h,p,purpose):
    return random.Random(int(digest(f'{h}.{p}.{purpose}.27143'),16))


def corpus(raw,lang):
    group=vocab(raw)
    meta={m['pin']:m for m in read(raw/'records.csv')
          if m['pin'] in group and m['panel']=='BH' and m['lang']==lang}
    assert len({m['family']for m in meta.values()})==len(meta)
    train=[]; donors=[]; hosts=[]; tally=Counter()
    with (raw/'forms.tsv').open() as f:
        for l in f:
            if l[:7] not in meta:continue
            h,p,*x=l.split()
            w=[normalize(a)for a in x]
            if not w or not all(w):tally['invalid']+=1;continue
            k=int(meta[h]['split'])
            if k<3:train.append(w)
            elif k==3 and LO<=len(w)<=HI:donors.append((h,p,w))
            elif k==4 and 18<=len(w)<=120:hosts.append((h,p,w))
            else:tally['outside']+=1
    return train,sorted(donors),sorted(hosts),dict(lang=lang,records=len(meta),training=len(train),
            tokens=sum(map(len,train)),donors=len(donors),hosts=len(hosts),
            outside=tally['outside'],invalid=tally['invalid'])


def cuts(x,model):
    t=model[1]
    for i in range(2,len(x)-1):
        a,b,c,d=x[i-2:i+2]
        if (min(t[a,b,c],t[b,c,d])>=K and
            (2*t[a,b,c]>t[a,b] or 2*t[b,c,d]>t[c,d])):yield i


def rearrange(w,r):
    q=w.copy()
    r.shuffle(q)
    if q==w:q=q[1:]+q[:1]
    return q


def single(x,model):
    return next(readings(None,x,model),None)


def record(example,hit):
    if not hit:return 'none'
    if hit[:2]==example:return 'exact'
    return 'other'


def evaluate(raw,lang,seen,private):
    train,donors,hosts,counts=corpus(raw,lang)
    print(counts,flush=True)
    model=learn(train)
    totals={k:Counter()for k in ('uniform','bond')}
    seen.add(lang)
    tests=[]; flags=[]
    for h,p,x in hosts:
        plain=single(x,model)
        if plain:
            a,b,g=plain
            flags.append(dict(lang=lang,pin=h,p=p,first=a+1,last=b,score=round(g,7),
                              sha256=digest(' '.join(x[a:b]))))
            private.append(dict(**flags[-1],words=' '.join(x[a:b]),
                                before=' '.join(x[max(0,a-6):a]),after=' '.join(x[b:b+6])))
        dh,dp,w=pick(h,p,'donor').choice(donors)
        q=rearrange(w,pick(h,p,'shuffle'))
        for arm,at in [('uniform',range(2,len(x)-1)),('bond',list(cuts(x,model)))]:
            if not at:continue
            pos=pick(h,p,arm).choice(at)
            expected=pos,pos+len(w)
            fresh=record(expected,single(x[:pos]+w+x[pos:],model))
            mixed=record(expected,single(x[:pos]+q+x[pos:],model)) if w!=q else 'same'
            tests.append(dict(arm=arm,lang=lang,pin=h,p=p,donor=dh,donor_p=dp,
                              start=pos+1,n=len(w),natural=fresh,permuted=mixed,flag=int(plain is not None)))
            t=totals[arm]
            t['pairs']+=1;t['untouched']+=int(plain is not None)
            t['clean_'+fresh]+=1;t['mixed_'+mixed]+=1
            t['repeated']+=int(len(set(w))<len(w))
    results=[]
    for arm,t in totals.items():
        n=t['clean_exact']+t['clean_other']+t['untouched']
        k=t['clean_exact']
        # CDF tails at the proposal's 95% operating target.
        prob=lambda i:exp(lgamma(n+1)-lgamma(i+1)-lgamma(n-i+1)+i*log(.95)+(n-i)*log(.05))
        pass95=fsum(prob(i)for i in range(k,n+1))<.05
        fail95=fsum(prob(i)for i in range(k+1))<.05
        r=dict(lang=lang,arm=arm,**{k:t[k] for k in ('pairs','untouched','clean_exact',
          'clean_other','mixed_exact','mixed_other','mixed_same','repeated')},
          calls=n,nominal='above' if pass95 else 'below' if fail95 else 'uncertain',
          eligible=int(k>=59 and pass95 and 10*t['mixed_exact']<k))
        print(r,flush=True);results.append(r)
    return [counts],tests,flags,results


def save(p,rows,headers):
    if rows:write(p,rows)
    else:p.write_text(headers+'\n')


def run(raw,out,local=None):
    seen=set();private=[]
    data=[evaluate(raw,l,seen,private)for l in ('ar','fa')]
    assert seen=={'ar','fa'}
    for name,groups in zip(['size','runs','flags','summary'],zip(*data)):
        rows=sum(groups,[])
        assert rows or name=='flags'
        save(out/('two-tracks-'+name+'.csv'),rows,'lang,pin,p,first,last,score,sha256')
    if local is not None:save(local,private,'lang,pin,p,first,last,score,sha256,words,before,after')


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
