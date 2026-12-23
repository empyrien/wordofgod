"""Audit the earlier list, its four targets and the 24/96 comparison.

Use Python 3.9 or later from this folder. An optional third input, the Ocean
of Lights PDF, is needed to reproduce the full parallel (pypdfium2).
"""
import csv
from collections import Counter,defaultdict
from pathlib import Path
import sys,json,re
from star_ink import sha,normalize,parse,confident,closed,CONTROL
from plate_pages import request
from early_pages import CHECKS,TYPES
from pen_review import places,save,PAPER
from ending import inclusion

FORECAST={3:"الجرد المجرود",4:"السذج المسذوج",9:"النور المنوور",11:"الكمل المكمول"}
TAIL="فليعملن فليرفعن ينصرن يحفظن".split()
PAIR=["من","ذلك"]


def pattern(w):
    if len(w)==5 and w[:2]=="ال":
        return "الم"+w[2:4]+"و"+w[4]
    return ""


def rows(words):
    ix=places(words,PAIR)
    return [" ".join(words[u+2:u+4]) for u in ix]


def verify(dest):
    d=Path("early-readings")
    report=json.loads((d/"tern.json").read_text())
    m=json.loads((d/"sheet.json").read_text())
    assert CHECKS==m["inputs"]
    items=m["batches"]["tern"]
    assert set(report)==set(items)=={"scribe-"+w for w in TYPES}
    data=defaultdict(list)
    check=[]
    for k,stem in enumerate(TYPES):
        role="scribe-"+stem
        a=items[role]
        proof=report[role]
        assert proof["model"]=="claude-opus-5-6" and proof["status"]=="sealed"
        assert proof["reads"]==proof["images"]==2
        assert a["prompt"]==proof["prompt"]==sha(request(a["items"]).encode())
        f=d/("tern-"+role+".tsv")
        assert sha(f.read_bytes())==proof["response"]
        values=parse(f)
        assert [x["id"] for x in values]==sorted(a["items"])
        keys={a["items"][x["id"]]["pin"]: x for x in values}
        pin,control=k%2,6+k%3
        assert set(keys)=={pin,control}
        calibration=closed(CONTROL[control]) in "".join(confident(keys[control]["text"]))
        leaf=keys[pin]["text"]
        w=normalize(leaf).split()
        certain=[x for x in confident(leaf) if x]
        raw,clear=rows(w),rows(certain)
        assert len(raw)==len(clear)==12
        data[pin].append((role,raw,clear))
        check.append(dict(role=role,page=142+pin,control=control,calibrated=int(calibration),
                          anchors=len(raw),confidence=keys[pin]["confidence"],
                          after=" ".join(v for v in TAIL if v in certain[places(certain,PAIR)[-1]+4:]) if pin else ""))
    save(dest,"receipt",check)
    return data


def ocean(f):
    if f is None:
        return [""]*24
    import pypdfium2 as pdf
    assert sha(f.read_bytes())==PAPER
    with pdf.PdfDocument(f)as doc:
        w=[normalize(v) for i in (113,114) for r in doc[i].get_textpage().get_text_range().splitlines()[1:]
           for v in reversed(r.split())]
    out=rows(w)
    assert len(out)==24
    return out


def counts(d):
    # Every occurrence of the two-word interior by paragraph. Also count the complete
    # refrain without imposing spaces on the words before the pair.
    w=[]
    tags=[]
    for n in sorted(d):
        x=normalize(d[n]).split()
        w+=x
        tags.extend((n,i+1)for i in range(len(x)))
    pair=places(w,PAIR)
    prefix=re.compile("(قل(?:ما|مما)شاءالله)$")
    rows=[]
    for j in pair:
        if tags[j][0]==tags[j+1][0]:
            m=prefix.search("".join(w[max(0,j-5):j]))
            rows.append((j,m.group() if m else ""))
    out=[]
    for name in ("pair","refrain"):
        groups=[]
        for j,m in rows:
            if name=="refrain" and not m:
                continue
            if not groups or not 3<=j-groups[-1][-1][0]<=45:
                groups.append([])
            groups[-1].append((j,m))
        for run in groups:
            out.append(dict(kind=name,length=len(run),first=".".join(map(str,tags[run[0][0]])),
                            last=".".join(map(str,tags[run[-1][0]])),with_refrain=sum(bool(x)for j,x in run),
                            variant=sum(x=="قلمماشاءالله"for j,x in run)))
    return out


def compare(src,dest,f=None):
    dest.mkdir()
    d=next(dict(x)for pin,_,x in inclusion.readings(src)if pin=="BB00005")
    digital=rows(normalize(d[488]+" "+d[489]).split())
    assert len(digital)==24
    p=verify(dest)
    also=ocean(f)
    with Path("pen-check/subjects.csv").open(encoding="utf8") as h:
        later=list(csv.DictReader(h))
    table=[]
    for i,(pi,alt) in enumerate(zip(digital,also),1):
        page,offset=divmod(i-1,12)
        panel=sorted(p[page])
        ink=Counter(z[offset] for _,z,_ in panel)
        leader,n=ink.most_common(1)[0]
        choices=[z[offset] for _,_,z in panel]
        exact=FORECAST.get(i,"")
        subject,other=leader.split()
        found=pattern(subject)
        entry=dict(item=i,page=142+page,digital=pi,other=alt,reading=leader,majority=n,
                   clear=choices.count(leader),guess=exact,
                   literal_votes=ink[exact] if exact else "",clear_votes=choices.count(exact) if exact else "",
                   pass_print=int(choices.count(exact)>=3) if exact else "",
                   pass_other=int(alt==exact) if exact and alt else "",formed=found,match=int(found==other),
                   PI_match=int(pattern(pi.split()[0])==pi.split()[1]),
                   other_match=int(pattern(alt.split()[0])==alt.split()[1]) if alt else "",
                   later_in_PI=" ".join(t["item"]for t in later if pi.split()[0]==t["PI"]),
                   later_in_print=" ".join(t["item"]for t in later
                       if sum(subject==t["read"+str(k)] for k in range(1,5))>=3),
                   later_clear=" ".join(t["item"]for t in later
                       if sum(subject==t["clear"+str(k)] for k in range(1,5))>=3
                       and sum(subject==c.split()[0]for c in choices)>=3))
        for name in sorted(TYPES):
            entry["scribe-"+name]=entry["scribe-"+name+"-certain"]=""
        for tag,raw,clear in panel:
            entry[tag]=raw[offset]
            entry[tag+"-certain"]=clear[offset]
        table.append(entry)
    save(dest,"pairs",table)
    links=counts(d)
    save(dest,"refrains",links)
    print("Pairs",[(i+1,table[i]["clear_votes"],table[i]["pass_other"])for i in range(24)if i+1 in FORECAST])
    print("Morphology",[(k,sum(int(x[k] or 0)for x in table))for k in ("match","PI_match","other_match")])
    print("Overlapping positions",[(k,sum(bool(x[k])for x in table))for k in ("later_in_PI","later_in_print","later_clear")])
    print("All series of three or more",[(r["kind"],r["length"],r["first"])for r in links if r["length"]>=3])


if __name__=="__main__":
    assert pattern("الكمل")=="المكمول" and pattern("الحبيب")==""
    compare(*(Path(x) for x in sys.argv[1:]))
