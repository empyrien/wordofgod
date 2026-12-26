"""Compare two ordered name lists without repairing either.
python3 -B order.py RAW OUTPUT
"""
from collections import Counter,defaultdict
from pathlib import Path
from random import Random
import sys
from list_count import PIN,raw_text,items,fold,read,write
HERE=Path(__file__).resolve().parent
N=9999


def masks(a):
    ans=defaultdict(int)
    for j,w in enumerate(a):ans[w]|=1<<j
    return ans


def lcs(index,order):
    # Bit j is a unit increment of LCS length at prefix j+1.
    s=0
    for w in order:
        x=s | index[w]
        s=x & ~(x-((s<<1)|1))
    return s.bit_count()


def matched(a,b):
    t=[[0]*(1+len(b)) for _ in range(len(a)+1)]
    for i,x in enumerate(a,1):
        for j,y in enumerate(b,1):
            t[i][j]=t[i-1][j-1]+1 if x==y else max(t[i-1][j],t[i][j-1])
    i,j=len(a),len(b)
    path=[]
    while i and j:
        if a[i-1]==b[j-1]:
            path.append((i,j))
            i-=1
            j-=1
        elif t[i-1][j]>=t[i][j-1]:
            i-=1
        else:j-=1
    assert len(path)==lcs(masks(a),b)
    return path[::-1]


def exact(a,b):
    coordinates=defaultdict(list)
    for j,x in enumerate(b):coordinates[x].append(j)
    pairs={(i,j) for i,x in enumerate(a) for j in coordinates[x]}
    shifts=Counter(j-i for i,j in pairs)
    mx=max(shifts.values(),default=0)
    starts={}
    for i,j in pairs:
        if (i-1,j-1) in pairs:continue
        k=1
        while (i+k,j+k) in pairs:k+=1
        starts[i+1,j+1]=k
    mr=max(starts.values(),default=0)
    return dict(shift_matches=mx,shifts=' '.join(str(k) for k in sorted(shifts) if shifts[k]==mx),
                run=mr,starts=' '.join(f'{i}/{j}' for i,j in sorted(starts) if starts[i,j]==mr))


def permutations(b,kind,rng):
    arr=b[:]
    blocks=[b[j:j+19] for j in range(0,len(b),19)]
    assert all(len(a)==19 for a in blocks)
    for _ in range(N):
        if kind=='all':
            rng.shuffle(arr)
            yield arr
        elif kind=='units':
            rng.shuffle(blocks)
            yield sum(blocks,[])
        else:
            assert kind=='within'
            for block in blocks:rng.shuffle(block)
            yield sum(blocks,[])


def main(raw,out):
    a=[pair[0][1] for p,n,pair in items(raw_text(raw,PIN))]
    b=[fold(row['closing_3']) for row in read(HERE.parent/'two-names/names.csv')]
    assert len(a)==345 and len(b)==361
    rng=Random(361345)
    for _ in range(80):
        x,y=([rng.randrange(5) for _ in range(rng.randrange(30))] for _ in range(2))
        matched(x,y)
    stats=[]
    paths=[]
    hist=[]
    for cut in (19,0):
        u,v=a[cut:],b[cut:]
        idx=masks(u)
        freq=Counter(u)&Counter(v)
        for direction,c in [('forward',v),('reverse',v[::-1])]:
            coords=matched(u,c)
            score=len(coords)
            row=dict(drop=cut,direction=direction,distinct=len(freq),common=sum(freq.values()),
                     lcs=score,**exact(u,c))
            for i,j in coords:
                paths.append(dict(drop=cut,direction=direction,item=i+cut,
                                  row=cut+j if direction=='forward' else len(b)+1-j))
            for kind in ('all','units','within'):
                distro=Counter(lcs(idx,x) for x in permutations(c,kind,rng))
                tail=sum(n for s,n in distro.items() if s>=score)
                row[kind]=(tail+1)/(N+1)
                for s,n in sorted(distro.items()):
                    hist.append(dict(drop=cut,direction=direction,null=kind,length=s,count=n))
            stats.append(row)
            print(row)
    out.mkdir(exist_ok=True,parents=True)
    for name,data in [('order',stats),('paths',paths),('hist',hist)]:
        write(out/f'{name}.csv',' '.join(data[0]),data)


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
