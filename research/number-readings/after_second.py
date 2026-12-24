"""Send every disputed fifteen-word path and comparable alternatives for independent reading."""
import sys
from pathlib import Path
from after import HERE, h, save, load, readzip, listnums, phrase, string, targets
from after_sample import ASK


def make(books,choice,out,private,names):
    out.mkdir()
    private.mkdir(mode=0o700)
    packets=[];rows=[]
    chosen=set()
    (out/"prompt.txt").write_bytes(ASK.encode())
    for k,name in enumerate(names):
        q=[]
        for index,a in choice:
            if index!=k:continue
            p=listnums(a["positions"])
            t=phrase(books[a["edition"]],p)
            assert h(t)==a["digest"] and len(p)==int(a["length"])
            if h(t) in chosen:continue
            chosen.add(h(t)); q.append((a,t))
        body=ASK+"\n"
        for i,(a,text) in enumerate(sorted(q,key=lambda r:h(f"reading-two/{name}/{r[1]}")),1):
            rows.append(dict(reader=name,item=i,edition=a["edition"],length=a["length"],
                             site=a["path"],arm=a["arm"],positions=a["positions"],digest=a["digest"]))
            body+=f"{i} {text}\n"
        packets.append(dict(reader=name,n=len(q),digest=h(body)))
        (private/(name+".txt")).write_bytes(body.encode())
    save(out/"keys.csv",rows)
    save(out/"packets.csv",packets)
    print([(p["reader"],p["n"])for p in packets])


def select():
    a=readzip(HERE/"after-review15/items.csv.gz")
    arms=["actual","rival","mix"]
    paths=sorted({r["path"]for r in a if r["arm"]in arms and r["whole"]!="N"},key=int)
    cases=[]
    for i,t in enumerate(paths):
        for k,arm in enumerate(arms):
            for item in a:
                if item["arm"]!=arm or item["path"]!=t:continue
                if item["edition"]=="pi" and item["whole"]=="N":continue
                if arm=="mix" and item["whole"]=="N":continue
                cases.append(((i+k)%2,item))
    taken=set()
    for r in a:
        if r["arm"]=="extra" and r["whole"]!="N" and r["digest"]not in taken:
            cases.append((len(taken)%2,r));taken.add(r["digest"])
    for kind in ("plain","shuffle"):
        controls=[r for r in a if r["arm"]==kind and int(r["length"])==15]
        for i,r in enumerate(sorted(controls,key=lambda s:h("extra-97/"+s["digest"]))[:4]):
            cases.append((i%2,r))
    return cases


if __name__=="__main__":
    raw,vol,out,private=map(Path,sys.argv[1:])
    make(targets(raw,vol),select(),out,private,["sand","wave"])
