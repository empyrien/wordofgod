"""Check the previously registered openings and compare the following forms.
python3 -B twenty_score.py WORK_DIRECTORY NEW_OUTPUT
"""
from collections import Counter,defaultdict
from functools import lru_cache
import csv,hashlib,sys
from pathlib import Path
from twenty_find import feeds,back,final,writed

PLAN="36969a9909ef105e6273aa9f321b565d83ee6b52e02fc79462726f47a0a99f89"
MARK="ذي"
REG=Path("invocation-starts/starts.csv")


def lcs(a,b):
    """Count distinct optimal alignments by position, including the empty one."""
    @lru_cache(None)
    def best(i,j):
        if i==len(a)or j==len(b):return 0,1
        x,y=best(i+1,j),best(i,j+1)
        k,c=best(i+1,j+1)
        match=a[i]==b[j] and bool(a[i])
        n=max(x[0],y[0],k+int(bool(match)))
        count=(x[1]if x[0]==n else 0)+(y[1]if y[0]==n else 0)-(c if k==n else 0)
        if match and k+1==n:count+=c
        return n,count
    return best(0,0)


def comp(label,a,b):
    p=Counter(w for w in a if w);q=Counter(w for w in b if w)
    same=sum(x==y and bool(x)for x,y in zip(a,b))
    similar=sum((p&q).values())
    n,m=lcs(a,b)
    return dict(**label,given=len(a),target=len(b),n_types=len(p),target_types=len(q),
                types=len(p.keys()&q.keys()),multiset=similar,exact=same,
                ordered=n,alignments=m,missing=" ".join(sorted((p-q).elements())),
                extra=" ".join(sorted((q-p).elements())))


def sequence(record,sites,w,loc,ops):
    out=[]
    for k,(i,j)in enumerate(sites):
        stop=back(w,sites[k+1][0]) if k+1<len(sites) else final(w,j,ops)
        if stop is None:
            out.append((None,loc[i]));continue
        assert 1<=stop-j<=6
        out.append((w[j:stop],loc[i]))
    assert len(out)==record["starts"]
    return out


def checklist(row,seq,index):
    had=[w for w,p in seq if w and MARK in w]
    earlier=[w for w,p in seq if w and MARK not in w]
    first=next((j for j,(w,p)in enumerate(seq,1)if w and MARK in w),0)
    late=next((j for j,(w,p)in enumerate(seq,1)if w and MARK not in w and j>first),0) if first else 0
    key=Counter(l[0]for l in had)
    top=min(key,key=lambda x:(-key[x],x)) if key else ""
    left=set(v[-1]for v in earlier)
    right=set(v[-1]for v in had)
    enough=(len(had)>=10 and len(earlier)>=10 and len(left)>=4
            and top.startswith("ال") and key[top]>=5 and key[top]*2>=len(had))
    at=sum(z+"ات"in right for z in left)
    yn=sum(z+"ين"in right for z in left)
    true=(enough and len(seq)>=40)
    known=(row["family"]=="BB00005" and row["first"]in ("1194.1","1196.1")) or top=="القرب"
    return dict(run=index,**{k:row[k]for k in ("panel","pin","family","first","formula","starts","terms")},
        base=top,base_count=key[top],marked=len(had),unmarked=len(earlier),types=len(left),
        first_dhi=first,after_dhi=late,has_shape=int(enough),long_enough=int(true),
        seen=int(known),score=int(true and not known),at=at,yn=yn,
        pass_at=int(4*at>=3*len(left))if left else "",pass_yn=int(4*yn<=len(left))if left else "",
        selected=0)


def movements(label,x,y):
    assert len(x)==len(y)
    for r in range(len(y)):
        z=y[r:]+y[:r]
        yield dict(**label,rotation=r,hits=sum(bool(i)and i==j for i,j in zip(x,z)))


def holes(label,p,r):
    assert len(p)==len(r)+1
    for i,w in enumerate(p):
        b=r[:i]+[""]+r[i:]
        good=[j+1 for j,(x,y)in enumerate(zip(p,b))if x==y and x]
        bad=[j+1 for j in range(len(p))if j!=i and (j+1)not in good]
        yield dict(**label,slot=i+1,expect=w,hits=len(good),misses=" ".join(map(str,bad)))


def measures(p,q,tag):
    a=[w[-1]for w in p[:20]]
    b=[w[-1]for w in q[40:]]
    return [comp(dict(group=tag,ending=post or "-"),[w+post for w in a],b)for post in ("","ات","ين")]


