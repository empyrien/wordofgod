"""Compare forecast triples with every available exact source triple, without a semantic dictionary."""
from anchor import *

def next_at(h,y,t):
    if t is None:return None
    return next((z for z,c in h if y+4<=z<=y+60 and c==tuple(t)),0)

def overlap(w,lo,hi,q3):
    return {tuple(w[j:j+3]) for j in range(lo,hi-1)
            if sum(len(s)>=4 for s in w[j:j+3])>=2 and tuple(map(fold,w[j:j+3])) not in q3}

def between(w,x,y,z,q3):
    # Extra check after scoring, removing even partial overlaps with a selected quotation.
    return overlap(w,x+4,y-1,q3)|overlap(w,y+4,z-1,q3)

def evaluate(f,q,arab):
    fs=json.load(open(HERE/'prefixes.json'))['forecasts']
    d,loc,idx=source(arab,q)
    assert d==json.load(open(HERE/'letters.json'))
    text=letters(arab)
    q3=index(q)[1]
    positions=defaultdict(list)
    for n,xs in loc.items():
        for i,(x,a) in enumerate(xs):
            for j in range(i+1,len(xs)):
                y,b=xs[j]
                if y-x>120:break
                if y-x<4 or not independent(a,b):continue
                for z,c in xs[j+1:]:
                    if z-x>120:break
                    if z-y>=4 and independent(a,c) and independent(b,c) and len({a[0],b[0],c[0]})>=2:
                        positions[a,b].append((n,x,y,c,z))
    requested=defaultdict(list)
    for j,r in enumerate(fs,1):requested[r[0]].append((j,r))
    detail=[];found=[];strict=[];counts=Counter()
    for k,m,raw in records(f):
        parts=[tokens(s) for s in paragraphs(raw)]
        w=[x for p in parts for x in p]
        h=hits(w,idx)
        if k in requested:
            for j,t in requested[k]:
                y=t[2]-1
                assert (y,tuple(t[4])) in h
                score=[next_at(h,y,v) for v in t[6:9]]
                detail.append([j,*[s+1 if s else s for s in score]])
                tag='control' if t[-1] else k[:2]
                counts[tag+'_issued']+=1
                for i,label in enumerate(['forecast','preceding','following']):
                    if score[i]!=None:counts[tag+'_'+label+'_eligible']+=1
                    if score[i]:counts[tag+'_'+label+'_correct']+=1
        for i,(x,a) in enumerate(h):
            for j in range(i+1,len(h)):
                y,b=h[j]
                if y-x>120:break
                if y-x<4 or (a,b) not in positions:continue
                ahead={c:z for z,c in reversed(h[j+1:]) if y+4<=z<=x+120}
                for n,lo,mid,c,hi in positions[a,b]:
                    if c not in ahead:continue
                    z=ahead[c]
                    phrases=overlap(w,x,z+3,q3)&overlap(text[n],lo,hi+3,q3)
                    within=between(w,x,y,z,q3)&between(text[n],lo,mid,hi,q3)
                    assert within<=phrases
                    strict.append([k,x+1,y+1,z+1,n,lo+1,mid+1,hi+1,[list(v) for v in sorted(within)]])
                    found.append([k,x+1,y+1,z+1,n,lo+1,hi+1,[list(v) for v in sorted(phrases)]])
    assert len(detail)==len(fs)
    return dict(counts=dict(counts),scores=sorted(detail),all_triples=sorted(found),between=sorted(strict))

if __name__=='__main__':
    r=evaluate(Path(sys.argv[1]),quran(sys.argv[2]),sys.argv[3])
    print(r['counts'],len(r['all_triples']),Counter(x[0] for x in r['all_triples']))
    print([x for x in r['all_triples'] if x[-1]][:3])
    write('between',r.pop('between'))
    write('comparisons',r)
