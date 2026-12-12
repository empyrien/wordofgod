"""Possession on each side of successive witness verbs, with the delayed reply control."""
from pathlib import Path
from collections import Counter,defaultdict
import re,sys,argparse
sys.dont_write_bytecode=True
from matching import normalize,load,save

V=re.compile('^[وف]?[فل]?(ا?شهد)$')
N=re.compile('^[وف]?[بلك]?(.{2,})([هي])$')
A='فينفسهبنفسهلنفسه'
B='في نفسي بنفسي لنفسي'.replace(' ','')
REV='لنفسيبنفسيفينفسي'
def suffixes(words):
    d=defaultdict(list)
    for w in words:
        m=N.fullmatch(w)
        if m:d[m[1]].append(m[2])
    return {k:''.join(v)for k,v in d.items()if len(v)>1}

def hits(words):
    idx=[i for i,w in enumerate(words)if V.fullmatch(w)]
    for j,(a,b)in enumerate(zip(idx,idx[1:])):
        if b-a>26:continue
        stop=min(b+17,idx[j+2]if j+2<len(idx)else len(words))
        left=suffixes(words[a+1:min(a+17,b)])
        right=suffixes(words[b+1:stop])
        yield a,b,[(k,left[k],right[k])for k in sorted(left.keys()&right.keys())]

def main(folder):
    cases={};count=Counter();echo={}
    for k,ps in load(folder):
        if k[:2]not in ('BB','BH'):continue
        x=normalize(' '.join(ps))
        if 'شهد'not in x and 'نفس'not in x:continue
        t=x.replace(' ','')
        if 'شهد' in t:
            for a,b,words in hits(x.split()):
                count[k[:2]+' close']+=1
                if not words:continue
                cases.setdefault(k,[]).append([a,b,words])
                count[k[:2]+' repeated']+=1
                if any(('هي'in l and 'يه'in r)or('يه'in l and 'هي'in r)for _,l,r in words):
                    count[k[:2]+' cross']+=1
        if A in t or B in t or REV in t:
            pos=[[],[],[]]
            offset=0
            for i,w in enumerate(x.split()):
                for z,s in enumerate([A,B,REV]):
                    if any(t.startswith(s,j)for j in range(offset,offset+len(w))):pos[z].append(i)
                offset+=len(w)
            echo[k]=[pos,[[i,j]for i in pos[0]for j in pos[1]if abs(i-j)<=120],
                    [[i,j]for i in pos[0]for j in pos[2]if abs(i-j)<=120]]
    return dict(counts=count,verbs=cases,echo=echo)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('folder',type=Path)
    ap.add_argument('--write',action='store_true')
    args=ap.parse_args()
    z=main(args.folder)
    save('chiasm.json',z,args.write)
    print(z['counts'],len(z['verbs']),len(z['echo']))
    print({k:x for k,x in z['echo'].items()if x[1]or x[2]})
    for k,q in z['verbs'].items():
        for a,b,r in q:
            if any(('هي'in l and 'يه'in t)or('يه'in l and 'هي'in t)for _,l,t in r):print(k,a,b,r)
