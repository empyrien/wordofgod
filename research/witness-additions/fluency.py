"""Compare complete readings, best twelve and genuine fragments.
python3 -B fluency.py RAW OFFICIAL_XHTML OUTPUT [PRIVATE_READINGS]
"""
from collections import Counter,defaultdict
from itertools import chain
from math import log2
from pathlib import Path
import sys

from weights import parse_source,read_parts,read,write,np
from neighbors import orders
from strands import select,letters,triples

SEED=6217622


def contour(t):
    if len(t)<=2:return t
    return (t[:2],t[-2:],min(len(t),6))


class Instrument:
    def __init__(self,encode,tokens):
        self.encode=encode
        self.keys={encode(w) for w in tokens}
        self.uni=Counter()
        self.pairs=Counter()
        self.starts=Counter()

    def add(self,w):
        s=list(map(self.encode,w))
        self.uni.update(s)
        self.starts.update(s[:-1])
        self.pairs.update((a,b) for a,b in zip(s,s[1:]) if a in self.keys and b in self.keys)

    def ready(self):
        self.denom=sum(self.uni.values())+len(self.uni.keys() | self.keys)

    def bits(self,u,v):
        a,b=self.encode(u),self.encode(v)
        prior=(self.uni[b]+1)/self.denom
        uplift=(self.pairs[a,b]+50*prior)/((self.starts[a]+50)*prior)
        return min(5,max(-5,log2(uplift)))


def input_data(raw,tokens,tris):
    count=Counter()
    families={r['pin']:r['family'] for r in read(raw/'records.csv')}
    attested={'BH':defaultdict(set),'BB':defaultdict(set)}
    models=[Instrument(lambda x:x,tokens),Instrument(contour,tokens)]
    for row in (raw/'forms.tsv').open():
        if not row.strip():continue
        p,n,*w=row.split()
        data=[a for t in w if (a:=letters(t))]
        key=p[:2]
        count[key]+=len(data)
        if key=='AB':
            for m in models:m.add(data)
        elif key in attested and families[p]!=families['BH00386']:
            for t in triples(data):
                if t in tris:attested[key][t].add(families[p])
    for m in models:m.ready()
    return models,attested,count


def scan(mat,rng,n):
    size=len(mat)
    assert size>=12 and mat.shape==(size,size)
    draws=rng.permuted(np.broadcast_to(np.arange(size),(n+1,size)),axis=1)
    draws[0]=np.arange(size)
    pairs=mat[draws[:,:-1],draws[:,1:]]
    sums=np.pad(pairs.cumsum(1),((0,0),(1,0)))
    windows=sums[:,11:]-sums[:,:-11]
    assert windows.shape==(n+1,size-11)
    k=int(np.argmax(windows[0]))
    for span,scores,start in [('all',sums[:,-1],0),('best12',windows.max(1),k)]:
        tail=int(np.sum(scores[1:]>=scores[0]))
        width=12 if span=='best12' else size
        yield dict(test=span,words=size,start=start+1,remaining=size-start-width,
                   bits=round(float(scores[0])/(10**6*(width-1)),5),
                   mean=round(float(scores[1:].mean())/(10**6*(width-1)),5),
                   at_least=tail,trials=n,p=(tail+1)/(n+1))


def main(raw,xhtml,out,local=None):
    ar=read_parts(parse_source('hidden_words',xhtml))['ar']
    arr=orders(out)
    docs={i:[letters(x) for x in ar[i-1][1]] for i in arr['Standard']}
    words=set(chain.from_iterable(docs.values()))
    tris={t for s in docs.values() for t in triples(s)}
    instruments,attested,counts=input_data(raw,words,tris)
    print('tokens',counts,'comparison vocabularies',[len(m.uni) for m in instruments],flush=True)
    rows=[]
    for idx,s in docs.items():
        for n in range(len(s)-11):
            v=s[n:n+12]
            d=dict(item=idx,start=n+1)
            for key,index in attested.items():
                d[key]=min(len(index[t]) for t in triples(v))
            rows.append(d)
    print('positive controls for known trigrams',len(rows),[(key,sum(r[key]>=1 for r in rows))
                                                             for key in attested])
    rng=np.random.default_rng(SEED)
    def mat(s):
        return np.array([[round(500000*sum(m.bits(a,b) for m in instruments)) for b in s]
                         for a in s],dtype='int64')
    checks=[]
    for i,s in sorted(docs.items()):
        if len(s)<12:continue
        for name,seq in [('actual',s[:12]),('scrambled',rng.permutation(s[:12]).tolist())]:
            r=next(scan(mat(seq),rng,1999))
            checks.append(dict(item=i,kind=name,**r))
    for name in ('actual','scrambled'):
        ps=[r['p'] for r in checks if r['kind']==name]
        print(name,'nominal <.05',sum(x<.05 for x in ps),'of',len(ps),'median',np.median(ps))
    tests=[]
    readings=[]
    for name,order in arr.items():
        for rule in ('1','last','5','9','19'):
            seq=[docs[i][j] for i in order for j in select(docs[i],rule)]
            for r in scan(mat(seq),rng,19999):
                tests.append(dict(witness=name,rule=rule,**r))
                if r['test']=='best12':
                    j=r['start']-1
                    readings.append(name+' '+rule+' '+' '.join(seq[j:j+12])+' | '+' '.join(seq[j+12:j+24]))
    assert len(tests)==40
    last=0
    for i,r in enumerate(sorted(tests,key=lambda x:x['p'])):
        last=max(last,min(1,(40-i)*r['p']))
        r['holm']=round(last,8)
    for span in ['all','best12']:
        print('minimum',min((r for r in tests if r['test']==span),key=lambda r:r['p']))
    for name,data in [('trigram-calibration',rows),('sentence-controls',checks),('fluency',tests)]:
        write(out/(name+'.csv'),' '.join(data[0]),data)
    if local:local.write_text('\n'.join(readings)+'\n')


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
