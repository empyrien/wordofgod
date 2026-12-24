"""Check the stopping rule from the archive using direct letter-to-word tables."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product
from pathlib import Path
import sys
from after import HERE, save, readzip, load, listnums
from audit_land import TABLE, inventory


def targets(sample,collection):
    meta={r["code"]:r for r in load(sample/"starts.csv")
          if r["eligible"]=="1" and r["source_book"]=="0"}
    wanted={r["pin"]for r in meta.values()}
    codes={}
    for pin,_,text in inventory.records(collection):
        if pin not in wanted:continue
        ps=[inventory.normalize(p).split() for p in inventory.paragraphs(text)]
        for code,r in meta.items():
            if r["pin"]!=pin:continue
            words=[w for p in ps[int(r["paragraph"])-1:] for w in p]
            assert words[0]=="فاعلم" and words.index(words[0],1)+1==int(r["next"])
            arr=[0]+[i for i,w in enumerate(words,1) for _ in w]
            assert len(words)==int(r["available"])
            assert sum(map(len,words[:int(r["next"])]))==int(r["final_letter"])
            codes[code]=(int(r["next"]),arr)
    assert len(codes)==9
    return codes


def run(collection,sample,lookup,out):
    families={r["pin"]:r["main"] for r in load(HERE.parent/"text-families/components.csv")}
    codes=targets(sample,collection)
    seeds=load(sample/"frozen.csv")
    prefixes=defaultdict(dict)
    sums=defaultdict(list)
    for c,(last,arr) in codes.items():
        for i,k in enumerate(arr):
            if k==last:sums[i].append(c)
    for r in seeds:
        c=r["code"]
        last,arr=codes[c]
        pos=listnums(r["positions"])
        choices=[[i for i,j in enumerate(arr) if j==p] for p in pos]
        for q in product(*choices):
            delta=tuple(b-a for a,b in zip((0,)+q,q))
            prefixes[delta][c]=r["seed"]
    matches=set()
    outcomes=Counter()
    size=0
    for pin,_,text in inventory.records(collection):
        vals=[TABLE.get(ch,0) for p in inventory.paragraphs(text)
              for w in inventory.normalize(p).split() for ch in w]
        size+=len(vals)
        for i,a in enumerate(vals):
            if not 1<=a<=5:continue
            eligible=prefixes.get(tuple(vals[i:i+5]),{})
            possibilities=sums.get(sum(vals[i:i+17]),()) if i+17<=len(vals) else ()
            if not possibilities and not eligible:continue
            for c in set(eligible).union(possibilities):
                if c.split("-")[0]==families[pin]:continue
                seed=eligible.get(c,"")
                last,arr=codes[c]
                p=[]
                status="end"
                curr=0
                for step in vals[i:i+23]:
                    curr+=step
                    if not step:status="unknown";break
                    if curr>=len(arr):status="past";break
                    if p and arr[curr]==p[-1]:status="repeat";break
                    p.append(arr[curr])
                    if p[-1]>last:status="past_marker";break
                    if p[-1]==last:
                        status="primary" if len(p)==17 else "early" if len(p)<11 else "secondary"
                        break
                    if len(p)==23:status="late"
                if seed:outcomes[seed,status]+=1
                if status=="primary" or seed and status=="secondary":
                    matches.add((c,seed,pin,i+1,tuple(p)))
    expected={(r["code"],r["seed"],r["source"],int(r["start"]),listnums(r["positions"]))
              for r in readzip(lookup/"sites.csv.gz")}
    assert matches==expected,(len(matches),len(expected))
    for row in load(lookup/"proposals.csv"):
        for k in list(row)[3:]:
            assert int(row[k])==outcomes[row["seed"],k]
    assert size==int(load(lookup/"coverage.csv")[0]["letters"])
    report=[]
    for code in ["all"]+sorted(codes):
        g=sorted(t for t in matches if code=="all" or t[0]==code)
        origins=sum(n for (s,k),n in outcomes.items()
                    if code=="all" or seeds[int(s)-1]["code"]==code)
        report.append(dict(code=code,starts=origins,addresses=len(g),
                           confirmed=sha256("".join(f"{c}/{s}/{p}/{i}/{t}\n" for c,s,p,i,t in g).encode()).hexdigest()))
    save(out,report)


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
