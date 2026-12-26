"""Evaluate the repeated-introduction test with coordinates, no passage export.
python3 -B measure.py RAW QURAN OUT
"""
import csv
import json
import math
import sys
from collections import Counter,defaultdict
from pathlib import Path
from bisect import bisect_left,bisect_right
import numpy as np
import slots as s

R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R/'nineteen-rivers'))
from test_roles import primary,fold

KNOWN={'BB00002':'Q012','BB00006':'Q002','BB00008':'Q002'}


def inputs(raw,q):
    yield from primary(raw)
    for u in json.loads(q.read_text()):
        h='Q%03d'%u['id']
        rows=[]
        for r in u['verses']:
            words=[v for word in r['text'].split() if (v:=fold(word.replace('ٰ','ا')))]
            rows.append((r['id'],words))
        yield h,'QU','ar',rows


def pathpairs(p,h):
    # Reconstruct both columns of the exact path including its host locations.
    best=[1]*len(p)
    prev=[-1]*len(p)
    for j in range(len(p)):
        for i in range(j-1,-1,-1):
            d=p[j]-p[i]
            if d>s.GAP:break
            if d and h[j]-h[i]>=s.DIL*d and best[i]>=best[j]:
                best[j]=best[i]+1
                prev[j]=i
    j=best.index(max(best))
    pairs=[]
    while j>=0:
        pairs.append((p[j],h[j]))
        j=prev[j]
    return pairs[::-1]


def order(sco):
    score,number,path=sco
    return score,int(number),path


