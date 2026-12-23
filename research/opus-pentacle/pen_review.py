"""Check the printed and electronic readings, blind choices and word positions.

python3 -B pen_review.py COLLECTION EMPTY_DIR [panjOOL.pdf]
The optional PDF step uses pypdfium2, otherwise standard library only.
The counts by page follow the *subject*, including across page breaks.
"""
import csv
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory
import pen_pages as pp
import pen_prompt as gen
from star_ink import CONTROL, QUAL, closed, confident, parse, sha
from ending import inclusion, normalize, attach

PAPER = "6586fc8378ed535125b695d2ca8d8239f38a03fdf2e7c711ec9bc6da03d25f96"
SHUR = "قل ما شاء الله من ذلك".split()


def save(dest, name, rows):
    with (dest/(name+".csv")).open("x",encoding="utf8",newline="") as f:
        writer=csv.DictWriter(f,list(rows[0]),lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def places(words, sequence):
    return [j for j in range(len(words)) if words[j:j+len(sequence)]==sequence]


def pages(dest):
    src=Path("pen-readings")
    book=json.loads((src/"sheet.json").read_text())
    assert book["inputs"]==dict(zip(pp.CHECKS,pp.DIGESTS))
    parts=defaultdict(list)
    checks=[]
    jobs={(g,k):[p,t] for g,k,p,t in pp.assignment()}
    for group,items in book["batches"].items():
        receipt=json.loads((src/(group+".json")).read_text())
        assert set(receipt)==set(items)
        for role,spec in items.items():
            keys=spec["items"]
            assert sorted(v["pin"] for v in keys.values())==jobs.pop((group,role))
            stamp=receipt[role]
            assert stamp["prompt"]==spec["prompt"]==sha(pp.request(keys).encode())
            assert stamp["model"]=="claude-opus-5-6" and stamp["status"]=="sealed"
            assert stamp["images"]==stamp["reads"]==2
            tag=group+"-"+role
            f=src/(tag+".tsv")
            assert sha(f.read_bytes())==stamp["response"]
            rows=parse(f)
            assert [x["id"] for x in rows]==sorted(keys)
            for row in rows:
                assert row["confidence"].lower() in QUAL and None not in row.values()
                pin=keys[row["id"]]["pin"]
                if pin in (6,7,8):
                    target=closed(CONTROL[pin])
                    checks.append(dict(tag=tag,control=pin,literal=closed(row["text"]).count(target),
                                       clear="".join(confident(row["text"])).count(target)))
                else:
                    parts[pin].append((tag,row["text"]))
    assert not jobs and len(checks)==24 and all(len(parts[x])==4 for x in range(6))
    save(dest,"control",checks)
    detail=[]
    reads=[]
    # The partition into four columns has no significance. Nobody read a sequence
    # of pages. Each column takes one different, alphabetically sorted reply per leaf.
    for k in range(4):
        pages=[sorted(parts[i])[k] for i in range(6)]
        s=" ".join([v for v in confident(pages[0][1]) if v])
        text=" ".join(v for tag,v in pages[1:])
        w=normalize(text).split()
        clear=[v for v in confident(text) if v]
        printed=[i for i,(tag,x) in enumerate(pages[1:],367) for _ in normalize(x).split()]
        assert len(printed)==len(w)
        ix=places(w,SHUR[-2:])
        sure=places(clear,SHUR[-2:])
        assert len(ix)==len(sure)==96
        start,stop=ix[0]-4,ix[-1]+5
        cols=[]
        for j,m in zip(ix,sure):
            cols.append((printed[j+2],w[j+2],clear[m+2]," ".join(w[j-4:j+2])))
        reads.append(cols)
        detail.append(dict(column=k+1,readers=" ".join(z for z,_ in pages),
                           sin=s.split().count("السين"),sin_count=len(places(s.split(),["عدد","السين"])),
                           starts=w[start:stop].count("قل"),inner=len(ix),clear_inner=len(sure),
                           complete=sum(w[j-4:j+2]==SHUR for j in ix),
                           other=" ".join(str(i+1) for i,j in enumerate(ix) if w[j-4:j+2]!=SHUR),
                           subjects=" ".join(str(v) for _,v in sorted(Counter(c[0] for c in cols).items())),
                           pen_later=len(places(w[stop:],["ذلك","القلم"])),
                           clear_later=len(places(clear[sure[-1]+5:],["ذلك","القلم"]))))
    save(dest,"print",detail)
    return list(zip(*reads))


def other(path):
    if not path:
        return [("", "")]*96
    import pypdfium2 as pdf
    assert sha(path.read_bytes())==PAPER
    # This PDF text layer emits words within a line in reverse order.
    with pdf.PdfDocument(path) as doc:
        lines=[(i+1,k+1," ".join(reversed(line.split()))) for i in range(288,295)
               for k,line in enumerate(doc[i].get_textpage().get_text_range().splitlines()[1:])]
    words=[(i,k,normalize(t)) for i,k,row in lines for t in row.split()]
    w=[a[-1] for a in words]
    at=[j+2 for j in places(w,SHUR[-2:]) if 291<=words[j+1][0]<=294]
    assert len(at)==96
    assert len(places(w[:at[0]],["عدد","السين"]))==2
    assert len(places(w[at[-1]+1:],["ذلك","القلم"]))==1
    return [("%d.%d"%words[j][:2],w[j]) for j in at]

def panel(source,dest):
    with TemporaryDirectory() as wd:
        d=Path(wd)/"readers"
        gen.make(source,d)
        assert (d/"prompts.json").read_bytes()==Path("pen-prompts.json").read_bytes()
        detail=json.loads((d/"prompts.json").read_text())
        answers=[]
        for group,roles in detail.items():
            actual=json.loads((Path("pen-context")/(group+"-sealed.json")).read_text())
            assert set(actual)==set(roles)
            for role,row in roles.items():
                tag=group+"-"+role
                rec=actual[role]
                assert rec["status"]=="sealed" and rec["model"]=="claude-opus-5-6"
                assert rec["prompt"]==row["sha256"]==sha((d/(tag+".txt")).read_bytes())
                assert sha(rec["text"].encode())==rec["response"]
                word,conf,recognized,note=rec["text"].split("\t")
                assert conf in QUAL and recognized in ("yes","no") and note
                truth="NONE" if row["condition"]=="missing" else "القلم"
                guess=normalize(word) if word!="NONE" else word
                answers.append(dict(tag=tag,condition=row["condition"],word=word,confidence=conf,
                                    recognized=recognized,truth=truth,correct=int(truth==guess)))
    save(dest,"context",answers)


def aggregate(dest):
    # decisions.csv applies one vote per family to the rotation comparison.
    # Also show raw counts over ALL first assignments before family selection.
    with Path("pen-reveal/references.csv").open(encoding="utf8") as f:
        data=list(csv.DictReader(f))
    pools=defaultdict(list)
    for r in data:
        if r["first"]=="1":
            pools[tuple(r[k] for k in ("author","familiar","spell","cap","group"))].append(r)
    table=[]
    for key,rows in sorted(pools.items()):
        on=[r for r in rows if r["eligible"]=="1"]
        got=dict(zip(("author","familiar","spell","cap","group"),key))
        got.update(assignments=len(rows),eligible=len(on),returns=sum(bool(r["returned"]) for r in on))
        for k in ("hit","previous","following","last_hit","short","earlier","bare_hit","later_hit"):
            got[k]=sum(int(r[k]) for r in on)
        table.append(got)
    save(dest,"all",table)


def run(source,dest,pdf=None):
    dest.mkdir()
    panel(source,dest)
    aggregate(dest)
    reads=pages(dest)
    parallel=other(pdf)
    d=next(dict(rows) for pin,_,rows in inclusion.readings(source) if pin=="BB00005")
    opts=[normalize(z) for z in gen.question(source)[1]]
    assert len(reads)==len(opts)==len(parallel)==96 and len(set(opts))==93
    comparison=[]
    for i,(pi,cols,alt) in enumerate(zip(opts,reads,parallel),1):
        first={c[0] for c in cols}
        assert len(first)==1
        v=dict(item=i,paragraph=i+1204,PI=pi,print_page=first.pop(),ool=alt[0],other=alt[1])
        v.update({"read"+str(k+1):x[1] for k,x in enumerate(cols)})
        v.update({"clear"+str(k+1):x[2] for k,x in enumerate(cols)})
        v.update(agree=sum(x[1]==pi for x in cols),certain=sum(x[2]==pi for x in cols),
                 literal_pi=" ".join(d[1204+i].split()[:d[1204+i].split().index("ذلک")+1]),
                 variants=" / ".join(sorted({x[3] for x in cols})))
        comparison.append(v)
    save(dest,"subjects",comparison)
    later=next(j for j in sorted(d) if j>1305 and normalize(d[j]).startswith(("بسم ","بسمالله")))
    assert later==1330
    refs=[]
    counts=[]
    loc={v:[i+1 for i,w in enumerate(opts) if w==v] for v in opts}
    for name,start,stop in [("preceding",1200,1205),("following",1300,1305),("next",1305,later)]:
        for n in range(start,stop):
            ws=attach(normalize(d[n]).split())
            cut=ws.index("المتقارب")+1 if n==1300 else 0
            for j in range(cut,len(ws)):
                w=ws[j]
                if w in loc or w in ("والقلم","فالقلم","بالقلم","للقلم","كالقلم","القلم"):
                    refs.append(dict(where=name,paragraph=n,word=j+1,form=w,
                                     indices=" ".join(map(str,loc.get(w,[]))),demonstrative=int(j>cut and ws[j-1]=="ذلك")))
                if w in ("عدد","وعدد","بعدد","وبعدد","فعدد","فبعدد") and j+1<len(ws):
                    counts.append(dict(where=name,paragraph=n,word=j+1,expression=" ".join(ws[j:j+2])))
    save(dest,"returns",refs)
    save(dest,"counts",counts)
    print("Readings",len(reads),Counter(r["agree"] for r in comparison))
    print("Repeated",[(w,x) for w,x in loc.items() if len(x)>1])
    print("Counts",counts)


if __name__=="__main__":
    run(*(Path(x) for x in sys.argv[1:]))
