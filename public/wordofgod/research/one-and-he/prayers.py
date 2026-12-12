"""Inspect the endings of the two ordered prayers and wider endpoints."""
from collections import Counter,defaultdict
from bisect import bisect_right
from between import HERE,normalize,records,paragraphs,forms,positions,tokens,rows
from pathlib import Path
import json,sys,re
S=['مؤمنون موقنون محيون مميتون راضيون','مؤمنون موقنون محبون مميتون راضيون',
   'عابدون ساجدون قانتون ذاكرون شاكرون صابرون','مؤمنون موقنون لمبدؤن لمعيدون راضيون',
   'عابدون ساجدون قانتون عاملون مخلصون حامدون']
LISTS=[s.split() for s in S]
END=sorted(set(sum(LISTS,[])),key=lambda x:(-len(x),x))
def endings(w,allowed):
    suffix=tuple(sorted(allowed,key=lambda x:(-len(x),x)))
    return [(i,next(e for e in suffix if a.endswith(e)))
            for i,a in enumerate(w) if a.endswith(suffix)]
def runs(e,labels):
    def extend(t):
        if len(t)==len(labels):
            yield t
            return
        for k in range(t[-1]+1,len(e)):
            if e[k][0]-e[t[-1]][0]>12:break
            if e[k][1]==labels[len(t)]:yield from extend(t+[k])
    for k,(i,x) in enumerate(e):
        if x==labels[0]:yield from extend([k])
def triples(e):
    for j in range(len(e)-2):
        if e[j+2][0]-e[j][0]<=24:yield e[j:j+3]
M=re.compile('موت|ميت|مات$|ماتوا$|ماتت$|ماتنا$|امات|متنا$')
B=re.compile('بعث|بعاث')
def spans(w):
    pos=[[i for i,x in enumerate(w) if ex.search(x)] for ex in (M,B)]
    for side in range(2):
        right=pos[1-side]
        for i in pos[side]:
            j=bisect_right(right,i)
            if j<len(right) and right[j]-i<=60:yield side,i,right[j]
def main(f):
    out=dict(sets=S,clusters=[],full=[],spans=[],intervals={},overlaps={},count={})
    controls=defaultdict(Counter)
    counts=defaultdict(Counter)
    overlaps=defaultdict(Counter)
    primary=set(sum(LISTS[:3],[]))
    for k,m,b in records(f):
        off=[];w=[]
        for p,s in enumerate(paragraphs(b),1):
            off.append(len(w));t=normalize(s).split();w.extend(t)
            if any(x.endswith(('وحيد','احد')) for x in t) and not (k=='BB00003' and p in (5376,5377)):
                tt=list(tokens(s));a=positions(tt)
                unambiguous=[i for i in a.get('احد',[]) if i not in a.get('واحد',[])]
                for j in a.get('وحيد',[]):
                    for i in a.get('احد',[]):
                        if 0<abs(i-j)<=45:
                            overlaps[k[:2]]['overlap' if i not in unambiguous else 'separate']+=1
        def loc(i):
            p=bisect_right(off,i)
            return [p,i-off[p-1]+1]
        ee=endings(w,primary)
        for seq in triples(ee):
            out['clusters'].append([k,[loc(i)+[x] for i,x in seq]])
            counts[k[:2]]['triples']+=1
            if len({x for i,x in seq})==3:counts[k[:2]]['distinct']+=1
        e=endings(w,END)
        for h,seq in enumerate(LISTS):
            for ids in runs(e,seq):
                out['full'].append([k,h,[loc(e[j][0]) for j in ids]])
        for side,i,j in spans(w):
            if k=='BB00003' and loc(i)[0]==3956 and loc(j)[0]==3956:continue
            key=k[:2]+str(side)
            out['spans'].append([k,side,*loc(i),*loc(j),j-i+1])
            controls[key][str(j-i+1)]+=1
    for key in ('full','clusters','spans'):out[key].sort()
    out.update(intervals=controls,overlaps=overlaps,count=counts)
    return out
if __name__=='__main__':
    assert list(runs(list(enumerate(LISTS[0])),LISTS[0]))==[[0,1,2,3,4]]
    assert not list(runs([(j*13,x) for j,x in enumerate(LISTS[0])],LISTS[0]))
    assert len(list(triples([(0,'a'),(20,'a'),(24,'a'),(45,'a')])))==1
    assert list(spans('يميت فيبعثون ثم موته'.split()))==[(0,0,1),(1,1,3)]
    d=main(Path(sys.argv[1]))
    p=HERE/'prayers.json'
    data=json.dumps(d,ensure_ascii=False,separators=(',',':'),sort_keys=True)+'\n'
    if '--create' in sys.argv:
        with p.open('x') as stream:stream.write(data)
    else:assert data==p.read_text()
    print(d['count'],d['overlaps'],d['full'][:16])
    print({k:(sum(v.values()),v['11']) for k,v in d['intervals'].items()})
