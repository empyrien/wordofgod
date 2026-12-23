"""Alternative conventions and search scope for the post hoc 1,000.

Not a p-value or a reconstruction of the original handwriting. Uses the
same normalization as the other opportunity counts. Positions start at one.
"""
import argparse
from collections import Counter
from itertools import combinations
from pathlib import Path
import json
import re

from balance import IDS
from mim import inclusion, normalize, txt

HERE = Path(__file__).resolve().parent
# Count each bare waw in the extracted PDF phrases as an additional word.
# See lengths.py for the treatment of misplaced conjunctions in the layer.
# E.g. 5.2 has 'و لا' in the text layer but appears as ولا in print.
# Keep visible spacing and PDF extraction as separate sensitivity checks.
LAYER_EXTRA = ((0,1,0,0,0,1,1), (2,1), (0,1,1,1,1,0,0,1),
               (0,0), (0,0), (0,))
# For the display, uncertain gaps after waw cannot settle the word boundary.
# The two formula lines on slide 8 receive a separate check.
PAT = re.compile("هزار|الاف|الوف|الف")
WORDS = re.compile("كلم|حرف|حروف|اية|ايات|بيت|ابيات|لفظ|الفاظ")
FIG = re.compile("هيكل|هياكل")
CROWN = re.compile(r"[وف]?(?:[بكل]|ال)?الف")


def differences(long, short, n=60):
    return [dict(long=n-t,short=t,total=(n-t)*long+t*short) for t in range(1,n)]


def reference(long,short):
    base=55*long + 5*short
    variants = differences(long,short)
    return dict(both=base, with_three_labels=base+3, either_lost=[base-long,base-short],
                either_doubled=[base+long,base+short],
                single_exchange=[base-long+short,base-short+long],
                exact_1000_of_59=sum(r["total"]==1000 for r in variants),
                exact_1000_of_10=sum(r["total"]==1000 for r in variants[:10]),splits=variants)


def totals(bb):
    data = json.loads((HERE/"lengths.json").read_text(encoding="utf8"))["slides"]
    units = {}
    for k, label in enumerate(IDS):
        group = [v for v in data if v["sector"]==label]
        if len(group) != len(LAYER_EXTRA[k]):
            raise ValueError(label)
        sums = Counter()
        for r, extra in zip(group,LAYER_EXTRA[k]):
            n=r["times"]
            sums.update(dict(occurrences=n, letters=n*r["letters"], joined=n*r["words"],
                             layer=n*(r["words"]+extra)))
        units[label]=dict(sums)
    assert units["II"]==dict(occurrences=60, letters=3945, joined=1000, layer=1115)
    # For the two middle forms alone, the eight-form inventory comparison
    # has complete coverage. There is no comparable all-region inventory total.
    r1,r2=bb[8],bb[9]
    assert [x for x in r1 if x != "و"][7:11]==["يبدع","ما","يشاء","بامره"]
    assert r1[:10]+r1[14:]==r2
    assert len(r1)==20 and len(r2)==16
    count = dict(joined=reference(17,13), layer=reference(19,14),
                 PI=reference(len(r1),len(r2)))
    subsets=[]
    for size in range(1,7):
        for choice in combinations(IDS,size):
            amounts = {u:sum(units[k][u] for k in choice) for u in units["I"]}
            # With edge adjacency only, each outer region touches just II.
            connected = int(size==1 or "II" in choice)
            subsets.append([size," ".join(choice),connected,*amounts.values()])
    assert len(subsets)==63
    counts={}
    for u, name in enumerate(units["I"],start=3):
        counts[name]={}
        for desc, rule in (("single",lambda row:row[0]==1),
                           ("pairs",lambda row:row[0]==2),
                           ("edge_connected",lambda row:row[2]),("all",lambda row:True)):
            rows=[row for row in subsets if rule(row)]
            counts[name][desc]=dict(n=len(rows),hundreds=[r[1] for r in rows if r[u]%100==0],
                                     thousands=[r[1] for r in rows if r[u]%1000==0])
    return dict(regions=units,central=count,round=counts),subsets


def scan(pin,family,paras,tally,show):
    words, pos = [],[]
    for n, raw in paras:
        part = normalize(raw).split()
        pos.extend((n,i+1) for i in range(len(part)))
        words.extend(part)
    tally["records"] += 1
    tally["tokens"] += len(words)
    for i,w in enumerate(words):
        stem = PAT.search(w)
        if not stem:
            continue
        tally["any"] += 1
        title = int(CROWN.fullmatch(w) is not None and words[i+1:i+3] == ["الا","هو"])
        other = int("الف" in w and words[i+1:i+3]==["الا","هو"])
        frame = int(other and i>0 and FIG.search(words[i-1]) is not None)
        near = [j for j in range(max(0,i-5),min(len(words),i+6)) if j!=i]
        cues = [j for j in near if WORDS.search(words[j])]
        figs = [j for j in near if FIG.search(words[j])]
        if not (cues or figs or other):
            continue
        tally.update(dict(anchors=1,with_cue=int(bool(cues)),with_figure=int(bool(figs)),
                          both=int(bool(cues and figs)),crown=title,wide=other,complete=frame))
        if show:
            print("".join(t for ok,t in ((other,"T"),(figs,"F"),(cues,"W")) if ok),
                  pin,pos[i][0],i+1,w," ".join(words[max(0,i-11):i+14]))
        yield [pin,family,i+1,*pos[i],w,stem.group(),title,other,frame,
               " ".join(str(j+1) for j in cues)," ".join(words[j] for j in cues),
               " ".join(str(j+1) for j in figs)," ".join(words[j] for j in figs)]


def main(source,out,show):
    bb={}
    profile={"BB":Counter(),"BH":Counter()}
    rows=[]
    for pin,family,paras in inclusion.readings(source):
        if pin=="BB00126":
            bb = {n:normalize(w).split() for n,w in paras}
        rows.extend(scan(pin,family,paras,profile[pin[:2]],show))
    assert sum(f["records"] for f in profile.values())==12312
    measurements,subsets=totals(bb)
    measurements["concordance"]=profile
    out.mkdir(exist_ok=True,parents=True)
    txt(sorted(rows),out,"thousand-places.csv",
        "pin family token paragraph offset form stem title other full cues cue_forms figures figure_forms")
    txt(subsets,out,"subsets.csv","size members edge_connected occurrences letters joined layer")
    text=json.dumps(measurements,ensure_ascii=False,indent=2)+"\n"
    (out/"thousand.json").write_text(text,encoding="utf8")
    print(profile)


if __name__=="__main__":
    t=Counter()
    trial=list(scan("mock","x",[(1,"هيكل الف"),(2,"الا هو كلمته")],t,False))
    assert trial[0][2:5]==[2,1,2] and trial[0][7:11]==[1,1,1,"5"]
    assert t["complete"]==1 and t["both"]==1
    assert not list(scan("z","y",[(1,"هزار ب ب ب ب ب كلمة")], Counter(),False))
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source",type=Path)
    p.add_argument("out",type=Path)
    p.add_argument("--contexts",action="store_true")
    args=p.parse_args()
    main(args.source,args.out,args.contexts)
