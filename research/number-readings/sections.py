"""All outcomes long enough to compete with a fixed edit, no language filter."""
from bisect import bisect_right
from itertools import accumulate
from collections import Counter,defaultdict
from pathlib import Path
from operator import itemgetter
from positions import h,save,load,lex,corpus,train,score,edges
from reverse import rawbook,coord,apply,complete,string,listnums,HERE
from reverse_next import join_counts,aq_text
import sys


# Whole records as a conservative sensitivity check. Keep all of them in the search.
PRIOR={"BB00005","BB00381","BB00677","BH00027"}
ARMS=("steps","fixed","words")


def perm(n,arm,j):
    return tuple(sorted(range(n),key=lambda i:h(f"all-sections-v1/{arm}/{j}/{n}/{i}")))


def change(seq,arm,j=1):
    n=len(seq)
    if arm=="real":return tuple(accumulate(seq))
    p=perm(n,arm,j)
    if arm=="words":
        vals=tuple(accumulate(seq))
        return tuple(vals[i]for i in p)
    if arm=="fixed":
        it=iter(i for i in p if i and seq[i]!=1)
        p=tuple(i if not i or seq[i]==1 else next(it)for i in range(n))
    return tuple(accumulate(seq[i]for i in p))


def make(src,dst,local):
    target=aq_text(src)
    size={k:len(w)for k,w in target.items()if k}
    assert len(size)==190 and sum(size.values())==10307 and max(size.values())==178
    required={}; count=Counter()
    candidates=[]
    for k,f,ends,w,v in rawbook(src):
        who=k[:2]
        count[who]+=len(w)
        # Positive values mean a later eighth step can never reduce the sum.
        # A sentinel larger than any valid record excludes unvalued words.
        huge=10**12
        S=[0,*accumulate(a or huge for a in v)]
        for n in range(1,min(19,len(w))+1):
            t=min(b-a for a,b in zip(S,S[n:]))
            if t>=huge:continue
            key=who,n
            if key not in required or (t,k)<required[key][:2]:
                i=next(i for i in range(len(w)+1-n)if S[i+n]-S[i]==t)
                required[key]=(t,k,i+1)
        for i in range(len(w)-7):
            total=S[i+8]-S[i]
            if total>178:continue
            unit,word,_=coord(w,ends,i,False)
            for sec,budget in size.items():
                if budget<total:continue
                addr,cut,status=apply(v,i,budget,"sum")
                n=len(addr)
                assert 8<=n<=15 and tuple(S[i+j]-S[i]for j in range(1,n+1))==tuple(addr)
                stop=i+n
                assert stop==len(v)or addr[-1]==budget or not v[stop]or addr[-1]+v[stop]>budget
                follow=[]
                for t in (sec+1,sec+2):
                    if t not in size:follow.append(("last_section",(),None));continue
                    if cut>=len(v):follow.append(("exhausted",(),None));continue
                    if not complete(status) or any(not complete(u[0])for u in follow):
                        follow.append(("interrupted",(),None));continue
                    start=cut
                    p,cut,how=apply(v,cut,size[t],"sum")
                    follow.append((how,p,start+1))
                a,b=follow
                candidates.append(dict(section=sec,size=budget,source=k,family=f,start=i+1,
                        source_paragraph=unit,word=word,n=n,steps=string(v[i:stop]),positions=string(addr),
                        reason=status,valid=int(complete(status)),joins=join_counts(addr)[0],
                        next_start=a[2],next_status=a[0],following=string(a[1]),
                        then_start=b[2],then_status=b[0],thereafter=string(b[1])))
    assert sum(count.values())==6145662
    candidates.sort(key=itemgetter("section","source","start"))
    for j,r in enumerate(candidates):r["id"]=j+1
    dst.mkdir();local.mkdir()
    minimum=[dict(author=a,length=n,minimum=t,example=k,start=i) for (a,n),(t,k,i)in sorted(required.items())]
    save(dst/"minimum.csv",minimum)
    save(dst/"paths.csv",candidates)
    with (local/"routes.tsv").open("w")as out:
        for r in candidates:print(r["id"],r["section"],r["source"],r["start"],r["valid"],r["n"],r["steps"],file=out)
    with (local/"orders.tsv").open("w")as out:
        for kind in ARMS:
            for i in range(1,1000):
                for n in range(8,16):print(kind,i,n,*perm(n,kind,i),file=out)
    result=[]
    for sec in [*size,"all"]:
        z=[r for r in candidates if sec=="all" or r["section"]==sec]
        c=[r for r in z if r["valid"]]
        def identity(rows):
            values=set()
            locations=set()
            for r in rows:
                p=listnums(r["positions"]);t=r["section"]
                values.add(tuple(target[t][i-1]for i in p))
                locations.add((t,p))
            return len(values),len(locations)
        plain,locations=identity(c)
        pref={(r["section"],listnums(r["positions"])[:i]) for r in z for i in range(8,r["n"]+1)}
        result.append(dict(section=sec,size=size.get(sec,""),starts=sum(count.values())*(190 if sec=="all"else 1),
              fits=len(z),natural=len(c),paths=locations,texts=plain,prefixes=len(pref),
              source_starts=len({(r["source"],r["start"])for r in c}),records=len({r["source"]for r in c}),
              families=len({r["family"]for r in c}),outside_prior=sum(r["source"]not in PRIOR for r in c),
              longest=max((r["n"]for r in c),default=0)))
    save(dst/"extent.csv",result)
    print(result[-1],Counter(r["n"]for r in candidates),flush=True)
    print([(t["author"],t["length"],t["minimum"])for t in minimum if t["length"]>=12],flush=True)


