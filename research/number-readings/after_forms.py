"""Locate the nineteen-letter formulas, exact source limits and internal checks."""
from collections import Counter, defaultdict
from pathlib import Path
from itertools import accumulate
import sys
from after import (HERE, readzip, save, string, listnums, ab, inv, FOCUS,
                   SEARCH, LIMITS, P, land, competitor, shuffled, targets, phrase, h)
from after_cards import KINDS

def widths(hits):
    for author in ["all","BB","BH",FOCUS]:
        use=[r for r in hits if (r["source"]==FOCUS)==(author==FOCUS) and
             (author=="all" or r["source"].startswith(author))]
        for cut in LIMITS:
            for n in (6,12,18):
                L=n-6
                z=[r for r in use if len(listnums(r["steps"]))>=L and sum(listnums(r["steps"])[:L])+97<=cut]
                stable=[r for r in z if r["paragraph"]==r["end"+str(n)]]
                name=[r for r in z if r["from_allah"]=="1"]
                def count(g):
                    return len({listnums(r["steps"])[:L] for r in g})
                yield dict(source=author,limit=cut,length=n,hits=len(z),distinct=count(z),
                           works=len({r["source"] for r in z}),families=len({r["family"]for r in z}),
                           one_para=len(stable),one_para_distinct=count(stable),
                           name=len(name),name_distinct=count(name))


def varieties(hits):
    for author in ["all","BB","BH"]:
        use=[listnums(r["steps"]) for r in hits if r["source"]!=FOCUS and
             (author=="all" or r["source"].startswith(author))]
        for cut in LIMITS:
            for L in range(1,13):
                z=[v[:L] for v in use if len(v)>=L and sum(v[:L])+97<=cut]
                yield dict(source=author,limit=cut,more=L,hits=len(z),distinct=len(set(z)),
                           all_ones=z.count((1,)*L))


def formulas(root,hits):
    catalog={(g["source"],int(g["paragraph"]),int(g["word"]),int(g["letter"])):g for g in hits}
    want={q[:2]for q in catalog}
    with (root/"forms.tsv").open(encoding="utf8")as f:
        for row in f:
            if row[:2] not in ("BB","BH"): continue
            pin,n,*rest=row.rstrip("\n").split("\t",2)
            if (pin,int(n))not in want:continue
            w=[inv.normalize(t)for t in rest[0].split("\t")]
            for i in range(len(w)-3):
                g=w[i:i+4]
                if g[:2]!=["بسم","الله"] or not all(t.startswith("ال")for t in g[2:]):continue
                s="".join(g)
                if len(s)!=19 or tuple(ab.get(c,0)for c in s[4:10])!=SEARCH:continue
                site=catalog[pin,int(n),i+2,2]
                dx=tuple(ab.get(c,0)for c in s[10:])
                assert min(dx)>0 and dx==listnums(site["steps"])[:9]
                yield dict(site=site["id"],source=pin,paragraph=n,word=i+1,family=site["family"],
                           shape=string(map(len,g)),formula=string(g),steps=string(dx))


def groups(data):
    shelf=defaultdict(list)
    for g in data:
        if g["source"]!=FOCUS:shelf[listnums(g["steps"])].append(g)
    for i,(dx,z)in enumerate(sorted(shelf.items()),1):
        p=land(dx)
        yield dict(id=i,steps=string(dx),last=p[-1],actual=string(p),
                   rival=string(competitor(dx[:6])+p[6:]),mix=string(shuffled(p[:6],string(dx[:6]))+p[6:]),
                   cases=len(z),bb=sum(t["source"].startswith("BB") for t in z),
                   start=sum(int(t["word"])==1 for t in z),families=len({r["family"]for r in z}),
                   sites=string(r["site"]for r in z))


