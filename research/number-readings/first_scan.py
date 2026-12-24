"""Search both series at every location, permitting overlapping occurrences."""
from bisect import bisect_right
from collections import Counter,defaultdict
from pathlib import Path
from itertools import accumulate,chain
from hashlib import sha256
import json
import sys
from after import HERE, load, h, save, savezip, readzip, listnums, string, ab, competitor, shuffled
from first_select import gaps

METHODS=("letter","word")


def inputs(raw):
    manifest=json.loads((HERE/"prepared.json").read_text())
    for f in ("forms-index.tsv","records.tsv","records.csv"):
        assert sha256((raw/f).read_bytes()).hexdigest()==manifest["sha256"][f]
    words=[0];letters=[()]
    for row in (raw/"forms-index.tsv").open(encoding="utf8"):
        i,x,w=row.rstrip().split("\t")
        assert int(i)==len(words)
        digits=tuple(ab.get(c,0)for c in w)
        assert digits and int(x)==(sum(digits)if all(digits)else -1)
        words.append(int(x));letters.append(digits)
    for row in (raw/"records.tsv").open(encoding="utf8"):
        if not row.startswith(("BB","BH")):continue
        t=row.split();pin,family=t[:2]
        n=int(t[4]);ends=list(map(int,t[5:5+n]));indices=list(map(int,t[6+n:]))
        assert len(indices)==int(t[5+n])
        stops=list(accumulate(len(letters[k])for k in indices))
        yield pin,family,ends,stops,{"word":[words[k]for k in indices],
                                    "letter":list(chain.from_iterable(letters[k] for k in indices))}


def at(method,offset,ends,stops):
    i=bisect_right(stops,offset)if method=="letter" else offset
    par=bisect_right(ends,i)
    wi=i-(ends[par-1]if par else 0)+1
    ci=offset-(stops[i-1]if i else 0)+1 if method=="letter"else ""
    return par+1,wi,ci


def counter(s,q):
    if not any(q[:i]==q[-i:]for i in range(1,len(q))):
        return s.count(q)
    return sum(1 for i in find(s,q))


def find(s,q):
    i=s.find(q)
    while i>=0:
        yield i
        i=s.find(q,i+1)


def requests(folder):
    meta={a["code"]:a for a in load(folder/"targets.csv")}
    for x in load(folder/"frozen.csv"):
        a=meta[x["code"]]
        for arm in ("actual","other"):
            p=listnums(x[arm]);q=gaps(p)
            assert listnums(x["steps"if arm=="actual"else "reordered"])==q
            yield dict(id=int(x["id"]),code=x["code"],arm=arm,n=len(p),start=p[-1],words=int(a["words"]),
                       size=int(a["available"]),target=a["target"],q=bytes(q))


def collect(raw,req,methods=METHODS):
    by=defaultdict(list)
    for r in req:by[r["q"]].append(r)
    pref=sorted({q[:i]for q in by for i in range(1,len(q))})
    totals=Counter();seen=Counter()
    exclusions={r["target"]for r in req}
    hits=[]
    ceiling=max(max(r['q'])for r in req)
    for pin,fam,ends,stops,data in inputs(raw):
        seen[pin[:2],"records"]+=1
        for method,v in data.items():
            if method not in methods:continue
            seen[pin[:2],method]+=len(v)
            s=bytes(x if 0<x<=ceiling else 0 for x in v)
            for q in pref:
                cnt=counter(s,q)
                if cnt:
                    totals[method,q,"all"]+=cnt
                    if fam in exclusions:totals[method,q,fam]+=cnt
            for q,rs in by.items():
                for start in find(s,q):
                    i,j,k=at(method,start,ends,stops)
                    last=start+len(q)-1
                    part=at(method,last,ends,stops)[0]
                    for r in rs:
                        if fam==r["target"]:continue
                        acc=r["start"];p=[];dx=[]
                        end=last+1
                        while end<len(v)and 0<v[end]and acc+v[end]<=r["size"]:
                            dx.append(v[end]);acc+=v[end];p.append(acc);end+=1
                        def to(n):
                            return at(method,last+n,ends,stops)[0]if n<=len(p) else ""
                        hits.append(dict(id=r["id"],arm=r["arm"],method=method,code=r["code"],source=pin,
                                         family=fam,index=start+1,paragraph=i,word=j,letter=k,
                                         end=part,end6=to(6),end12=to(12),steps=string(dx),positions=string(p),
                                         start=r["start"],after=len(p),in_para=bisect_right(p,r["words"]),
                                         stop="end"if end==len(v)else "past" if v[end]>0 else "unknown",
                                         unused=v[end]if end<len(v)else ""))
    assert seen["BB","records"]==651 and seen["BH","records"]==11661
    hits.sort(key=lambda x:(x["id"],x["arm"],x["method"],x["source"],x["index"]))
    for i,x in enumerate(hits,1):x["site"]=i
    print("Coverage",dict(seen))
    return hits,totals


