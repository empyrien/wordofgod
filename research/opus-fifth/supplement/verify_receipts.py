"""Check the public chain and independently count from the released tables (Python 3.9+).
No access to the underlying texts, readers, private keys, or previous run directory.
python3 -B supplement/verify_receipts.py
"""
from collections import Counter,defaultdict
import csv,hashlib,json
from pathlib import Path
from statistics import mean

HERE=Path(__file__).resolve().parents[1]
R=HERE/"receipts"
FREEZE="8b80abb733471383c61435f58bcc6b35d201c1c5564303f78e1b84c36c1aa436"
LAST="08a342a8a623777bd94f629715b15821ed0c0f25f9e223032c3266e84da746f4"
ONE=10**12


def digest(b):
    return hashlib.sha256(b).hexdigest()


def obj(path):
    return json.loads(path.read_bytes())


def data(folder,stem="result"):
    return obj(R/folder/"index"/(stem+".json"))


def rows(folder,stem):
    with (R/folder/"index"/(stem+".csv")).open(encoding="utf-8",newline="") as f:return list(csv.DictReader(f))


def verify():
    log=(R/"log.txt").read_bytes()
    assert log.startswith((R/"before-census.txt").read_bytes())
    stages=sorted(R.glob("[0-9][0-9]-*"))
    assert len(stages)==16
    prev=None;count=0
    for i,d in enumerate(stages,1):
        seal=d/"seal.json";h=digest(seal.read_bytes())
        s=obj(seal);k=s["stage"]
        assert d.name=="%02d-%s"%(i,k) and prev==s["after"]
        root=s["log"]["bytes"]
        assert digest(log[:root])==s["log"]["sha256"]
        assert (k+" sealed "+h).encode() in log[root:].splitlines()[0]
        names={n for n in s["files"] if n.startswith("index/")}
        assert {p.relative_to(d).as_posix() for p in (d/"index").rglob("*") if p.is_file()}==names
        for f in names:
            assert digest((d/f).read_bytes())==s["files"][f],f
        count+=len(names)
        prev=h
        if i==2:assert h==FREEZE
    assert prev==LAST
    program=data("02-freeze","program")
    assert data("01-debug","program")==program
    for name,sha in program.items():
        assert digest((HERE.parent/name).read_bytes())==sha,name
    print(len(stages),"seals,",count,"index files,",len(program),"program and input hashes agree.")
    print("No attempt to check unreleased content from hashes alone.")


def tally():
    held=rows("03-census","set_aside")
    main=rows("03-census","records")
    assert not set(x["work"] for x in held)&set(x["work"] for x in main)
    assert (len(held),len(main),sum(int(x["words"])for x in held))==(46,12266,584984)
    work={x["record"]:x["work"] for x in main}
    assert len(work)==len(main)
    answers=rows("04-places","places")
    groups=defaultdict(dict)
    for r in answers:
        groups[r["record"],r["word"],r["kind"]][r["session"]]=r["answer"]
    assert len(answers)==160 and len(groups)==80 and all(len(v)==2 for v in groups.values())
    for kind,n in (("explained",60),("plain",20)):
        choices=[v for k,v in groups.items()if k[2]==kind]
        assert len(choices)==n
        votes=[sum(c[j]=="yes"for c in choices)for j in ("places-1","places-2")]
        both=sum(set(c.values())=={"yes"} for c in choices)
        assert votes+ [both]==([55,53,53] if n==60 else [0,0,0])
        print(kind,n,"reader yes",votes,"joint",both)
    receipts=rows("04-places","replies")
    assert [int(r["items for which something was taken"])for r in receipts]==[80,79,1]
    assert sum(int(r["problems"]) for r in receipts)==1
    log=(R/"log.txt").read_text()
    for r in receipts:assert r["sha256"] in log
    for item in ("order","reading"):
        sample=rows("07-score",item+"_works")
        sites=rows("07-score",item+("_places"if item=="order"else "_rows"))
        a=defaultdict(list)
        for s in sites:
            if not s['score']:
                assert item=='order' and s['pairs']=='0'
                continue
            a[work[s["record"]],s["kind"]].append(float(s["score"]))
        for v in sample:
            for kind in ("explained","plain"if item=="order"else "cited"):
                obs=a.pop((v["work"],kind),[])
                assert len(obs)==int(v[kind+" places"])
                if obs:assert abs(mean(obs)-float(v[kind]))<1.1e-6
                else:assert v[kind]==""
        assert not a
        print(item,sum(bool(s['score']) for s in sites),"scored observations,",len(sample),"work scores reconciled.")
    for folder in ("07-score","10-third"):
        g=rows(folder,"order_works")
        res=data(folder)
        if folder=="07-score":res=res["test 1"]
        usable=[v for v in g if v["plain"] and v["explained"]]
        x,y=(mean(float(u[k]) for u in usable)for k in ("explained","plain"))
        effect=(x-y)/(1-y)
        assert len(usable)==res["works"] and abs(effect-res["habit"]/ONE)<3e-6
        assert max(abs(z-res[k]/ONE) for z,k in ((x,"explained"),(y,"plain")))<1.1e-6
        assert res["p"]==res["hits"]*ONE//res["draws"]
        print(folder,len(usable),"paired works, return shares %.6f and %.6f, habit %.6f"%(x,y,effect))
    a,b=([float(r[k])for r in rows("07-score","reading_works") if r[k]]for k in ("explained","cited"))
    v=data("07-score")["test 2"]
    assert len(a)==v["explained_works"] and len(b)==v["cited_works"]
    assert abs(mean(a)-mean(b)-v["pooled"]["value"]/ONE)<1.1e-6
    print("continuation",len(a),len(b),"difference %.6f"%(mean(a)-mean(b)))
    seen=Counter()
    for z in rows("08-sets","sets"):
        a,b=[list(map(int,z[k].split()))for k in ("places","other places")]
        rank=[y for x,y in sorted(zip(a,b))]
        assert len(a)==len(b)==len(set(a))==len(set(b))==int(z["words"])
        label="in step"if rank==sorted(b)else "mirrored"if rank==sorted(b,reverse=True)else "neither"
        assert z["order"]==label
        seen[z["kind"],label]+=1
    for kind in ("explained","plain"):
        result=data("08-sets")[kind]
        assert all(seen[kind,when]==result[when] for when in ("in step","mirrored","neither"))
        print(kind,result)
    p=rows("05-plant","hidden")
    assert len(p)==60 and sum(z["result"]=="in step"and int(z["words back"])>=5 for z in p)==47
    print("Planted:",dict(Counter(z["result"]for z in p)))


if __name__=="__main__":
    verify()
    tally()
