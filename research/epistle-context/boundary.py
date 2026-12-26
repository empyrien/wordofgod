"""Trace a physically delimited prayer and its continuation separately.
python3 -B boundary.py RAW OUT typed23.docx ms39.docx typed61.docx typed92.docx
The DOCX results cover transcriptions, never facsimile authentication.
"""
import csv
import random
import re
import sys
from pathlib import Path
from difflib import SequenceMatcher

import prayers
from typed import paras,letters,align


def page_text(doc):
    parts,loc=[],[]
    page=0
    for n,p in enumerate(paras(doc)):
        m=re.match(r'^\s*(?:\[\s*(\d+)\s*\]|[*\s]*ص\s*(\d+)[*\s]*)',p)
        if m:
            page=int(m[1] or m[2])
            p=p[m.end():]
        x=letters(p)
        parts.append(x)
        loc.extend([(page,n)]*len(x))
    return ''.join(parts),loc


def least(q,s):
    """Exact unit edit distance of q to any substring, free starts, earliest end.
    Myers bit-vector recurrence with zero-cost first row. Check against plain DP.
    """
    mask={}
    for i,c in enumerate(q):
        mask[c]=mask.get(c,0)|(1<<i)
    up,down=-1,0
    best=dist=len(q)
    stop=0
    top=1<<(dist-1)
    width=(top<<1)-1
    for i,x in enumerate(s,1):
        eq=mask.get(x,0)
        vertical=eq|down
        h=(((eq&up)+up)^up)|eq
        pos=down|~(up|h)
        neg=up&h
        dist+=bool(pos&top)-bool(neg&top)
        if dist<best:
            best,stop=dist,i
        pos<<=1
        neg<<=1
        up=(neg|~(vertical|pos))&width
        down=(pos&vertical)&width
    return best,stop


def tests():
    rng=random.Random('whole piece')
    for _ in range(330):
        q,s=[''.join(rng.choices('abcde',k=rng.randint(1,n))) for n in (52,113)]
        _,end,cost,_=align(q,s)
        assert least(q,s)==(cost,end)
    assert least('xyz','axbcxyzd')==(0,7)


def trace(q,s):
    # All letter positions compete. The seed is checked on the best interval.
    # Also report another non-overlapping copy if its cost is at most 20%.
    pool=[(0,len(s))]
    found=0
    while pool and found<6:
        d,b,gap=min((least(q,s[a:b]),b,(a,b)) for a,b in pool)
        cost,end=d
        if found and cost>.2*len(q):
            break
        a,b=gap
        e=a+end
        if e<=a:
            break
        start=max(a,e-len(q)-cost)
        l,r,edits,parts=align(q,s[start:e])
        l+=start
        r+=start
        assert r==e and edits==cost
        run=SequenceMatcher(None,q,s[l:r],autojunk=False).find_longest_match(0,len(q),0,r-l).size
        yield l,r,cost,run
        found+=1
        pool.remove(gap)
        pool.extend((lo,hi) for lo,hi in [(a,l),(r,b)] if hi-lo>=len(q)*.8)


def main(raw,out,*books):
    tests()
    prayers.QUERIES={'Opening':('BH04461',1,3),'Coda':('BH04461',4,5)}
    prayers.NAMED={k:['BH00018','BH02524'] for k in prayers.QUERIES}
    prayers.main(raw,out)
    w={}
    for ln in (raw/'forms.tsv').open(encoding='utf8'):
        if ln.startswith('BH04461\t'):
            _,n,*v=ln.split()
            w[int(n)]=v
    assert [sum(len(w[i]) for i in range(l,r+1)) for _,l,r in prayers.QUERIES.values()]==[120,84]
    assert len(books)==4
    with (out/'witnesses.csv').open('w') as f:
        tab=csv.writer(f,lineterminator='\n')
        tab.writerow('book piece number letters matched_span edit_cost longest_exact_run ten_seed within_20pct start_page end_page start_docx end_docx offset end'.split())
        for volume,doc in zip([23,39,61,92],books):
            s,ref=page_text(doc)
            for name,(_,lo,hi) in prayers.QUERIES.items():
                q=letters(''.join(''.join(w[n]) for n in range(lo,hi+1)))
                for n,(a,b,c,run) in enumerate(trace(q,s),1):
                    tab.writerow([volume,name,n,len(q),b-a,c,run,int(run>=10),int(c<=.2*len(q)),
                                  ref[a][0],ref[b-1][0],ref[a][1],ref[b-1][1],a,b])


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
