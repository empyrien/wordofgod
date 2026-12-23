"""A similarity flag for two text windows, not a rule for assigning authors.
See double-sources-plan.md. Use the printed-source field separately.
python3 -B two_sources.py COLLECTION trial NEW.json
"""
import csv
import sys
from collections import Counter
from pathlib import Path
from itertools import product
import study
from case_sources import inventory,listing,paired
from double import LABELS
from order_check import load,encoded,put,digest


def letters(part):
    return "".join(study.normalize(" ".join(part)).split())


def lcs(a,b):
    old=[0]*(len(b)+1)
    for char in a:
        row=[0]
        for j,t in enumerate(b):
            row.append(old[j]+1 if char==t else max(old[j+1],row[-1]))
        old=row
    return old[-1]


def independent(a,b):
    # Check against a bit-parallel LCS implementation.
    index={}
    for i,w in enumerate(b):
        index[w]=index.get(w,0)|(1<<i)
    row=0
    for w in a:
        X=row|index.get(w,0)
        row=X & ~(X-((row<<1)|1))
    return bin(row).count("1")


def compare(cat,item,parts):
    details=[]
    for x,y in parts:
        a,b=map(letters,(x,y))
        k=lcs(a,b)
        assert k==independent(b,a)
        details.append([k,len(a),len(b)])
    numerator=sum(2*k for k,_,__ in details)
    denominator=sum(a+b for k,a,b in details)
    pins=[s["pin"] for s in item["sources"]]
    sources={}
    for key in ("Manuscripts","Publications"):
        pair=[listing(cat[p][key]) for p in pins]
        same=sorted(set(pair[0]["volumes"])&set(pair[1]["volumes"]))
        sources[key]=dict(records=pair,shared=same)
    return dict(pins=pins,parts=details,twice=numerator,total=denominator,
                ratio=round(numerator/denominator,6),flag=10*numerator>=7*denominator,
                sources=sources)


def group(rows,far,solo):
    x=sum(solo[k]["versions"][i]["pass"] for k in rows for i in ("AX","BY"))
    y=sum(solo[k]["versions"][i]["pass"] for k in rows for i in ("AY","BX"))
    z=sum(solo[k]["versions"][i]["pass"] for k in rows for i in ("swapA","swapB"))
    return dict(n=len(rows),long=Counter(far[k]["32"]["result"] for k in rows),
                short=Counter(far[k]["10"]["result"] for k in rows),
                joint=paired([far[k] for k in rows]),single=dict(original=x,switched=y,broken=z))


def check_double(trial):
    """Recount votes by sheet hash and the visible last word, with no use of the route labels."""
    official=load(trial/"double-results.json")["entries"]
    data=load(trial/"double1"/"cases.json")
    counts={}
    for case,z in data.items():
        units=z["pieces"]
        reverse={}
        for a,b,c in product("AB","CD","XY"):
            seq=sum([units[w] for w in (a,"M",b,"N",c)],[])
            reverse[" ".join(seq)]=a+b+c
        assert len(reverse)==8
        grouped=Counter()
        marks=[]
        for sheet in sorted((trial/"double-reads").glob("*.csv")):
            stem=sheet.stem
            prompt=(trial/"double-panels"/(stem+".txt")).read_bytes()
            evidence=next(load(p)[stem] for p in (trial/"double-reads").glob("*.json") if stem in load(p))
            assert digest(prompt)==evidence["prompt"] and digest(sheet.read_bytes())==evidence["response"]
            question=prompt.decode()
            rows=list(csv.DictReader(sheet.open()))
            for row in rows:
                part=question.split("## "+row["item"]+"\n",1)[1].split("##",1)[0].split("Answer sheet")[0]
                plain,numbered=part.strip().split("\n\n")
                words=plain.split()
                assert words==[x.split()[1] for x in numbered.split(" · ")]
                route=reverse.get(" ".join(words))
                if not route:
                    continue
                vote=row["coherent"]
                grouped[route,vote]+=1
                assert any(v["sheet"]==sheet.stem and v["vote"]==vote and v["point"]==row["point"]
                           for v in official[case]["votes"][route])
                if row["point"]:
                    index=int(row["point"])-1
                    marks.append(dict(sheet=sheet.name,route=route,point=index+1,word=words[index],
                                      from_end=len(words)-index))
        assert all(sum(n for (label,vote),n in grouped.items() if label==k)==2 for k in LABELS)
        ways=sum(grouped["A"+b+c,"yes"]==grouped["B"+("C" if b=="D" else "D")+("X" if c=="Y" else "Y"),"yes"]==2
                 for b,c in product("CD","XY"))
        assert ways==official[case]["definite"]["accepted"]
        counts[case]=dict(votes={k:dict(Counter({v:n for (r,v),n in grouped.items() if r==k}))
                                  for k in LABELS},marks=marks,ways=ways)
    return counts


def audit(collection,trial,out):
    cat=inventory.catalog(collection)
    far=load(trial/"far-results.json")["rows"]
    solo=load(trial/"solo-results.json")["rows"]
    base=load(trial/"far"/"window32.json")
    old={}
    for k,x in base.items():
        old[k]=compare(cat,x,[x["shown"][key] for key in ("left","right")])
        old[k]["long"]=far[k]["32"]["result"]
    groups={"all":group(old,far,solo)}
    for label,rule in (("high",lambda x:x["flag"]),("publication",lambda x:bool(x["sources"]["Publications"]["shared"]))):
        for val in (False,True):
            groups[f"{label}_{val}"]=group([k for k,x in old.items() if rule(x)==val],far,solo)
    fresh={}
    for k,x in load(trial/"double1"/"cases.json").items():
        v=x["pieces"]
        fresh[k]=compare(cat,x,[(v[a],v[b]) for a,b in ("AB","CD","XY")])
    readings=check_double(trial)
    put(out,encoded(dict(single=old,groups=groups,double=fresh,readings=readings)))
    print([r["ratio"] for r in fresh.values()],len(old),"earlier pairs",groups["high_True"])
    for k,r in sorted(old.items(),key=lambda x:-x[1]["ratio"]):
        if r["flag"] or r["long"]=="crossed":
            print(k[:9],r["pins"],r["ratio"],r["long"],r["sources"]["Publications"]["shared"])


if __name__=="__main__":
    audit(*map(Path,sys.argv[1:]))
