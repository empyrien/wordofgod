"""Positions and coverage before inspecting any candidate readings."""
from pathlib import Path
from collections import Counter,defaultdict
from hashlib import sha256
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'value-followers'))
from coverage import alphabet,records,mask,save
from assign import held

LENGTHS=[8,12,16,24]
def assemble(raw):
    assert sha256((raw/'records.tsv').read_bytes()).hexdigest()=='e1141bb374f0a9eb302bfa351c832d3c75b15e62f1cddd8c172ecc3289d5ffc0'
    assert sha256((raw/'forms-index.tsv').read_bytes()).hexdigest()=='d478db1865cf2487ab338ea490c4dc0f12c21919a032b38d723e7366c51e46bb'
    prefixes=('BB','BH','AB')
    authors=defaultdict(set);win={}
    for pin,k,lang,ends,word in records(raw,prefixes):
        authors[k].add(pin[:2])
        win[k]=min(win.get(k,(0,'')),(-len(word),pin))
    w=[];b=[];meta=[]
    for pin,k,lang,ends,word in records(raw,prefixes):
        if not word or pin!=win[k][1] or len(authors[k])!=1:continue
        if pin[:2]=='BB':continue
        if pin.startswith('AB') and lang not in ('ar','fa'):continue
        side='BH' if pin.startswith('BH')else 'test' if held(k)else 'train'
        start=len(w)
        meta.append((pin,side,k,lang,start,start+len(word)))
        b.extend(p+start for p in ends)
        w.extend(word)
    b=np.unique(b);b=b[b>0]
    w=np.asarray(w,dtype='i')
    assert b[-1]==len(w)
    return meta,w,b

def intervals(vals,words,st,en,end):
    by=defaultdict(list)
    for i,x in enumerate(words[st:en].tolist(),st):
        n=vals[x]
        if n<=0:continue
        z=by[n]
        if end[i]:
            if len(z)>=min(LENGTHS):yield n,z
            by[n]=[]
        else:z.append(i)
    for n,z in by.items():
        if len(z)>=min(LENGTHS):yield n,z

def histogram(v,w,meta,end,rare):
    stats=defaultdict(Counter);which=defaultdict(set)
    for pin,side,k,lang,s,t in meta:
        if side!='BH':continue
        for n,z in intervals(v,w,s,t,end):
            a=np.array(z)
            usable=(w[a[1:]]!=w[a[:-1]])&(np.diff(a)>=30)
            both=usable&rare[a[1:]]&rare[a[:-1]]
            for m in LENGTHS:
                if m>len(z):continue
                for label,h in [('different',usable),('outside',both)]:
                    cum=np.r_[0,np.cumsum(h)]
                    counts=(cum[m-1:]-cum[:len(z)-m+1]).tolist()
                    for cut in (0,m//2,3*m//4,m-1):
                        hit=sum(x>=cut for x in counts)
                        q=(m,label,cut)
                        if hit:
                            stats[q]['windows']+=hit
                            stats[q]['streams']+=1
                            stats[q]['early']+=int(counts[0]>=cut)
                            which[q].add(pin)
    return [dict(positions=m,gate=label,usable=cut,works=len(which[m,label,cut]),
                 runs=stats[m,label,cut]['streams'],at_start=stats[m,label,cut]['early'],
                 windows=stats[m,label,cut]['windows'])
        for m in LENGTHS for label in ('different','outside') for cut in (0,m//2,3*m//4,m-1)]

def main(raw,tmp,out):
    meta,w,b=assemble(raw)
    v,f=alphabet(raw)
    end=np.zeros(len(w),bool);end[b-1]=True
    rare,unique=mask(w,b)
    rows=histogram(v,w,meta,end,rare)
    np.savez(tmp/'corpus.npz',w=w,b=b,end=end,rare=rare,unique=unique)
    save(tmp/'catalogue.csv',[dict(zip(('pin','side','family','language','s','t'),r))for r in meta])
    sizes=[]
    for side,lang in sorted(set((a,b)for p,a,k,b,s,t in meta)):
        sec=[(s,t)for p,a,k,l,s,t in meta if a==side and l==lang]
        sizes.append(dict(side=side,lang=lang,works=len(sec),positions=sum(t-s for s,t in sec),
                     outside=sum(int(rare[s:t].sum())for s,t in sec)))
    save(out/'sizes.csv',sizes)
    save(out/'scope.csv',rows)

if __name__=='__main__':main(*map(Path,sys.argv[1:]))
