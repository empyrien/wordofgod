"""Deterministic list selection. See reverse-positions-plan.md.
python3 -B position_lists.py COLLECTION NEW_LOCAL_FOLDER
"""
from collections import defaultdict,Counter
from pathlib import Path
import hashlib,json,sys
from positional import write
from ending import normalize,inclusion

SAMPLE=inclusion.GROUPS["BB00005"]["main"]


def groups(ix):
    start=0
    for i in range(1,len(ix)):
        if not 3<=ix[i]-ix[i-1]<=20:
            if i-start>=21:
                yield ix[start:i]
            start=i
    if len(ix)-start>=21:
        yield ix[start:]


def collect(w,p):
    hits=defaultdict(list)
    for j in range(len(w)-2):
        hits[(w[j],w[j+1])].append(j)
    for a,positions in hits.items():
        if len(positions)<21:
            continue
        for group in groups(positions):
            heads=[w[i+2]for i in group]
            if 2*len(set(heads))<len(group):
                continue
            definite=[z for z in heads if z.startswith("ال")]
            yield dict(start=group[0]+1,end=group[-1]+3,length=len(heads),article=len(definite),
                       distinct=len(set(heads)),types=len(set(definite)),
                       tight=int(5*len(definite)>=4*len(heads)),anchor=" ".join(a),
                       words=heads,coords=[p[i+2]for i in group])


def priority(row):
    return (-row["types"],-row["length"],row["pin"],row["start"])


def label(rows):
    for rule,key in [("main",1),("wide",0)]:
        chosen={}
        for r in sorted(rows,key=priority):
            if r["tight"]>=key:
                chosen.setdefault(r["family"],r["id"])
        for r in rows:
            r[rule]=int(r["id"]==chosen.get(r["family"]))


def run(base,dest):
    dest.mkdir()
    cases=[];entries=[]
    for pin,fam,paras in inclusion.readings(base):
        assert pin[:2]in ("BB","BH")
        w=[];loc=[]
        for i,raw in paras:
            u=normalize(raw).split()
            w.extend(u)
            loc.extend((i,k+1)for k in range(len(u)))
        start=len(cases)
        for z in collect(w,loc):
            cases.append(dict(id=len(cases)+1,pin=pin,family=fam,discovery=int(fam==SAMPLE),**z))
        entries.append(dict(pin=pin,family=fam,paragraphs=len(paras),words=len(w),runs=len(cases)-start))
    assert len({x["pin"]for x in entries})==len(entries)==len(inclusion.GROUPS)
    label(cases)
    file=dest/"lists.jsonl"
    with file.open("x",encoding="utf8")as f:
        for z in cases:
            f.write(json.dumps(z,ensure_ascii=False,separators=(",",":"))+"\n")
    digest=hashlib.sha256(file.read_bytes()).hexdigest()
    write(dest,"records",entries)
    write(dest,"runs",[{k:v for k,v in row.items()if k not in ("words","coords")}for row in cases])
    (dest/"sha256.txt").write_text(digest+"\n")
    print(len(entries),len(cases),digest)
    print("Families",Counter((rule,z["pin"][:2])for z in cases for rule in ("main","wide")if z[rule]and not z["discovery"]))
    for z in cases:
        if z["discovery"]and (z["main"]or z["anchor"]=="من ذلك"):
            print("Discovery family",z["id"],z["pin"],z["anchor"],z["length"],z["coords"][0],z["coords"][-1],z["main"])


def tests():
    assert list(groups([i*3 for i in range(21)]))==[[i*3 for i in range(21)]]
    assert [len(x)for x in groups(list(range(0,21*4,4))+list(range(200,200+22*20,20)))]==[21,22]
    assert list(groups(list(range(0,40,2))))==[]
    heads=["ال"+str(i) for i in range(17)]+["س"]*4
    def mock(x):
        w=[a for v in x for a in ("من","ذلك",v)]
        return list(collect(w,list(range(len(w)))))
    assert mock(heads)[0]["tight"]==1 and mock(heads)[0]["words"]==heads
    heads[2]="س"
    assert mock(heads)[0]["tight"]==0
    assert not mock(["ال"]*21)
    cases=[dict(family="A",pin="B",id=j,types=22,length=40,start=j,tight=j%2) for j in range(5)]
    label(cases)
    assert cases[0]["wide"]and cases[1]["main"] and sum(z["main"]for z in cases)==1
    print("Run boundaries, diversity, order and panel overlap verified.")


if __name__=="__main__":
    tests()
    if len(sys.argv)>1:
        run(Path(sys.argv[1]),Path(sys.argv[2]))
