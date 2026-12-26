"""Count only. Use already indexed volumes, never score text in this script.
python3 -B bound_count.py RAW OUT
"""
from measure import R,Path,sys,Counter,write,primary,json
import gzip
import bound as b
from collections import defaultdict


def library():
    docs=json.load(gzip.open(R/'tablet-order/sequence/sequence-positions.json.gz'))['books']
    books={h:[x for _,x in v] for h,v in sorted(docs.items()) if h.startswith('INBA')}
    assert len(books)==39
    return books


def count(raw,out):
    index=library()
    known={w for book in index.values() for w in book if w}
    t=b.R={w:(f,l,[p for _,p in ps]) for w,f,l,ps in primary(raw) if w in known}
    cover=[]; dis=[]; counts=[]
    for a,c in b.FRAMES:
        best={}
        for book,all_ids in index.items():
            ids=[w for w in dict.fromkeys(all_ids) if w in t]
            for lang in ('ar','fa'):
                group=[w for w in ids if t[w][1]==lang]
                # Collect alternatives by frame once per volume-language pair.
                bank=defaultdict(list)
                for w in group:
                    f,_,h=t[w]
                    for i,j,k in b.frames(h,(a,c)):
                        bank[k].append((f,h[i][j]))
                possible=0
                for z,w in enumerate(group):
                    f,_,h=t[w]
                    key=[x for x in group if t[x][0]!=f]
                    hits=[]
                    for i,j,k in b.frames(h,(a,c)):
                        if hits and hits[-1][0]==i and j-hits[-1][1]<b.GAP:continue
                        xs={v for fam,v in bank[k] if fam!=f}
                        if xs and not any(b.near(h[i][j],x) for x in xs):hits.append((i,j))
                    hits=hits[:b.CAP]
                    if z==0 or z%71==0 or len(hits)>=b.W:
                        assert hits==b.readout(h,key,(a,c))
                    n=len(hits)
                    if n>=b.W:possible+=1
                    if f not in best or (n,w,key)>best[f][0]:
                        best[f]=((n,w,key),book,lang)
                cover.append(dict(left=a,right=c,volume=book,language=lang,
                        distinct=len(group),frames=len(bank),candidates=possible))
        included=0
        for lang in ('ar','fa','all'):
            rows=[(item[0],f,book) for f,(item,book,l) in best.items() if lang in (l,'all')]
            distr=Counter(n for n,f,book in rows)
            for n,k in sorted(distr.items()):
                dis.append(dict(left=a,right=c,language=lang,words=n,families=k))
            ok=sum(n>=b.W for n,_,_ in rows)
            counts.append(dict(left=a,right=c,language=lang,families=len(rows),nonzero=len(rows)-distr[0],
                ten=sum(n>=10 for n,_,_ in rows),eligible=ok,maximum=max(distr,default=0)))
            print(counts[-1],flush=True)
            if lang=='all':included=ok
        if included>=b.MINFAM:break
    write(out/'bound-volumes.csv',cover)
    write(out/'bound-summary.csv',counts)
    write(out/'bound-lengths.csv',dis)


if __name__=='__main__':
    b.selftest()
    count(*map(Path,sys.argv[1:]))
