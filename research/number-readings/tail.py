"""Hold the same six words and test all original continuations, whatever the context of the vote."""
from collections import Counter,defaultdict
from pathlib import Path
import sys,re

from after import HERE, save, load, readzip, string, h, listnums, phrase, competitor, shuffled
from first_cards import pack, OPEN
from first_grade import graded
from whole_select import samples
from opus_freeze import books as opus_books


def endings(tag):
    records=readzip(HERE/(tag+"-counts")/"items.csv.gz")
    g=defaultdict(dict)
    for r in records:
        if r["arm"] in ("actual","rival","mix") and r["more"]=="12":
            g[r["path"]][r["arm"]]=r
    for pid in sorted(g,key=int):
        entries=g[pid]
        tails={listnums(t["positions"])[-6:] for t in entries.values()}
        assert len(entries)==3 and len(tails)==1
        decisions={k:t["tail1"]+t["tail2"]for k,t in entries.items()}
        eligible=int(any("N"not in t for t in decisions.values()))
        yield dict(study=tag,path=pid,code=entries["actual"]["code"]+"-"+tag,
                   positions=string(next(iter(tails))),**decisions,eligible=eligible,
                   prior=int(tag=="whole" and "N"not in decisions["actual"]))


def intact(texts,length,key,num):
    start=1+int(h(f"tails/{key}/{length}/{num}")[:12],16)%(len(texts[key])+1-length)
    return tuple(range(start,start+length))


def prepare(raw,out,hidden):
    out.mkdir();hidden.mkdir(mode=0o700)
    texts={}
    history=[];candidates=[];origins=[];extensions=[];brief=[]
    for tag,corpus in (("whole",samples(raw,load(HERE/"whole-sample/targets.csv"))),
                       ("opus",opus_books(raw,HERE/"opus-sample"))):
        texts.update({k+"-"+tag:w for k,w in corpus.items()})
        paths={r["path"]:r for r in readzip(HERE/f"{tag}-lookup/paths.csv.gz")}
        sites={r["site"]:r for r in readzip(HERE/f"{tag}-lookup/locations.csv.gz")}
        for r in endings(tag):
            history.append(r)
            if not r["eligible"]:continue
            idx=len(candidates)+1
            candidates.append(dict(case=idx,**r))
            c=r["code"]
            p=listnums(r["positions"])
            brief.append(dict(code=c,case=idx,arm="actual",positions=string(p)))
            for sid in paths[r["path"]]["sites"].split():
                a=sites[sid]
                pos=listnums(a["positions"])
                assert pos[6:12]==p
                rest=pos[12:]
                dx=listnums(a["steps"])[12:]
                ident=len(origins)+1
                origins.append(dict(site=ident,case=idx,study=tag,prior=r["prior"],source=a["source"],
                                    origin=sid,paragraph=a["paragraph"],word=a["word"],letter=a["letter"],
                                    remaining=len(rest),stop=a["stop"],steps=string(dx[:18]),
                                    positions=string(rest[:18])))
                alt=[]
                for m in (6,12,18):
                    if len(rest)<m:break
                    begin=p[-1] if m==6 else rest[m-7]
                    alt.extend(i+begin-97 for i in competitor(dx[m-6:m]))
                    assert alt[-1]==rest[m-1]
                    for arm,q in (("actual",rest[:m]),("rival",tuple(alt)),
                                  ("mix",shuffled(rest[:m],f"tail/{idx}/{m}"))):
                        extensions.append(dict(code=c,path=ident,seed=idx,n=6,more=m,method=tag,
                                               arm=arm,positions=string(p+q)))
    assert len(candidates)==17 and len(origins)==19
    save(out/"contexts.csv",history)
    save(out/"cases.csv",candidates)
    save(out/"origins.csv",origins)
    for c in sorted(texts):
        for m in (0,6,12,18):
            p=intact(texts,6+m,c,0)
            for arm,q in (("plain",p),("shuffle",shuffled(p,f"tail-prose/{c}/{m}"))):
                if m:
                    extensions.append(dict(code=c,path=0,seed=0,n=6,more=m,method="-",
                                           arm=arm,positions=string(q)))
                else:brief.append(dict(code=c,case=0,arm=arm,positions=string(q)))
    book=OPEN.replace("Judge personally without tools for language analysis","Judge personally without tools")
    ask=book+"\n"
    (out/"prompt.txt").write_text(ask)
    ordered=sorted(brief,key=lambda v:h("tail-isolated/"+v["code"]+"/"+v["positions"]))
    for i,r in enumerate(ordered,1):
        z=phrase(texts[r["code"]],listnums(r["positions"]))
        r.update(item=i,digest=h(z))
        ask+=f"{i} {z}\n"
    save(out/"key.csv",ordered)
    save(out/"packet.csv",[dict(reader="terrace",items=len(ordered),digest=h(ask))])
    d=hidden/"consult";d.mkdir(mode=0o700)
    (d/"terrace.txt").write_text(ask)
    pack(raw,extensions,2,("larchwood","mist","apricot","lichen"),out/"long",hidden/"long",
         "give-tail-v1",True,texts)
    print(len(history),len(origins),len(ordered),len(extensions))


def assess(src,answers,out):
    out.mkdir()
    packmeta=load(src/"packet.csv")[0]
    check=load(answers/"checks.csv")[0]
    assert check["request"]==packmeta["digest"]
    grades={}
    if check["answer"]:
        body=(answers/"terrace.psv").read_text()
        assert h(body)==check["answer"]
        for line in body.splitlines():
            if not line.strip():continue
            i,v,text=map(str.strip,line.split("|"))
            assert v in ("Y","N","U") and (v=="N" or text)
            assert int(i)==len(grades)+1
            grades[i]=v
        assert len(grades)==int(packmeta["items"])
    save(out/"isolated.csv",[dict(**r,decision=grades.get(r["item"],""))for r in load(src/"key.csv")])
    cov,items=graded("long","tail",src/"long")
    save(out/"coverage.csv",cov)
    origins={r["site"]:r for r in load(src/"origins.csv")}
    for v in items:
        assert v["votes"]==2 and v["reader1"]!=v["reader2"]
        v["decision"]=v["whole1"]+v["whole2"]
        v["set"]="prose" if v["path"]=="0" else "old" if origins[v["path"]]["prior"]=="1" else "new"
    save(out/"readings.csv",items)
    report=[]
    for tag,n,k in sorted({(v["set"],int(v["more"]),v["arm"])for v in items}):
        r=[v for v in items if (v["set"],int(v["more"]),v["arm"])==(tag,n,k)]
        report.append(dict(group=tag,more=n,order=k,sites=len(r),texts=len({t["digest"]for t in r}),
                           clear=sum(v["decision"]=="YY" for v in r),
                           possible=sum("N"not in v["decision"] for v in r)))
    save(out/"summary.csv",report)


if __name__=="__main__":
    {"prepare":prepare,"assess":assess}[sys.argv[1]](*map(Path,sys.argv[2:]))
