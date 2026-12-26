"""Test identical vocabulary and intact pairs in the original selected sites.
python3 -B same_order.py RAW OUT
"""
import csv,random,sys
from pathlib import Path
from collections import Counter,defaultdict
import numpy as np
from sura_test import material,Design,key,N,gate,write


def duet(d):
    pairs=defaultdict(list)
    for r in d.run:
        row=d.where[r[0]]
        pairs[row['volume'],row['lang']].extend(zip(r[::2],r[1::2]))
    return pairs


def planted(d,donors):
    # Same RNG and order as sura_test.power. Recheck each previous tail.
    rng=random.Random(99085);rg=random.Random(99185)
    source={};pairs=duet(d)
    for rep in range(50):
        full={}
        for r in d.run:
            l=d.where[r[0]]['lang'];k=l,len(r)
            if k not in source:source[k]=[w for w in donors[l] if len(w)>=len(r)]
            q=rng.choice(source[k]);i=rng.randrange(len(q)-len(r)+1)
            full.update(zip(r,q[i:i+len(r)],strict=True))
        weak={i:x for i,x in full.items()if rng.random()>=.5}
        broken={}
        for items in d.by.values():
            w=[full[i]for i in items]
            rng.shuffle(w);broken.update(zip(items,w,strict=True))
        moved=full.copy()
        for blocks in pairs.values():
            a=blocks.copy();rg.shuffle(a)
            for (i,j),(u,v) in zip(blocks,a):
                moved[i],moved[j]=full[u],full[v]
        for tag,insert in [('full',full),('half',weak),('scrambled',broken),('pair_mix',moved)]:
            yield rep+1,tag,insert


class Fixed:
    def __init__(self,d,seed):
        self.d=d
        self.by=[]
        blocks=duet(d)
        rg=np.random.default_rng(seed)
        for (name,lang),slots in d.by.items():
            index={z:i for i,z in enumerate(slots)}
            edges=[(i,index[u],index[v])for i,(n,l,u,v)in enumerate(d.edges) if (name,lang)==(n,l)]
            if not edges:continue
            # Retain every selected token including those with no scored neighbour.
            n=len(slots)
            a,b,c=np.array(edges).T
            pos=np.tile(np.arange(n,dtype=np.int32),(N+1,1))
            info=[]
            for mode in [1,2]:
                order=pos.copy()
                if mode==1:order[1:]=rg.permuted(order[1:],axis=1)
                else:
                    both=np.array([(index[u],index[v])for u,v in blocks[name,lang]],np.int32)
                    flip=rg.permuted(np.tile(np.arange(len(both)),(N,1)),axis=1)
                    order[1:,both[:,0]]=both[flip,0]
                    order[1:,both[:,1]]=both[flip,1]
                assert np.array_equal(np.sort(order,axis=1),pos)
                info.append((order[:,b]*n+order[:,c]).T)
            self.by.append((lang,a,slots,info))

    def score(self,lm,rep,reverse=False):
        d=self.d
        results=np.zeros((2,len(d.edges),N+1))
        for lang,ids,slots,info in self.by:
            z=[rep[i] if i in rep else d.slot[i][1][d.slot[i][2]]for i in slots]
            model=lm[lang]
            # Use a dense table over the distinct words in this one volume.
            ix={v:i for i,v in enumerate(dict.fromkeys(z))}
            values=np.array([[model(a,b)for b in ix]for a in ix])
            if reverse:values=values.T
            order=np.array([ix[x]for x in z])
            scored=values[order[:,None],order[None,:]].ravel()
            for mode,arr in enumerate(info):results[mode,ids]=scored[arr]
        return results


def run(raw,out):
    vol,lm,donors=material(raw)
    pos=Design(vol,key.KEY,99083,'counts')
    wrong=Design(vol,key.DECOY,99084,'later')
    data=[]
    audit={(int(r['rep']),r['tag']):r for r in csv.DictReader((out/'sura-power.csv').open())}
    observed=[];diffs=[]
    for d,seed in [(pos,99183),(wrong,99184)]:
        f=Fixed(d,seed)
        if d is pos:
            for rep,tag,insert in planted(d,donors):
                old=d.scores(lm,insert)
                if tag!='pair_mix':
                    assert d.report(old)[0]['tail']==float(audit[rep,tag]['all'])
                masks=f.score(lm,insert)
                assert np.array_equal(masks[:,:,0],np.tile(old[:,0],(2,1)))
                for rule,m in zip(['positions','same_words','same_pairs'],[old,*masks]):
                    v=d.report(m)
                    data.append(dict(rule=rule,rep=rep,tag=tag,passed=gate(v),total=v[0]['tail'],
                                odd=v[1]['tail'],even=v[2]['tail']))
                if rep%10==0 and tag=='pair_mix':print(rep,flush=True)
            write(out/'sura-order-power.csv',data)
            print(Counter((r['rule'],r['tag'])for r in data if r['passed']),flush=True)
        matrices=f.score(lm,{})
        assert np.array_equal(matrices[0,:,0],d.scores(lm)[:,0])
        for rule,mat,rev in zip(['same_words','same_pairs'],matrices,f.score(lm,{},True)):
            for v,u,w in zip(d.report(mat),d.report(rev),d.report(mat-rev)):
                observed.append(dict(rule=rule,**v,reverse=u['score'],reverse_p=u['tail'],
                                     difference=w['score'],diff_p=w['tail']))
            for i in range(N+1):
                diffs.append(dict(rule=rule,arm=d.arm,draw=i,total=round(float(mat[:,i].sum()),8),
                                   reverse=round(float(rev[:,i].sum()),8)))
    write(out/'sura-order-test.csv',observed)
    write(out/'sura-order-scores.csv',diffs)
    print([(r['arm'],r['rule'],r['subset'],r['tail'])for r in observed if r['subset']=='all'])


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