def identify(works,words,frames,arms,cross):
    starts=[w[5] for w in works]
    at=np.array(starts)
    keys={f:i for i,f in enumerate(dict.fromkeys(w[1] for w in works))}
    fam=np.array([keys[w[1]] for w in works])
    frame_fam=np.array([fam[i] for i,_ in frames])
    def hits(arm):
        f,p,h=s.find_hits(works,arms[arm])
        if cross:
            take=frame_fam[f]!=fam[np.searchsorted(at,p,'right')-1]
            f,p,h=(v[take] for v in (f,p,h))
        return f,p,h
    shifted=hits(s.SHIFT)
    moved=defaultdict(float)
    nh=len(shifted[0])
    sh=s.scan(*shifted)
    for score,f,_ in sh:moved[f]=max(score,moved[f])
    del shifted
    F,P,H=hits(0)
    reverse=s.scan(F,P,-H)
    floor=max([0.]+[x[0] for x in reverse])
    candidates=s.scan(F,P,H)
    stats=dict(cross_only=cross,links=len(F),moved_links=nh,clusters=len(candidates),
        clusters_reversed=len(reverse),clusters_displaced=len(sh),reverse_floor=floor,
        displaced_max=max(moved.values(),default=0.),forward_max=max([0.]+[x[0] for x in candidates]))
    check={h:dict(source=t,frames=0,hits=0,clusters=0,largest=0,span=0,passed=0)
           for h,t in KNOWN.items()}
    for f,(i,t) in enumerate(frames):
        h=works[i][0]
        if h not in check:continue
        take=P[np.searchsorted(F,f,'left'):np.searchsorted(F,f,'right')]
        a=starts[next(i for i,w in enumerate(works) if w[0]==KNOWN[h])]
        b=starts[starts.index(a)+1]
        check[h]['frames']+=1
        check[h]['hits']+=int(((take>=a)&(take<b)).sum())
    visited=set()
    passed={}
    table=[]
    paths=[]
    counts=Counter()
    for score,f,path in sorted(candidates,key=order,reverse=True):
        src=bisect_right(starts,path[0])-1
        (i,t)=frames[f]
        assert src==bisect_right(starts,path[-1])-1
        h,fm,ids,off,_,origin=works[i]
        b,bfm,_,boff,_,ba=works[src]
        prob=min(1.,len(candidates)*10.**-max(0.,score))
        known=KNOWN.get(h)==b
        length=len(path)
        span=path[-1]-path[0]
        if known:
            z=check[h]
            z['clusters']+=1
            z['largest']=max(z['largest'],length)
            z['span']=max(z['span'],span)
        if length<s.MINL:continue
        counts['length']+=1
        if span<s.SPAN:continue
        counts['span']+=1
        counts['bound']+=int(prob<=s.ALPHA)
        qualifies=prob<=s.ALPHA and score>=s.MARGIN+max(floor,moved[f])
        counts['margin']+=int(qualifies)
        if known and qualifies:check[h]['passed']+=1
        selected=qualifies and fm not in visited
        if selected:visited.add(fm)
        if not (qualifies or known or len(table)<20):continue
        row=dict(mode='different' if cross else 'all',host=h,base=b,frame=int(f),
            opener=words[t],slots=length,first_letter=path[0]-ba+1,
            last_letter=path[-1]-ba+1,span=span,score=score,bound=prob,
            reverse=floor,displaced=moved[f],pass_screen=int(qualifies),
            selected=int(selected),same_family=int(fm==bfm),known=int(known))
        table.append(row)
        if not selected:continue
        left=np.searchsorted(F,f,'left')
        right=np.searchsorted(F,f,'right')
        lo=left+np.searchsorted(P[left:right],path[0])
        while lo>left and P[lo]-P[lo-1]<=s.GAP:lo-=1
        hi=lo+1
        while hi<right and P[hi]-P[hi-1]<=s.GAP:hi+=1
        pairs=pathpairs(P[lo:hi].tolist(),H[lo:hi].tolist())
        assert path==[p for p,_ in pairs]
        first=bisect_left(off,pairs[0][1]-origin)-1
        last=bisect_left(off,pairs[-1][1]-origin)-1
        row['skipped']=int((ids[first:last+1]==t).sum())-length
        row['covered_letters']=s.K+sum(min(s.K,j-i)for i,j in zip(path,path[1:]))
        row['base_letters']=span+s.K
        row['first_word']=bisect_right(boff,path[0]-ba)
        row['last_word']=bisect_right(boff,path[-1]-ba+s.K-1)
        for order_n,(p,q) in enumerate(pairs,1):
            slot=bisect_left(off,q-origin)
            assert ids[slot-1]==t and off[slot]==q-origin
            assert np.array_equal(works[src][4][p-ba:p-ba+s.K],works[i][4][q-origin:q-origin+s.K])
            paths.append(dict(mode=row['mode'],host=h,base=b,frame=int(f),step=order_n,
                    word=slot+1,letter=q-origin+1,base_letter=p-ba+1,base_word=bisect_right(boff,p-ba)))
        passed[fm]=(h,b,f,tuple(path))
    stats.update(stages=counts,named=check,winners=len(visited))
    return stats,table,paths,passed


def write(path,rows):
    if not rows:return
    with path.open('w',newline='') as fd:
        out=csv.DictWriter(fd,fieldnames=list(dict.fromkeys(k for r in rows for k in r)),lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def evaluate(text):
    works,words=s.load(text)
    assert all(0x600<=ord(c)<0x700 for word in words for c in word)
    frames,arms=s.find_slots(works)
    stats=dict(works=len(works),families=len({w[1]for w in works}),
        words=sum(len(w[2]) for w in works),letters=sum(len(w[4]) for w in works),
        frames=len(frames),hosts=len(set(w for w,_ in frames)),slots=arms[0].shape[1])
    print(stats,flush=True)
    result=[];paths=[];tests=[]
    for is_cross in (False,True):
        details,rows,source,passed=identify(works,words,frames,arms,is_cross)
        result.extend(rows);paths.extend(source);tests.append(passed)
        stats['cross' if is_cross else 'all']=details
        print(details,flush=True)
    stats['same_path_both']=[f for f,w in tests[1].items() if tests[0].get(f)==w]
    return stats,result,paths


def main(raw,q,out):
    out.mkdir(parents=True,exist_ok=True)
    st,rows,paths=evaluate(inputs(raw,q))
    (out/'summary.json').write_text(json.dumps(st,indent=2)+'\n')
    write(out/'candidates.csv',rows)
    write(out/'paths.csv',paths)


if __name__=='__main__':main(*map(Path,sys.argv[1:]))
