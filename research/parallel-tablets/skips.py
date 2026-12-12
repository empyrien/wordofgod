"""Fixed whole-word eyeskip test at ten previously located matches."""
from addresses import *
RUNS=[(197,317),(322,357),(369,384),(400,431),(434,581),
      (596,613),(627,666),(686,695),(719,736),(749,758)]


def cuts(books,d,check=False):
    w=books[101]
    spans=[(i-1+d,j+d) for i,j in RUNS]
    rows=[]
    for n,(a,b) in enumerate(spans):
        other=17 if n%2==0 else 96
        best=None
        left=spans[n-1][1] if n else 0
        right=spans[n+1][0] if n+1<len(spans) else len(w)
        for i in range(max(1,left,a-45),a+1):
            for j in range(b,min(right,b+45-(a-i))+1):
                l=0
                while l<min(i,j-i) and w[i-l-1]==w[j-l-1]:
                    l+=1
                if l:
                    item=(l,sum(map(len,w[i-l:i])),i-a+b-j,-i,-j)
                    if best is None or item>best:best=item
        result=dict(run=n+1,words=0,letters=0,qualifies=False)
        if best:
            l,z,extra,ii,jj=best
            i,j=-ii,-jj
            result.update(words=l,letters=z,qualifies=l>=2 and z>=8,
                          extra=-extra,retained=[i,j+1])
            if check:
                seq=w[i-6:i]+w[j:j+6] if i>=6 and j+6<=len(w) else []
                result.update(other=other,joins=[k+1 for k in range(len(books[other])-11)
                                               if books[other][k:k+12]==seq])
        rows.append(result)
    return rows


def run(root):
    books={n:w for n,w,p in qa(root) if n in (17,96,101)}
    obs=cuts(books,0,True)
    counts=Counter()
    lengths=Counter()
    for d in range(1-RUNS[0][0],len(books[101])-RUNS[-1][1]+1):
        r=cuts(books,d)
        counts[sum(a['qualifies'] for a in r)]+=1
        lengths[max(a['words'] for a in r)]+=1
    print(obs,counts,lengths)
    return dict(runs=RUNS,actual=obs,qualifying_counts=counts,maximum_lengths=lengths,
                placements=sum(counts.values()))


if __name__=='__main__':
    a=cli()
    save('skips.json',run(a.collection),a.write)
