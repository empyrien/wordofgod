"""Locate Qur'anic fragments by continuous normalized letters across word boundaries."""
from collections import defaultdict,Counter
from pathlib import Path
from functools import lru_cache
from itertools import groupby
import sys, re, json, argparse
HERE=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(HERE.parent/'quotation-windows'))
from windows import tokens, quran, records, paragraphs, GROUP


@lru_cache(maxsize=150000)
def key(w):
    return w.replace('ئ','ي').replace('ؤ','و').replace('ة','ه').replace('ء','').replace('ا','')


def letters(words):
    out=[]
    pos=[]
    for i,w in enumerate(words):
        t=key(w)
        out.append(t)
        pos.extend([i]*len(t))
    return ''.join(out),pos


def qa(folder):
    raw=next(records(folder,'BB00002'))[2]
    pars=[tokens(w) for w in paragraphs(raw)]
    starts=[i for i,p in enumerate(pars) if 'بسم الله الرحمن الرحيم' in ' '.join(p)]
    assert len(starts)==111 and all(len(pars[i])==4 for i in starts)
    for n,(i,j) in enumerate(zip(starts,starts[1:]+[len(pars)+1]),1):
        w,p=[],[]
        for a in range(i+1,j-1):
            w.extend(pars[a])
            p.extend([a+1]*len(pars[a]))
        yield n,w,p


class Finder:
    def __init__(self,q,width=11):
        self.q=q
        self.width=width
        self.src={}
        self.idx={}
        for ref,words in q.items():
            s,pos=letters(words)
            self.src[ref]=s,pos
            for i in range(len(s)-width+1):
                k=s[i:i+width]
                self.idx[k]=None if k in self.idx else (ref,i)

    def hits(self,w,include12=False):
        s,pos=letters(w)
        d=self.width
        seen=set()
        hits=[]
        for i in range(len(s)-d+1):
            m=self.idx.get(s[i:i+d])
            if not m:continue
            a,j=m
            if a[0]==12 and not include12:continue
            t,where=self.src[a]
            l,r=0,d
            while i>l and j>l and s[i-l-1]==t[j-l-1]:l+=1
            ident=a,i-l,j-l
            if ident in seen:continue
            seen.add(ident)
            while i+r<len(s) and j+r<len(t) and s[i+r]==t[j+r]:r+=1
            start,end=pos[i-l],pos[i+r-1]+1
            b,e=where[j-l],where[j+r-1]+1
            hits.append((start,end,*a,b,e,l+r))
        return sorted(hits)


def addr(k):
    return '.'.join(map(str,k))


def dev(folder,q):
    find=Finder(q)
    for n,w,p in qa(folder):
        if n>65:break
        hits=find.hits(w)
        print(n,len(w),len(hits),' '.join(f'{s}.{v}' for a,b,s,v,j,k,m in hits if m>=12))


if __name__=='__main__':
    dev(Path(sys.argv[1]),quran(sys.argv[2]))