def exceptions(root,hits):
    def info(tag,pin,dx):
        return dict(kind=tag,source=pin,steps=string(dx),positions=string(P+land(dx)),last=97+sum(dx))
    for t in hits:
        dx=listnums(t["steps"])
        if t["source"]==FOCUS or len(dx)<12 or (t["source"]=="BB00381" and t["paragraph"]=="8"):
            yield info(t["id"],t["source"],dx[:12])
    with (root/"forms.tsv").open(encoding="utf8")as f:
        z=[line.rstrip().split("\t")[2:21]for line in f if line.startswith(("BB00381\t8\t","BB00381\t9\t","BB00381\t10\t"))]
    letters=[inv.normalize(t) for row in z for t in row]
    assert len(letters)==53+4 and all(len(t)==1 for t in letters)
    yield info("bands","BB00381",tuple(ab[c] for c in letters[10:22]))


def build(root,src,out,private):
    out.mkdir()
    private.mkdir(mode=0o700)
    target=targets(root,src)
    hits=readzip(HERE/"after/sites.csv.gz")
    save(out/"boundaries.csv",widths(hits))
    save(out/"prefixes.csv",varieties(hits))
    first=Counter((g["source"][:2],listnums(g["steps"])[0])for g in hits if g["source"]!=FOCUS)
    vals=sorted(set(ab.values()))
    assert len(vals)==28
    save(out/"first.csv",[dict(jump=v,position=97+v,bb=first["BB",v],bh=first["BH",v])for v in vals])
    data=list(formulas(root,hits))
    save(out/"formulas.csv",data)
    paths=list(groups(data));save(out/"paths.csv",paths)
    special=list(exceptions(root,hits));save(out/"special.csv",special)
    ring=[g for g in special if g["kind"]=="bands"][0]
    assert listnums(ring["steps"])[:9] in {listnums(t["steps"])for t in paths}
    print(Counter(t["shape"]for t in data))
    print(len(data),"occurrences",len({t["formula"]for t in data}),"formulas",len(paths),"paths")
    print(Counter((g["source"][:2],int(g["word"])==1)for g in data))
    print("Báb paths",sum(g["bb"]>0 for g in paths))
    rows=[];text={}
    def put(typ,site,edition,pos):
        s=phrase(target[edition],pos)
        text[h(s)]=s
        rows.append(dict(arm=typ,site=site,edition=edition,length=len(pos),
                         positions=string(pos),digest=h(s)))
    for k in ("lib","pi"):
        for t in paths:
            for label in KINDS:put(label,t["id"],k,P+listnums(t[label]))
        for t in special:
            p=listnums(t["positions"])
            for n in sorted({min(f,len(p)) for f in (12,18)}):put("extra",t["kind"],k,p[:n])
    w=target["lib"]
    for n in (9,12,15,18):
        starts=sorted(range(1,len(w)-n+2,n),key=lambda a:h(f"after-checks-v1/{n}/{a}"))
        for kind in ("plain","shuffle"):
            for i in range(12):
                j=starts.pop()
                p=tuple(range(j,j+n))
                if kind=="shuffle":p=shuffled(p,"check/"+str(n)+"/"+str(j))
                put(kind,i+1,"lib",p)
    lines=[];order={}
    for i,d in enumerate(sorted(text,key=lambda s:h("after-mixed-v1/"+s)),1):
        x=text[d].split()
        cut=6 if len(x)!=18 else 12
        lines.append(f"{i} {string(x[:cut])} / {string(x[cut:])}\n")
        order[d]=i
    for r in rows:r["item"]=order[r["digest"]]
    save(out/"assignment.csv",rows)
    body="".join(lines)
    save(out/"packet.csv",[dict(reader="teal",items=len(lines),digest=h(body))])
    (private/"teal.txt").write_bytes(body.encode())
    q=(HERE/"after-cards/instructions.txt").read_text().replace("the six words AFTER", "all the words AFTER")
    for loc in (private,out):(loc/"instructions.txt").write_bytes(q.encode())
    print(len(lines),"masked readings")


if __name__=="__main__":build(*map(Path,sys.argv[1:]))