def report(src,dst,local):
    z={r["id"]:r for r in load(dst/"paths.csv")}
    rows=load(local/"actual.csv")
    scores={r["id"]:int(r["score"])for r in rows}
    mx=load(local/"maxima.csv")
    assert len(scores)==len(rows)==sum(int(r["valid"])for r in z.values())
    codes,val=lex(src)
    aq=next(corpus(src,val,lambda pin:pin=="BH00001"))
    w={j:aq.words[aq.ends[j-1]:aq.ends[j]] for j in range(1,191)}
    checks=[];pairs=set()
    for u in rows+mx:
        t=z[u["id"]]
        n=int(t["n"])
        if "n"in u:assert int(u["n"])in(0,n)
        v=listnums(t["steps"])
        p=change(v,u.get("kind","real"),int(u.get("trial","0")))
        words=tuple(w[int(t["section"])][i-1]for i in p)
        pairs.update(edges(words))
        checks.append((words,int(u["score"])))
    # Include every matched pair under the first fixed comparison for selection.
    other={}
    for id in scores:
        t=z[id]
        words=tuple(w[int(t["section"])][i-1]for i in change(listnums(t["steps"]),"fixed"))
        pairs.update(edges(words))
        other[id]=words
    link=train(src,codes,val,pairs)
    assert all(score(words,link)==s for words,s in checks)
    fixed={id:score(words,link)for id,words in other.items()}
    ranks=[];selected=[]
    for length in [0,*sorted({int(q["n"])for q in z.values()if int(q["valid"])})]:
        keys=[k for k in scores if not length or int(z[k]["n"])==length]
        subset=[r for r in mx if int(r["n"])==length]
        assert len(subset)==2998
        for name,values in (("real",scores),("fixed",fixed)):
            top=max(keys,key=lambda k:(values[k],-int(k)))
            check=next(r for r in subset if r["kind"]==name)
            assert top==check["id"]and values[top]==int(check["score"])
            if length:selected.append(dict(trial=name,selection="length",rank=length,id=top,score=values[top]))
        champion=int(subset[0]["score"])
        comp={arm:1+sum(int(r["score"])>=champion for r in subset if r["kind"]==arm)for arm in ARMS}
        ranks.append(dict(n=length or "all",count=len(keys),id=subset[0]["id"],score=champion,**comp,of=1000))
    for name,values in (("real",scores),("fixed",fixed)):
        sources=set();sections=set()
        for id in sorted(scores,key=lambda k:(-values[k],int(k))):
            s,t=z[id]["family"],z[id]["section"]
            if s in sources or t in sections:continue
            sources.add(s);sections.add(t)
            selected.append(dict(trial=name,selection="different",rank=len(sources),id=id,score=values[id]))
            if len(sources)==6:break
    for r in selected:
        t=z[r["id"]]
        r["addresses"]=string(change(listnums(t["steps"]),r["trial"]))
        r["section"]=t["section"]
        r["source"]=t["source"]
        r["start"]=t["start"]
    save(dst/"scores.csv",[dict(**r,fixed=fixed[r["id"]])for r in rows])
    save(dst/"maxima.csv",mx)
    save(dst/"ranks.csv",ranks)
    save(dst/"selected.csv",selected)
    print("Replayed",len(checks),"scores and",len(fixed),"first fixed alternatives.",ranks,flush=True)


if __name__=="__main__":
    {"prepare":make,"results":report}[sys.argv[1]](*map(Path,sys.argv[2:]))
