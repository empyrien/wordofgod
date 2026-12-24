"""Separate source formulas from independent paths and check three Reference Library witnesses."""
from collections import Counter,defaultdict
from hashlib import sha256
from pathlib import Path
from xml.etree import ElementTree as ET
import sys,json
from after import HERE, inv, h, load, readzip, save, savezip, string, listnums, phrase
from prepare import forms
from whole_select import samples

KEY={"ar1":"gems-divine-mysteries","fa1":"kitab-i-iqan","fa2":"call-divine-beloved"}


def library(directory):
    meta=json.loads((HERE.parent/"alignments/volumes.json").read_text())
    for code,name in KEY.items():
        p=directory/(name+".xhtml")
        assert sha256(p.read_bytes()).hexdigest()==meta[name]["sha256"]
        body=ET.parse(p).getroot()[1][0][1]
        if code=="fa2":body=body[2]
        w=[];ids=[]
        for elem in body.iter():
            if elem.tag.split("}")[-1]not in ("p","h2"):continue
            if elem.get("class") in ("c g","c te"):continue
            txt=(elem.text or "")+"".join(z.tail or ""for z in elem)
            assert all(x.tag.split("}")[-1]in ("a","sup")for x in elem)
            t=forms(txt)
            aid=elem.find("./{*}a[@class='sf']")
            if not t:continue
            assert aid is not None,(name,txt[:20])
            w.extend(t);ids.extend([aid.get("id")]*len(t))
        yield code,w,ids


def source_families(raw,out):
    idx=defaultdict(list)
    data=readzip(HERE/"whole-lookup/locations.csv.gz")
    for r in data:
        if r["arm"]=="actual":idx[r["source"]].append(r)
    n={r["id"]:int(r["n"])for r in load(HERE/"whole-sample/frozen.csv")}
    w=defaultdict(list);breaks=Counter()
    for row in (raw/"forms.tsv").open():
        key=row.partition("\t")[0]
        if key not in idx:continue
        _,_,*t=row.rstrip().split("\t")
        clean=tuple(inv.normalize(x)for x in t)
        if key=="BB00003":
            breaks["joined"]+=clean.count("هنالك")
            breaks["split"]+=sum(x=="هنا" and y=="لك"for x,y in zip(clean,clean[1:]))
        w[key].extend(clean)
    groups=defaultdict(list)
    for pin,group in idx.items():
        for r in group:
            i=int(r["index"])-1
            label=string(w[pin][i:i+n[r["id"]]])
            groups[r["id"],label].append(r)
    counts=[]
    for (seed,label),rows in sorted(groups.items(),key=lambda t:-len(t[1])):
        counts.append(dict(seed=seed,spelling=label,count=len(rows),source_families=len({r["family"]for r in rows}),
                       reference=rows[0]["site"],next6=len({listnums(r["steps"])[:6]for r in rows if int(r["after"])>=6})))
    save(out/"source-phrases.csv",counts)
    save(out/"source-spelling.csv",[dict(form=k,count=v)for k,v in sorted(breaks.items())])


def check(raw,directory,out):
    pi=samples(raw,load(HERE/"whole-sample/targets.csv"))
    out.mkdir()
    source_families(raw,out)
    info=[];rows=[]
    tests=readzip(HERE/"whole-counts/items.csv.gz")
    for c,z,ids in library(directory):
        u=pi[c]
        assert inv.normalize(z[0])==inv.normalize(u[0])
        first=next((i for i,(a,b) in enumerate(zip(u,z),1)if inv.normalize(a)!=inv.normalize(b)),"")
        info.append(dict(code=c,volume=KEY[c],pi=len(u),library=len(z),first=ids[0],last=ids[-1],first_difference=first))
        for a in tests:
            if a["code"]!=c or a["arm"]not in ("opening","actual","rival"):continue
            p=listnums(a["positions"])
            diff=tuple(i for i in p if i>len(z)or inv.normalize(z[i-1])!=inv.normalize(u[i-1]))
            rows.append(dict(code=c,seed=a["seed"],arm=a["arm"],path=a["path"],more=a["more"],positions=a["positions"],
                             fits=int(max(p)<=len(z)),changed=string(diff),equal=int(not diff),
                             anchors=string(ids[i-1]if i<=len(z)else "-"for i in p),
                             library=h(inv.normalize(phrase(z,p)))if max(p)<=len(z)else ""))
    save(out/"alignment.csv",info)
    savezip(out/"positions.csv.gz",rows)
    table=[]
    for code,arm,n in sorted({(r["code"],r["arm"],r["more"])for r in rows}):
        s=[r for r in rows if (r["code"],r["arm"],r["more"])==(code,arm,n)]
        table.append(dict(code=code,arm=arm,more=n,total=len(s),fits=sum(x["fits"]for x in s),equal=sum(x["equal"]for x in s)))
    save(out/"summary.csv",table)
    save(out/"four.csv",[x for x in rows if x["seed"]in ("44","62") and x["arm"]!="rival"])


if __name__=="__main__":check(*map(Path,sys.argv[1:]))
