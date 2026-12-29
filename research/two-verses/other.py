"""Find contiguous paragraphs containing a verse. See other-citations.md."""
from pathlib import Path
import bisect
import csv
import json
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from itertools import combinations

from placement.align import fold
from placement.deal import GROUPS, entries

SEED=9

@lru_cache(maxsize=120000)
def letters(w):
    return ''.join(c for c,_ in fold(w))

def clean(s):
    return ''.join(letters(w) for w in s.split())

def distance(a,b):
    if a==b: return 0
    d=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        col=[i]
        for j,y in enumerate(b,1):
            col.append(min(col[-1]+1,d[j]+1,d[j-1]+int(x!=y)))
        d=col
    return d[-1]

def index():
    seeds=defaultdict(list)
    queries={}
    for version in GROUPS:
        cells=[(pos,clean(s)) for pos,s in entries(version)]
        for i,(pos,x) in enumerate(cells[:-1]):
            for label,delta in [('poem',0),('displaced',2)]:
                # Rotate the set of possible second halves only.
                other,y=cells[1+((i+delta)%(len(cells)-1))]
                if min(len(x),len(y))<14:continue
                key=(label,version,i+1,pos+'+'+other)
                queries[key]=(x,y)
                for side,s in enumerate((x,y)):
                    for j in range(len(s)-SEED+1):
                        seeds[s[j:j+SEED]].append((key,side,j+side*len(x)))
    return seeds,queries

def spans(pos0,pos1,offsets,n):
    # At most floor(4n/3) letters. The two exact seeds do not have
    # to survive the least-edit alignment itself.
    high=4*n//3
    low=(3*n+3)//4
    for a in pos0:
        i=bisect.bisect_left(pos1,a+SEED)
        if i==len(pos1):break
        stop=pos1[i]+SEED
        for left in range(bisect.bisect_left(offsets,stop-high),bisect.bisect_right(offsets,a)):
            u=offsets[left]
            for right in range(bisect.bisect_left(offsets,max(stop,u+low)),bisect.bisect_right(offsets,u+high)):
                yield left,right

def paragraph(tokens,seeds,queries,counts):
    words=[letters(w) for w in tokens]
    text=''.join(words)
    hits={}
    for i in range(len(text)-SEED+1):
        matches=seeds.get(text[i:i+SEED])
        if not matches:continue
        for key,side,_ in matches:
            z=hits.setdefault(key,([],[]))[side]
            if not z or i!=z[-1]: z.append(i)
    if not hits:return
    counts['paragraph_with_seed']+=1
    offsets=[0]
    for w in words:offsets.append(offsets[-1]+len(w))
    for key,(one,two) in hits.items():
        if not one or not two:continue
        a,b=queries[key]
        pairs=set(spans(one,two,offsets,len(a)+len(b)))
        if not pairs:continue
        counts['both_seeds_'+key[0]]+=1
        best=None
        for u,v in pairs:
            target=text[offsets[u]:offsets[v]]
            e=distance(a+b,target)
            m=max(len(a+b),len(target))
            if 4*e>m:continue
            row=(Fraction(e,m),e,u+1,v,m)
            if best is None or row<best:best=row
        if best:yield key,best

def run(raw,out):
    assert distance("فلك","ملك")==1
    assert distance("ab","baa")==2
    assert list(spans([2],[15],[0,1,26],30))==[(0,2),(1,2)]
    seeds,queries=index()
    counts=Counter()
    counts.update('queries_'+q[0] for q in queries)
    meta={r['pin']:r for r in csv.DictReader((raw/'records.csv').open())}
    matches=[]
    by_para=defaultdict(list)
    with (raw/'forms.tsv').open() as f:
        for row in csv.reader(f,delimiter='\t',quoting=csv.QUOTE_NONE):
            if len(row)<3:continue
            pin,p,*words=row
            p=int(p)
            counts['paragraphs']+=1
            counts['tokens']+=len(words)
            info=meta[pin]
            for key,(_,ed,u,v,m) in paragraph(words,seeds,queries,counts):
                label,version,j,where=key
                counts['hits_'+label]+=1
                by_para[pin,p,label].append((version,j,u,v))
                matches.append([pin,p,label,version,j,u,v,ed,m,where,info['family'],info['lang'],info['panel']])
    overlaps=[]
    for (pin,p,label),rows in sorted(by_para.items()):
        for (a,i,u,v),(b,j,x,y) in combinations(sorted(rows),2):
            if a==b:continue
            k=min(v,y)-max(u,x)+1
            if k*2>=min(v-u+1,y-x+1):
                overlaps.append([pin,p,label,a,i,u,v,b,j,x,y,k])
    out.mkdir()
    for name,head,rows in [
        ('matches','pin paragraph arm version cell word_start word_end edits length location family lang panel',sorted(matches)),
        ('overlap','pin paragraph arm version_A cell_A start_A end_A version_B cell_B start_B end_B shared',overlaps)
    ]:
        with (out/(name+'.csv')).open('x') as f:
            w=csv.writer(f,lineterminator='\n')
            w.writerow(head.split())
            w.writerows(rows)
    (out/'counts.json').write_text(json.dumps(counts,sort_keys=True,indent=2)+'\n')
    print(counts, len(overlaps))

if __name__=='__main__':
    run(*map(Path,sys.argv[1:]))
