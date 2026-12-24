"""Score the two already committed templates. See root-order-plan.md.
python3 -B root_score.py COLLECTION NEW_DIRECTORY
"""
from itertools import permutations
from collections import Counter
from root_forecast import FIRST,SECOND,templates,target,jml,read,put,sys,Path,sha256


def lcs(a,b):
    r=[0]*(len(b)+1)
    for w in a:
        q=[0]
        for i,v in enumerate(b,1):q.append(max(q[-1],r[i],r[i-1]+int(w==v and bool(w))))
        r=q
    return r[-1]


def same(a,b):
    return sum(u==v and bool(v)for u,v in zip(a,b))


def assess(label,a,b,ranks,windows):
    expected=a[1:8]
    seen=b[1:8]
    assert len(expected)==len(seen)==7 and all(seen)
    hit=same(expected,seen)
    for k,s in enumerate((expected,expected[::-1])):
        for j in range(7):
            ranks.append(dict(**label,reverse=k,shift=j,exact=same(s[j:]+s[:j],seen)))
    row=ranks[-14:]
    other=max(r["exact"]for r in row[1:7])
    for j in range(len(a)-6):
        u=a[j:j+7]
        windows.append(dict(**label,offset=j+1,exact=same(u,seen),unordered=sum((Counter(u)&Counter(seen)).values())))
    n=lcs(a,seen)
    total=0;tail=0
    if n>=5:
        for p in permutations(seen):
            tail+=int(lcs(a,p)>=n);total+=1
    return dict(**label,pass_first=int(a[0]==b[0]),exact=hit,best_other=other,
                best_reverse=max(r["exact"]for r in row[7:14]),
                qualifies=int(hit>=5 and hit>other),unordered=sum((Counter(expected)&Counter(seen)).values()),
                any_unordered=sum((Counter(a)&Counter(seen)).values()),in_order=n,extreme=tail,draws=total)


def main(source,d):
    f=FIRST/"candidates.csv";g=SECOND/"jml.csv"
    assert sha256(f.read_bytes()).hexdigest()=="0a22bdefead8e2de58731f02805c86871964feb205478e23417cb029b5e137ab"
    assert sha256(g.read_bytes()).hexdigest()=="ba70e49afe44c5cbe289b58a032e8b30bfbb5d3722f146091c9d3bf54249d677"
    for file,rows in [(f,templates()),(g,jml(source))]:
        assert read(file)==[{k:str(v)for k,v in r.items()}for r in rows]
    d.mkdir()
    a,b=read(f),read(g)
    q=[t["nwr"]for t in b[2:]]
    rotations=[];windows=[];totals=[];words=[];paired=[]
    for j in (838,969,970):
        data=target(source,j);cut=2 if j==838 else 0
        given=[k["fold"]for k in data]
        m=[t["jml"if j==838 else"nwr"]for t in a]
        for i,r in enumerate(data):
            words.append(dict(**r,within=i-cut+1 if i>=cut else "",qdm=m[i-cut]if i>=cut else "",
                              from_jml=q[i]if j!=838 else "",raw_forecast=m[i],raw_hit=int(m[i]==given[i])))
        totals.append(assess(dict(source="qdm",paragraph=j),m,given[cut:],rotations,windows))
        if j!=838:
            totals.append(assess(dict(source="jml",paragraph=j),q,given,rotations,windows))
            paired.append(data)
    same_words=[dict(position=i,one=k["word"],two=v["word"],exact=int(k["word"]==v["word"]),fold=int(k["fold"]==v["fold"]))
                for i,(k,v)in enumerate(zip(*paired),1)]
    for name,rows in (("scores",totals),("words",words),("windows",windows),("rotations",rotations),("parallel",same_words)):
        put(d,name,rows)


if __name__=="__main__":main(*map(Path,sys.argv[1:]))
