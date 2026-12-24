"""Keep the original 12 instructions fixed in the Reference Library volume."""
from pathlib import Path
import sys,json
from xml.etree import ElementTree as ET
from hashlib import sha256
from collections import Counter,defaultdict
from itertools import accumulate
from positions import HERE,h,load,save
from prepare import forms,inv,val
from paragraphs import readzip
from reverse import listnums,string
from six import gallery
from clause_cards import P,pools
from endings import FUTURE,simple,patterns,count

KNOWN={"765819249","749828845","685567086","638812966"}
READERS=("ash","birch","elm")
ARMS=("steps","mix","plain")
SLOTS=P+FUTURE


def volume(path):
    src=json.loads((HERE.parent/"alignments/volumes.json").read_text(encoding="utf8"))["additional-tablets-bahaullah"]
    assert sha256(path.read_bytes()).hexdigest()==src["sha256"]
    root=ET.parse(path).getroot()[1][0][0]
    i=0
    for e in root:
        if e.get("class")!="xc dd":continue
        i+=1
        n=0
        for g in e:
            if "".join(g.itertext()).strip().startswith("["):continue
            for p in g.iter():
                if not p.tag.endswith("}p"):continue
                n+=1
                aid=p.find("./{*}a[@class='sf']").get("id")
                assert len(aid)==9 and aid.isdigit()
                assert all(c.tag.split("}")[-1] in ("a","sup","span")for c in p)
                text=(p.text or "")+"".join(("".join(c.itertext()) if c.tag.endswith("}span")else "")+
                                            (c.tail or "")for c in p)
                w=forms(text)
                assert len(w)==len(inv.normalize(text).split())
                yield aid,(f"AT{i:03}",n,w)
    assert i==876


def phrase(w,p):
    return string(w[i-1]for i in p)


def tag(s):
    return h(inv.normalize(s))


def inventory(raw):
    old=readzip(HERE/"paragraphs/sites.csv.gz")+list(gallery().values())
    assert len(old)==14723+89
    want={(a["target"],a["paragraph"])for a in old}|{("BB00381",str(j))for j in [8,9,10]}
    txt={}
    with (raw/"forms.tsv").open(encoding="utf8")as f:
        for row in f:
            if not row.strip():continue
            t,r,*rest=row.rstrip("\n").split("\t",2)
            if (t,r)in want:txt[t,r]=rest[0].split("\t")
    assert len(txt)==len(want)
    seen=Counter()
    for a in old:
        p=listnums(a["positions"])[:12]
        assert len(p)==12
        seen[tag(phrase(txt[a["target"],a["paragraph"]],p))]+=1
    letters=[inv.normalize(w)for i in [8,9,10]for w in txt["BB00381",str(i)][:19]][4:]
    assert all(len(l)==1 for l in letters)
    path=tuple(accumulate(val(l)for l in letters))
    assert path[:12]==SLOTS and path[12:18]==(363,393,403,409,410,418)
    return seen,path


def selections(aid,w):
    j=int(h(f"library-plain-v1/{aid}"),16)%(len(w)-11)
    ix=sorted(range(12),key=lambda i:h(f"library-mix-v1/{aid}/{i}"))
    return dict(steps=SLOTS,mix=tuple(SLOTS[i]for i in ix),plain=tuple(range(j+1,j+13)))


def assign(raw,path,out,private):
    old,jumps=inventory(raw)
    corpus=dict(volume(path))
    assert len(corpus)==10190
    exposed={corpus[x][0] for x in KNOWN}
    assert len(exposed)==4
    rows=[];eligible={};occ={}
    scores=defaultdict(Counter)
    log=[]
    cases=[]
    orders=pools()[0]
    for aid,(s,n,w) in corpus.items():
        if len(w)<P[-1]:continue
        m=patterns(w)
        for k,p in enumerate(orders,1):
            t,b,u=f=[x&1 for x in count(p,len(w),*m)]
            if t or p==P:
                assert tuple(f)==simple([w[i-1]for i in p])
            for group in (["all"]if s in exposed else ["all","other"]):
                scores[group,k].update(n=1,nah=t,slots=b,ending=u)
            if t:cases.append(dict(anchor=aid,section=s,paragraph=n,known=int(s in exposed),order=k,
                                    actual=int(p==P),positions=string(p),slots=b,digest=h(phrase(w,p))))
        st=tuple(a for a in jumps if a<=len(w))
        log.append(dict(anchor=aid,section=s,paragraph=n,size=len(w),known=int(s in exposed),
                        n=len(st),all_positions=string(st),digest=h(phrase(w,st))))
        if len(st)<12:continue
        cut=phrase(w,SLOTS);finger=tag(cut)
        base=s not in exposed and not old[finger]
        previous=occ.get(finger,"")if base else ""
        use=int(base and not previous)
        if use:occ[finger]=aid
        eligible[aid]=w
        rows.append(dict(anchor=aid,section=s,paragraph=n,size=len(w),n=len(st),known=int(s in exposed),
                         inventory=old[finger],previous=previous,primary=use,digest=h(cut),normalized=finger))
    assert sum(a["primary"]for a in rows)==len(occ)
    out.mkdir();private.mkdir()
    save(out/"openings.csv",log)
    save(out/"sites.csv",rows)
    save(out/"endings.csv",[dict(group=grp,order=k,actual=int(orders[k-1]==P),
                  positions=string(orders[k-1]),**z)for (grp,k),z in sorted(scores.items())])
    save(out/"hits.csv",cases)
    key=[];packets=[]
    seq=sorted(eligible,key=lambda a:h("library-turn-v1/"+a))
    for r,name in enumerate(READERS):
        work=[]
        for i,aid in enumerate(seq):
            mode=ARMS[(i+r)%3]
            p=selections(aid,eligible[aid])[mode]
            work.append((h(f"library-order-v1/{name}/{aid}"),aid,mode,p))
        lines=[]
        for item,(_,aid,mode,p) in enumerate(sorted(work),1):
            text=phrase(eligible[aid],p)
            assert len(text.split())==12
            lines.append(f"{item:03} {text}\n")
            key.append(dict(reader=name,item=item,anchor=aid,arm=mode,positions=string(p),digest=h(text)))
        note="".join(lines)
        (private/(name+".txt")).write_bytes(note.encode())
        packets.append(dict(reader=name,items=len(lines),digest=h(note)))
    assert len(set((r["arm"],r["anchor"]) for r in key))==len(key)
    save(out/"assignment.csv",key)
    save(out/"packets.csv",packets)
    print(len(log),"six",len(rows),"twelve",len(occ),"primary",Counter(r["known"]for r in rows))
    print("Counts",Counter((r["reader"],r["arm"])for r in key))


if __name__=="__main__":assign(*map(Path,sys.argv[1:]))
