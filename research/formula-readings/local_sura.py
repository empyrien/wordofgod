"""Short passage controls for the 114-count proposal.
python3 -B local_sura.py RAW OUT [PRIVATE_BLIND_PANEL]
"""
import random
from collections import Counter
from sura_test import material,Design,key,Path,sys,write,np,gate


def cases(d):
    for r in d.run:
        if len(r)<17:continue
        assert d.where[r[0]]['lang']=='ar'
        yield d.where[r[0]]['volume'],d.where[r[0]]['ordinal'],[d.slot[i][1][d.slot[i][2]]for i in r]


def span(w,n,rng):
    i=rng.randrange(len(w)-n+1)
    return w[i:i+n]


def move(x,rg):
    pairs=list(zip(x[::2],x[1::2]))
    rg.shuffle(pairs)
    return [w for a in pairs for w in a]+(x[-1:]if len(x)%2 else [])


def blind(d,foil,source,out,path):
    rg=random.Random(99102)
    panel=[]
    seen=set()
    for (v,s,x),(u,t,y)in zip(cases(d),cases(foil),strict=True):
        assert v==u and s==t and len(x)==len(y)
        n=len(x)
        i=rg.choice([j for j,w in enumerate(source) if len(w)>=n and j not in seen])
        seen.add(i)
        z=span(source[i],n,rg)
        for tag,row in [('counts',x),('later',y),('prose',z),('mixed',move(z,rg))]:
            panel.append([tag,v,s,row])
    rg.shuffle(panel)
    assert len(panel)==12
    records=[];texts=[]
    for i,(tag,v,s,row)in enumerate(panel):
        code='W'+str(i+1).zfill(2)
        records.append(dict(id=code,kind=tag,volume=v,start=s,words=len(row)))
        texts.append(code+'  '+' '.join(row))
    write(out/'sura-panel.csv',records)
    if path:
        with path.open('x')as f:f.write('\n'.join(texts)+'\n')


class Single:
    def __init__(self,n,lm):
        self.n=n;self.lm=lm
        rg=np.random.default_rng(99400+n)
        a=np.tile(np.arange(n,dtype=np.int32),(9999,1))
        order=rg.permuted(a,axis=1)
        shuf=rg.permuted(a[:,:n//2],axis=1)
        a[:,:2*(n//2):2]=2*shuf
        a[:,1::2]=2*shuf+1
        self.code=[z[:,:-1]*n+z[:,1:]for z in [order,a]]

    def assess(self,w):
        n=self.n;assert len(w)==n
        table=np.array([[self.lm(a,b)for b in w]for a in w])
        real=float(np.diagonal(table,1).sum())
        back=float(np.diagonal(table,-1).sum())
        null=[table.ravel()[j].sum(axis=1)for j in self.code]
        p,r=[(1+int((z>=real-1e-9).sum()))/10000 for z in null]
        return dict(score=round(real,6),reverse=round(back,6),pw=p,pp=r,
                    pass_words=int(p<=.05/3),pass_pairs=int(r<=.05/3),
                    passed=int(max(p,r)<=.05/3 and real>back))


def run(raw,out,path=None):
    vol,lm,pool=material(raw)
    d=Design(vol,key.KEY,99083,'counts')
    other=Design(vol,key.DECOY,99084,'later')
    bank=pool['ar']
    blind(d,other,bank,out,path)
    power=[];results=[]
    for n in [17,30]:
        test=Single(n,lm['ar'])
        rng=random.Random(99400+n)
        for rep,para in enumerate(rng.sample([p for p in bank if len(p)>=n],200),1):
            x=span(para,n,rng)
            y=x.copy();rng.shuffle(y)
            z=move(x,rng)
            for tag,u in [('prose',x),('random',y),('pairs',z)]:
                power.append(dict(n=n,rep=rep,kind=tag,**test.assess(u)))
        for design in [d,other]:
            for v,i,x in cases(design):
                if len(x)==n:
                    results.append(dict(arm=design.arm,volume=v,first=i,n=n,**test.assess(x)))
    assert len(results)==6
    print(Counter((r['n'],r['kind'])for r in power if r['passed']))
    print([(r['volume'],r['arm'],r['first'],r['pw'],r['pp'])for r in results])
    write(out/'sura-local-power.csv',power)
    write(out/'sura-local-test.csv',results)


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
