"""Evaluate mandatory negative gates before materializing millions of overlapping queries.
python3 -B reject.py PREPARED LEADS DIRECTORY
"""
from collections import Counter,defaultdict
from bisect import bisect_left,bisect_right
from pathlib import Path
from random import Random
import csv,sys,json
from novelty import read


def conflicts(group):
    # Positive-length intervals overlap by at least half of the shorter iff
    # one contains the other's midpoint. Work in half-word units.
    assert all(u>l for i,f,l,u in group)
    start=sorted((2*l,2*u,i,f) for i,f,l,u in group)
    center=sorted((l+u,i,f,2*l,2*u) for i,f,l,u in group)
    points=[x[0] for x in center]
    after=[len(group)]*len(group)
    for j in range(len(group)-2,-1,-1):
        after[j]=j+1 if center[j][2]!=center[j+1][2] else after[j+1]
    k=0
    leading={}
    for mid,i,f,l,u in center:
        while k<len(start) and start[k][0]<=mid:
            a,b,j,g=start[k]
            if g not in leading or b>leading[g][0]:leading[g]=b,j
            if len(leading)>2:del leading[min(leading,key=leading.get)]
            k+=1
        other=None
        for g,(b,j) in leading.items():
            if f!=g and b>=mid:other=j
        x=bisect_left(points,l)
        if center[x][2]==f:x=after[x]
        if x<len(group) and points[x]<=u:other=center[x][1]
        if other is not None:yield i,other


def check():
    g=Random(25)
    for t in range(60):
        a=[(i,g.randrange(1+t%4),g.randrange(101),g.randrange(1,82)) for i in range(100)]
        a=[(i,f,l,l+x) for i,f,l,x in a]
        result=dict(conflicts(a))
        for i,f,l,u in a:
            rivals=[j for j,h,x,y in a if f!=h and (min(u,y)-max(l,x))*2>=min(u-l,y-x)]
            assert result.get(i) in rivals if rivals else i not in result


def repeated(t,b,r,cache):
    a,z=int(r['t1_min']),int(r['t2_max'])
    for j in range(int(r['core_word_begin']),int(r['core_word_end'])-11):
        if j not in cache:
            term=t[b[j]:b[j+12]]
            margin=6+len(term)*15//100
            cache[j]=(t.find(term)+len(term)+margin,t.rfind(term)-margin)
        before,after=cache[j]
        if before<=a or after>=z:return j
    return None


def run(prep,leads,out):
    check()
    groups=defaultdict(list)
    reject={}
    rows=[]
    with leads.open() as f:
        rd=csv.DictReader(f,delimiter='\t')
        cols=rd.fieldnames
        for i,row in enumerate(rd):
            rows.append(row)
            l,u=int(row['union_word_begin']),int(row['union_word_end'])
            groups[row['witness']].append((i,row['family'],l,u))
            if int(row['min_net'])<12 or int(row['core_word_end'])-int(row['core_word_begin'])<12:
                reject[i]=('size','')
    for name,g in groups.items():
        for i,j in conflicts(g):
            if i not in reject:reject[i]=('other_family',j+1)
    print('After size and rivals',len(rows)-len(reject),flush=True)
    for name,fam,t,b in read(prep/'witnesses.tsv'):
        cache={}
        for i,*_ in groups.get(name,[]):
            if i in reject:continue
            j=repeated(t,b,rows[i],cache)
            if j is not None:reject[i]=('same_witness',j)
    out.mkdir()
    with (out/'eligible.tsv').open('w') as f:
        w=csv.DictWriter(f,cols,delimiter='\t',lineterminator='\n')
        w.writeheader()
        w.writerows(r for i,r in enumerate(rows) if i not in reject)
    with (out/'gates.csv').open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['proposal','reason','rival_proposal_or_repeated_word'])
        w.writerows([i+1,*reject.get(i,('continue',''))] for i in range(len(rows)))
    counts=dict(Counter(x for x,y in reject.values()),survive=len(rows)-len(reject),total=len(rows))
    print(counts)
    (out/'counts.json').write_text(json.dumps(counts,indent=2,sort_keys=True)+'\n')


if __name__=='__main__':
    if not __debug__:raise ValueError('Keep assertions enabled')
    run(*(Path(p) for p in sys.argv[1:]))
