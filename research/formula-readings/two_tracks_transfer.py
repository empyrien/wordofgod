"""A harder order test with the same detector. See two-tracks-transfer-plan.md.
python3 -B two_tracks_transfer.py RAW OUT [PRIVATE]
"""
import sys, random
from collections import Counter
from math import exp, fsum, log, lgamma
from two_tracks_test import (Path, learn, vocab, normalize, read, write, digest,
                             single, cuts, record, rearrange, save)


def pick(h,p,purpose):
    return random.Random(int(digest(f'{h}.{p}.{purpose}.27145'),16))


def inputs(raw,panel):
    group=vocab(raw)
    info=read(raw/'records.csv')
    used={m['family']for m in info if m['panel']=='BH'}
    meta={m['pin']:m for m in info if m['pin']in group and m['panel']==panel
          and m['lang']=='ar'and (panel=='BH'or m['family']not in used)}
    assert len({m['family']for m in meta.values()})==len(meta)
    train=[];donors=[];hosts=[];invalid=0
    which=3 if panel=='BB'else 4
    with (raw/'forms.tsv').open() as f:
        for l in f:
            if l[:7] not in meta:continue
            h,p,*x=l.split()
            w=[normalize(a)for a in x]
            if not w or not all(w):invalid+=1;continue
            k=int(meta[h]['split'])
            if k<3:train.append(w)
            elif k==which and 8<=len(w)<=16:donors.append((h,p,w))
            elif k==7-which and 18<=len(w)<=120:hosts.append((h,p,w))
    counts=dict(panel=panel,records=len(meta),training=len(train),tokens=sum(map(len,train)),
                donors=len(donors),hosts=len(hosts),invalid=invalid)
    print(counts,flush=True)
    return train,sorted(donors),sorted(hosts),counts


def long_form(w,model):
    a=single(w,model)
    return a if a and a[1]-a[0]>=8 else None


def alternate(h,p,w):
    pairs=[w[i:i+2]for i in range(0,len(w)-1,2)]
    return dict(natural=w,shuffled=rearrange(w,pick(h,p,'shuffle')),
                middle=w[:2]+rearrange(w[2:-2],pick(h,p,'middle'))+w[-2:],
                pairs=sum(rearrange(pairs,pick(h,p,'pairs')),[])+w[2*len(pairs):])


def assess(panel,arm,runs):
    rows=[r for r in runs if r['arm']==arm]
    t=dict(panel=panel,arm=arm,hosts=len(rows),flags=sum(r['flag']for r in rows))
    got=[r for r in rows if r['natural']=='exact']
    t.update(exact=len(got),other=sum(r['natural']=='other'for r in rows),
             donor_ids=len({(r['donor'],r['dp'])for r in got}),
             donor_texts=len({r['digest']for r in got}),
             donor_seen=sum(r['seen']for r in got),
             host_families=len({r['pin']for r in got}))
    k,n=t['exact'],t['exact']+t['other']+t['flags']
    t['target']=int(k>=59 and fsum(exp(lgamma(n+1)-lgamma(i+1)-lgamma(n-i+1)
                    +i*log(.95)+(n-i)*log(.05))for i in range(k,n+1))<.05)
    passed=t['target']
    for name in ('shuffled','middle','pairs'):
        avail=[r for r in rows if r[name]!='same']
        a=sum(r['natural']=='exact' for r in avail)
        b=sum(r[name]=='exact' for r in avail)
        t.update({name+'_tried':len(avail),name+'_clean':a,name+'_exact':b,
                  name+'_other':sum(r[name]=='other' for r in avail)})
        passed*=int(a>10*b)
    t['passed']=passed
    print(t,flush=True);return t


def run_panel(raw,panel,private):
    train,donors,hosts,counts=inputs(raw,panel)
    model=learn(train)
    training={digest(' '.join(x))for x in train}
    runs=[];flags=[]
    for h,p,w in hosts:
        hit=long_form(w,model)
        if hit:
            a,b,g=hit
            flags.append(dict(panel=panel,pin=h,p=p,first=a+1,last=b,score=round(g,7),
                              sha256=digest(' '.join(w[a:b]))))
            private.append(dict(**flags[-1],words=' '.join(w[a:b]),
                                before=' '.join(w[max(0,a-8):a]),after=' '.join(w[b:b+8])))
        if not donors:continue
        dh,dp,y=pick(h,p,'donor').choice(donors)
        sense=alternate(h,p,y)
        key=digest(' '.join(y))
        for arm,sites in [('uniform',range(2,len(w)-1)),('bond',list(cuts(w,model)))]:
            if not sites:continue
            i=pick(h,p,arm).choice(sites)
            row=dict(panel=panel,arm=arm,pin=h,p=p,first=i+1,flag=int(hit is not None),
                     donor=dh,dp=dp,n=len(y),seen=int(key in training),digest=key)
            for name,v in sense.items():
                assert Counter(v)==Counter(y)
                if name!='natural'and v==y:row[name]='same';continue
                row[name]=record((i,i+len(y)),long_form(w[:i]+v+w[i:],model))
            runs.append(row)
    return [counts],runs,flags,[assess(panel,k,runs) for k in ['uniform','bond']]


def run(raw,out,local=None):
    private=[]
    data=[run_panel(raw,panel,private)for panel in ['BB','BH']]
    for name,groups in zip(['size','runs','flags','summary'],zip(*data)):
        rows=sum(groups,[])
        assert rows or name=='flags'
        save(out/('two-transfer-'+name+'.csv'),rows,'panel,pin,p,first,last,score,sha256')
    if local is not None:save(local,private,'panel,pin,p,first,last,score,sha256,words,before,after')


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
