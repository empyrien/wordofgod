"""Collate the order of the Book of the Spirit by interior wording.
python3 -B spirit.py RAW OOL_17_PDF PRV_09_PDF OUT
pypdf 6.21.4. Positions in a PDF mean the extracted text in reading order.
"""
import sys
import hashlib
import unicodedata as ud
from pathlib import Path
from collections import defaultdict,Counter
from bisect import bisect_right
from itertools import accumulate
from statistics import median_low

from pypdf import PdfReader
from measure import write


KNOWN=['71b1050b5c9d17a0b744c53d07090f4b9fa0ef33d15067a15694c77c40204d79',
       '4a50aba32f68992a5552df7729037b0685facddbfa6497c5aaa30b42ec9a956b']
FORM='بسماللهالرحمنالرحيم'
N=17


def clean(x):
    t=ud.normalize('NFKD',x).translate(str.maketrans('یىکۀة','ييكهه'))
    return ''.join(v for v in t if 'ء'<=v<='ي' and v!='ـ' or v in 'گچژپ')


def inventory(raw):
    texts=[]
    for line in (raw/'forms.tsv').open():
        if not line.startswith('BB00009'):continue
        _,p,*w=line.split()
        s=clean(''.join(w))
        if s==FORM:texts.append({})
        else:texts[-1][int(p)]=s
    assert len(texts)==309 and all(texts)
    return [(min(w),max(w),''.join(w.values()))for w in texts]


def grams(s,trim=0):
    for j in range(trim,len(s)-trim-N+1):
        yield s[j:j+N],j


def index(texts):
    owners={}
    for i,(p,q,s) in enumerate(texts,1):
        for g,j in grams(s):
            owners[g]=(i,j) if g not in owners else None
    return {g:(i,j) for g,v in owners.items() if v for i,j in [v] if
            25<=j and j+N<=len(texts[i-1][-1])-25}


def extract(path):
    pages=[clean(p.extract_text())for p in PdfReader(path).pages]
    ends=list(accumulate(map(len,pages)))
    return ''.join(pages),lambda i:bisect_right(ends,i)+1


def separated(xs):
    c=0;last=-N
    for x in sorted(xs):
        if x>=last+N:c+=1;last=x
    return c


def placement(texts,idx,path,source):
    data,page=extract(path)
    hits=defaultdict(list)
    for g,j in grams(data):
        if g in idx:
            i,k=idx[g]
            hits[i].append((j,k))
    rows=[]
    usable=Counter(i for i,j in idx.values())
    for i,(p,q,s)in enumerate(texts,1):
        # Group by diagonal. Separate occurrences of the same chapter
        # give distinct groups even where two copies are adjacent.
        cases=[]
        for j,k in sorted(hits[i],key=lambda z:z[0]-z[1]):
            if not cases or j-k>cases[-1][0][0]-cases[-1][0][1]+max(80,len(s)//2):
                cases.append([])
            cases[-1].append((j,k))
        cases.sort(key=lambda c:-len({k for j,k in c}))
        for v,c in enumerate(cases or [[]],1):
            matches=len({k for j,k in c})
            segments=min(separated({k for j,k in c}),separated({j for j,k in c}))
            grade=('strong' if segments>=3 and matches>=.06*usable[i] else
                   'weak' if c else 'none')
            r=dict(source=source,unit=i,p=p,q=q,length=len(s),unique=usable[i],
                occurrence=v,matches=matches,separate=segments,grade=grade)
            if c:
                lo=min(j for j,k in c);hi=max(j+N-1 for j,k in c)
                start=median_low(j-k for j,k in c)
                r.update(first=page(lo),last=page(hi),start=start+1,
                    left=lo+1,right=hi+1,bi=data[:lo].count(FORM))
            rows.append(r)
    order=sorted((r for r in rows if r['grade']=='strong'),key=lambda r:r['left'])
    blocks=[]
    for rank,r in enumerate(order,1):
        r['rank']=rank
        i=r['unit']
        if not blocks or i!=blocks[-1]['end']+1:
            blocks.append(dict(source=source,begin=i,start_p=r['p'],a=r['first'],rank=rank))
        b=blocks[-1]
        b.update(end=i,end_p=r['q'],b=r['last'],units=1+i-b['begin'])
    counts=Counter(r['grade']for r in rows if r['occurrence']==1)
    sm=dict(source=source,letters=len(data),formulas=data.count(FORM),
        **{k:counts[k]for k in ['strong','weak','none']},
        additional=sum(r['occurrence']>1 for r in order),blocks=len(blocks))
    return rows,blocks,sm


def run(raw,a,b,out):
    texts=inventory(raw)
    idx=index(texts)
    results=[[],[],[]]
    for k,(p,tag) in enumerate(((a,'17'),(b,'09'))):
        assert hashlib.sha256(p.read_bytes()).hexdigest()==KNOWN[k]
        rows,blocks,sm=placement(texts,idx,p,tag)
        print(sm)
        for u,v in zip(results,(rows,blocks,[sm])):u.extend(v)
    for k,res in zip(['matches','blocks','summary'],results):
        write(out/('spirit-'+k+'.csv'),res)


if __name__=='__main__':
    assert clean('بِسم اللّه الرّحمن الرّحیم')==FORM
    run(*map(Path,sys.argv[1:]))
