"""Search every source for the 12 jumps that fit within a different BH paragraph."""
from itertools import accumulate,groupby
from collections import Counter,defaultdict
from bisect import bisect_left,bisect_right
from pathlib import Path
import csv,gzip,sys
from positions import load,save,h,score,edges,lex,corpus,train,HERE
from reverse import GROUPS,coord,string,listnums,apply,complete
from whole import direct

N=12
METHODS=("steps","fixed","words")
SITES=(("BB00005",88814),("BH01964",123))
CATEGORIES=("all","alphabet","names")
EXCLUDED=GROUPS["BH00001"]["main"]
MAX_TRIAL=999

def savezip(p,values):
    with p.open("wb")as handle, gzip.GzipFile(filename="",mode="wb",fileobj=handle,mtime=0)as stream:
        from io import TextIOWrapper
        with TextIOWrapper(stream,encoding="utf8",newline="")as out:
            writer=csv.DictWriter(out,fieldnames=list(values[0]),lineterminator="\n")
            writer.writeheader()
            writer.writerows(values)

def readzip(p):
    with gzip.open(p,"rt",encoding="utf8")as f:return list(csv.DictReader(f))

def which(r):
    t=(r["source"],int(r["start"]))
    return 1+SITES.index(t)if t in SITES else 0

def trials():
    yield "real",0,tuple(range(N))
    for arm in METHODS:
        for j in range(1,MAX_TRIAL+1):
            yield arm,j,tuple(sorted(range(N),key=lambda i:h(f"new-paragraphs-v1/{arm}/{j}/{i}")))

def path(steps,m,p):
    s=steps[:N]
    if m=="fixed":
        free=iter(i for i in p if i and s[i]!=1)
        p=tuple(i if i==0 or s[i]==1 else next(free)for i in range(N))
    if m=="words":
        nums=tuple(accumulate(s))
        return tuple(nums[j]for j in p)
    return tuple(accumulate(s[j]for j in p))

def emit(main,out):
    """The C++ cross-check takes only twelve steps and one destination paragraph."""
    with (out/"jobs").open("w")as f:
        for (target,para),g in groupby(main,key=lambda r:(r["target"],r["paragraph"])):
            rows=list(g); seq=rows[0]["_words"]
            print(len(seq),len(rows),*seq,file=f)
            for r in rows:
                assert seq==r.pop("_words")
                print(r["id"],which(r),*listnums(r["steps"])[:N],file=f)
    with (out/"orders").open("w")as f:
        for tag,j,v in trials():print(tag,j,*v,file=f)

def prepare(root,out,scratch):
    out.mkdir();scratch.mkdir()
    _,values=lex(root)
    instructions=[];destinations=[];empty=[]
    total=Counter();byfam=Counter();excluded=0;within=0
    # 436 is the observed ceiling. The assertions below protect the boundary.
    for b in corpus(root,values,lambda pin:pin[:2]in ("BB","BH")):
        if b.fam==EXCLUDED:continue
        total[b.pin[:2]]+=len(b.v)
        byfam[b.fam]+=len(b.v)
        # Compute sums for all fully valued source windows.
        z=[0,*accumulate(x if x>0 else 10**7 for x in b.v)]
        for i in range(len(z)-N):
            budget=z[i+N]-z[i]
            if budget<=436:
                instructions.append((budget,b.pin,i,b))
        if b.pin.startswith("BH")and b.fam==b.pin:
            if not b.ends:empty.append(b.pin)
            for j,(a,y)in enumerate(zip((0,*b.ends),b.ends),1):
                destinations.append((b.pin,j,b,a,y))
    assert sum(total.values())==6145662 and len(instructions)==208
    assert max(y-a for _,j,b,a,y in destinations)==436
    assert len(destinations)==75541 and len({k for k,*_ in destinations})==11414 and sorted(empty)==['BH03642','BH04284']
    instructions.sort(key=lambda z:z[:3])
    budgets=[u[0]for u in instructions]
    data=[]
    for k,j,b,a,y in sorted(destinations,key=lambda z:z[:2]):
        excluded+=byfam[k]
        cap=y-a
        if cap<budgets[0]:continue
        w=b.words[a:y]
        for req,pin,i,u in instructions[:bisect_right(budgets,cap)]:
            within+=1
            if u.fam==k:continue
            p,c,why=apply(u.v,i,cap,"sum")
            assert len(p)>=N and p[N-1]==req
            first,word,_=coord(u.words,u.ends,i,False)
            cont=direct(u.v[i:i+24],len(b.words)-a)
            assert tuple(cont[:len(p)])==p
            nxt=()
            if not complete(why):msg="interrupted"
            elif j==len(b.ends):msg="last_paragraph"
            elif c==len(u.v):msg="exhausted"
            else:nxt,_,msg=apply(u.v,c,b.ends[j]-y,"sum")
            data.append(dict(id=0,target=k,paragraph=j,base=a,size=cap,lang=b.lang,
                       source=pin,family=u.fam,start=i+1,source_paragraph=first,word=word,
                       n=len(p),positions=string(p),steps=string(u.v[i:i+len(p)]),
                       stop=why,following_start=c+1,following_state=msg,following=string(nxt),
                       continuous=string(cont),_words=w))
    assert within==14724
    data.sort(key=lambda a:(a["target"],a["paragraph"],a["source"],a["start"]))
    for i,r in enumerate(data,1):r["id"]=i
    emit(data,scratch)
    savezip(out/"sites.csv.gz",data)
    z=[]
    for t,name in enumerate(CATEGORIES):
        sel=[r for r in data if t==0 or which(r)==t]
        z.append(dict(scope=name,all_sources=sum(total.values()) if not t else 1,paragraphs=len(destinations),
                before_exclusions=within if not t else "",
                attempts_after_exclusions=sum(total.values())*len(destinations)-excluded if not t else sum(k!=GROUPS[SITES[t-1][0]]["main"]for k,*_ in destinations),
                eligible=len(sel),starts=len({(r["source"],r["start"])for r in sel}),
                families=len({r["family"] for r in sel}),destinations=len({r["target"] for r in sel}),
                target_paragraphs=len({(r["target"],r["paragraph"])for r in sel}),
                **{"n"+str(j):sum(r["n"]==j for r in sel) for j in range(12,19)},
                complete=sum(complete(r["stop"])for r in sel),next_six=sum(len(listnums(r["following"]))>=6 for r in sel),
                continuous_six=sum(len(listnums(r["continuous"]))>=18 for r in sel)))
    save(out/"coverage.csv",z)
    print("All eligible counts",len(data),within-len(data),"same family excluded",flush=True)