def triple(data):
    detail=[];by=[];rot=[];gaps=[];distinct=[]
    for i,z in enumerate(data,1):
        a=[w[-1]for w in z[:20]]
        c=[w[-1]for w in z[40:]]
        for k,name in enumerate(a,1):
            predicted=name+"ات"
            detail.append(dict(part=i,position=k,original=name,between=z[19+k][-1],
               expected=predicted,actual=c[k-1] if k<=len(c) else "",
               matches=" ".join(str(j+41)for j,x in enumerate(c)if x==predicted),
               in_position=int(k<=len(c)and c[k-1]==predicted)))
        by+=measures(z,z,"invocation"+str(i))
        if len(c)==20:rot+=list(movements(dict(test="last20",side="ending"),[s+"ات"for s in a],c))
        if len(c)==19:
            for tag,t in (("plural",[s+"ات"for s in a]),("parallel",[w[-1]for w in data[0][40:]])):
                gaps+=list(holes(dict(test=tag),t,c))
        for k,w in enumerate(z,1):
            distinct.append(dict(group=i,item=k,head=w[0],dhi=int(MARK in w),last=w[-1]))
    return detail,by,rot,gaps,distinct


def check():
    assert lcs("abc","ac")== (2,1) and lcs("aaa","aa")== (2,3)
    assert lcs("abc","bac")== (2,2) and lcs("ab","cd")== (0,1)
    assert [x["slot"]for x in holes({},list("xyyyz"),list("xyyz"))if x["hits"]==4]==[2,3,4]


def analyse(base,out):
    check()
    assert hashlib.sha256(REG.read_bytes()).hexdigest()==PLAN
    with REG.open(encoding="utf8",newline="")as f:frozen=list(csv.DictReader(f))
    records=[];broader=[];seen={};by={};counts=defaultdict(Counter)
    for i,(row,w,loc,ops,sites)in enumerate(feeds(base,counts),1):
        assert frozen[i-1]=={k:str(v)for k,v in row.items()}
        seq=sequence(row,sites,w,loc,ops)
        r=checklist(row,seq,i);records.append(r)
        if row["pin"]=="BB00005":by[row["first"]]=[x for x,p in seq]
        if r["score"]:
            key=("other BB"if r["panel"]=="BB"else r["panel"],r["base"])
            seen[key]=min(seen.get(key,(r["pin"],sites[0][0],i)),(r["pin"],sites[0][0],i))
        if r["has_shape"]:
            a=[s[-1]for s,p in seq if s and MARK not in s]
            b=[s[-1]for s,p in seq if s and MARK in s]
            for suff in ("","ات","ين"):
                result=comp(dict(run=i,ending=suff or "-"),[z+suff for z in a],b)
                eligible=len(a)>=20 and len(b)>=20 and all(x and MARK in x for x,p in seq[-20:])
                result.update(eligible=int(eligible),position_hits=sum(x+suff==y for x,y in zip(a[:20],b[-20:]))if eligible else "",
                              repeat_mode=max(Counter(b[-20:]).values()) if eligible else "")
                broader.append(result)
    assert len(frozen)==len(records)
    for p,k,i in seen.values():records[i-1]["selected"]=1
    x,y=by["1194.1"],by["1196.1"]
    assert len(x)==60 and len(y)==59 and all(x)and all(y)
    detail,scores,rot,gaps,units=triple([x,y])
    m,n=by["1088.1"],by["1091.1"]
    assert len(m)==len(n)==37 and all(m)and all(n)
    for label,side in (("head",0),("ending",-1)):
        a,b=[[l[side]for l in group]for group in (m,n)]
        rot+=list(movements(dict(test="paired37",side=label),a,b))
        scores.append(comp(dict(group="paired37",ending=label),a,b))
    out.mkdir()
    tables=dict(register=records,broad=broader,blocks=detail,comparisons=scores,rotations=rot,gaps=gaps,units=units)
    for name,t in tables.items():writed(out,name,list(t[0]),t)
    print(len(records),"profiles;",len(seen),"other eligible names")
    for r in records:
        if r["starts"]>=37:print(r["run"],r["pin"],r["first"],r["starts"],r["terms"],r["base"],
                                 r["first_dhi"],r["types"],r["at"],r["yn"])


if __name__=="__main__":
    check()
    if len(sys.argv)>1:analyse(*map(Path,sys.argv[1:]))