def summaries(req,hits,totals,methods=METHODS):
    which=defaultdict(list)
    for a in hits:which[a["id"],a["arm"],a["method"]].append(a)
    rows=[];paths=[];audit=[]
    for r in req:
        for method in methods:
            group=which[r["id"],r["arm"],method]
            q=r["q"]
            counts=[totals[method,q[:i],"all"]-totals[method,q[:i],r["target"]]for i in range(1,len(q))]
            counts.append(len(group))
            assert counts==sorted(counts,reverse=True)
            summary=dict(id=r["id"],arm=r["arm"],method=method,hits=len(group),bb=sum(z["source"].startswith("BB")for z in group))
            extra=dict(code=r["code"],n=r["n"],prefix=string(counts),families=len({a["family"] for a in group}),
                       one_para=sum(t["paragraph"]==t["end"]for t in group),word_start=sum(t["letter"]==1 for t in group),
                       furthest=max((x["after"]for x in group),default=0))
            for length in (6,12):
                dx=defaultdict(list)
                for t in group:
                    if t["after"]>=length:dx[listnums(t["steps"])[:length]].append(t)
                summary["plus"+str(length)]=sum(map(len,dx.values()))
                summary["distinct"+str(length)]=len(dx)
                extra["fits_paragraph"+str(length)]=sum(sum(a)+r["start"]<=r["words"]for a in dx)
                for a,cases in sorted(dx.items()):
                    p=tuple(accumulate(a,initial=r["start"]))[1:]
                    assert all(p==listnums(x["positions"])[:length] for x in cases)
                    alt=tuple(i+r["start"]-97 for i in competitor(a[:6]))+p[6:]
                    mix=shuffled(p[:6],"fresh/"+str(r["id"])+"/"+string(a[:6]))+p[6:]
                    assert p[5]==alt[5]and sorted(p)==sorted(mix)
                    paths.append(dict(path=len(paths)+1,id=r["id"],code=r["code"],arm=r["arm"],method=method,
                                      more=length,steps=string(a),actual=string(p),rival=string(alt),mix=string(mix),
                                      total=len(cases),bb=sum(z["source"].startswith("BB")for z in cases),
                                      families=len({z["family"]for z in cases}),sites=string(z["site"]for z in cases),
                                      same_source_paragraph=sum(z["paragraph"]==z["end"+str(length)]for z in cases)))
            audit.append({k:summary[k]for k in ("id","arm","method","hits","bb","plus6","plus12","distinct6","distinct12")})
            rows.append({**summary,**extra})
    return rows,paths,audit


def main(raw,folder,out):
    req=list(requests(folder));out.mkdir()
    hits,totals=collect(raw,req)
    rows,paths,audit=summaries(req,hits,totals)
    save(out/"counts.csv",rows);save(out/"expected.csv",audit)
    if hits:savezip(out/"locations.csv.gz",hits)
    if paths:savezip(out/"paths.csv.gz",paths)
    for m in METHODS:
        for arm in ("actual","other"):
            a=[r for r in rows if r["method"]==m and r["arm"]==arm]
            print(m,arm,len(a),sum(r["hits"]>0 for r in a),*(sum(r[k]for r in a)for k in ("hits","plus6","distinct6","distinct12")))


if __name__=="__main__":main(*map(Path,sys.argv[1:]))
