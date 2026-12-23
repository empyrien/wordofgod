"""Parallel glosses at Arabic and Persian Bayan VIII.17.

Inventory location is (pin, paragraph, token), all 1 based. Give the
collection folder (17 pinned archives) and output directory, or omit
both arguments for the examples alone. No images used by the program.
"""
from collections import Counter, defaultdict
from itertools import permutations
from math import log
from pathlib import Path
import argparse
import re

from fard import NUM, PREFIX, QUANTITY, inclusion, parts, save, tokenize
from gold import INDEX, LOOKUP, address, counts, example, filtered, loc, signs
from prose import product, rank, table, vector
from reduced import value
from second_temple import ORDINAL
from second_year import candidates

PLACE={"BB00001":(1523,1541),"BB00020":(164,164)}
AMOUNTS=(19,28,38,55,65,95,100,540,662,5995,6005)
SEQUENCE=re.compile(r"(?:عدد)?(?:ال)?حروف(?:ثم|و|مع)?(?:ال)?ها[ئيء]?[اي]ن")
HA=re.compile(r"ها[ئيء]?[اي]ن")
LILLAH=re.compile(r"عدد(الله|لله)")
WORDS=re.compile(r"(?:[فوبل])?(?:ال)?(?:سدس|سدسا|ششم|شش|هزار|هفتاد|تسعة|سته|ستة|ست|اولي|تسعين|عشر|ثمن|دهم|شصت|ثاني|چهار|دو|هيچ)")
MORE=re.compile(r"عدد|ستة$|بشش|ثلاث|عشر|ستين|نوزده|اگرسته|ششصد|تسع|بست|شصت|نود|خمس|هفتاد|هزار|هفتصد|پانصد|[0-9]")
ANNUAL=re.compile(PREFIX+r"(?:سنه|سنوات|سنة|سال|سالي|حول|حولا|عام|عاما)(?:ها|ي|و)?")
# Includes single grapheme variants alongside main candidates. None
# qualifies as a complete sentence or an assigned amount automatically.
LARGE={
    "6005":r"(?:سته?(?:الاف|الف|الوف)و?خمسه?|ششهزارو?پنج|6005)",
    "5995":r"(?:خمسه?(?:الاف|الف|الوف)و?تسعما?[ئء]?هو?خمسه?وتسع[يو]ن|پنجهزارو?نهصدو?نودو?پنج|5995)"
}
JOINED=re.compile("|".join("(?P<n"+k+">"+v+")" for k,v in LARGE.items()))


def point(a,i):
    return loc(a,i)


def numbers(a):
    for i,j,n,shape,l,r in candidates(a,AMOUNTS):
        yield [point(a,i),point(a,j),n,shape,l,r,example(a,i,j,5)]


def compact(a,pattern):
    text="".join(t[-1].replace("ة","ه") for t in a)
    if not pattern.search(text):
        return
    idx=[i for i,t in enumerate(a) for _ in t[-1]]
    for m in pattern.finditer(text):
        i,j=idx[m.start()],idx[m.end()-1]
        before=text[m.start()-1] if m.start() and idx[m.start()-1]==i else ""
        after=text[m.end()] if m.end()<len(idx) and idx[m.end()]==j else ""
        yield m,i,j,before,after


def amount_context(a):
    for pattern,role in ((LILLAH,"name"),(SEQUENCE,"letters"),(JOINED,"sum")):
        for m,i,j,l,r in compact(a,pattern):
            within=a[max(0,i-25):j+26]
            sig=Counter(s for _,_,w in within for s in signs(w))
            ann=[w for _,_,w in within if ANNUAL.fullmatch(w)]
            paired=role=="name" and j==i+1 and bool(NUM.fullmatch(a[i][2])) and m[1]==a[j][2]
            yield [role,point(a,i),point(a,j),m[0],l,r,int(paired),
                   " ".join(sorted(sig))," ".join(ann),example(a,i,j,9)]
    h=[i for i,t in enumerate(a) if HA.search(t[-1])]
    for i,(_,_,w) in enumerate(a):
        if "حروف" in w:
            for j in h:
                if 0<abs(i-j)<=12:
                    yield ["near",point(a,i),point(a,j),a[j][-1],"","",0,"","",example(a,min(i,j),max(i,j),4)]


def rank_all(groups):
    for mode in ("narrow","broad"):
        data={k:{q:counts(filtered(a,mode),"four") for q,a in v.items()} for k,v in groups.items()}
        for left,right in permutations(LOOKUP,2):
            if left not in PLACE:
                continue
            docs=data[right]
            size=len(docs)
            df=Counter(t for d in docs.values() for t in d)
            idf={t:1+log((size+1)/(n+1)) for t,n in df.items()}
            idf[None]=1+log(size+1)
            query=vector(data[left][8,17],idf,False)
            vecs={q:vector(d,idf,False) for q,d in docs.items()}
            scores={q:product(query,v) for q,v in vecs.items()}
            winner=max(scores.values())
            for q in sorted(scores,key=lambda v:(-scores[v],v)):
                known=q==(8,17)
                pos,ties,n,score=rank(scores,q,scores)
                if pos>3 and not known and abs(score-winner)>1.e-12:
                    continue
                feat=sorted((t for t in vecs[q] if t in query),key=lambda t:(-vecs[q][t]*query[t],t))
                yield [mode,left,right,address(q),int(known),pos,ties,n,f"{score:.10f}",
                       int(abs(score-winner)<=1.e-12),len(feat)," ".join(feat[:9])]


def verify():
    def sample(x):
        return list(tokenize([(1,x)],digits=True))
    def hits(x):
        return [r[3] for r in amount_context(sample(x)) if r[0]!="near"]
    assert hits("عدد الحروف ثم الهآئين")==["عددالحروفثمالهائين"]
    assert hits("عدد لله ثم عدد الله")==["عددلله","عددالله"]
    assert hits("ستة الف و خمس")[0]=="ستهالفوخمس"
    assert hits("شش هزار و پنج")==["ششهزاروپنج"]
    assert hits("خمسة آلاف وتسعمائة وخمسة وتسعون")
    assert all(n in [r[2] for r in numbers(sample(str(n)))] for n in AMOUNTS)
    assert value("لله")==65 and value("الله")==66
    assert value("للله")==95 and value("ه")==5
    assert value("ابجدهوزحطيكلمنسعفصقرشتثخذضظغ")==5995
    assert 5995+value("هه")==6005
    assert value("هو")==6+5==sum(map(int,"6005"))


def run(root,dest):
    dest.mkdir(parents=True,exist_ok=True)
    groups=defaultdict(dict)
    index=table(INDEX)
    rows,counts_,amounts,scans=[],Counter(),[],[]
    for k,f,raw in inclusion.readings(root):
        counts_[k[:2],"works"]+=1
        units=list(parts(tokenize(raw,digits=True),False))
        for a in units:
            counts_[k[:2],"runs"]+=1
            counts_[k[:2],"tokens"]+=len(a)
            for r in amount_context(a):
                scans.append([k,f,*r])
                counts_[k[:2],r[0]]+=1
            if k not in PLACE or not PLACE[k][0]<=a[0][0]<=PLACE[k][1]:
                continue
            amounts.extend([[k,*r] for r in numbers(a)])
            for i,(_,_,w) in enumerate(a):
                tests=("digit","quantity","ordinal","special","more","value","annual","unit")
                tags=[t for t,x in zip(tests,(w.isdigit(),QUANTITY.fullmatch(w),ORDINAL.fullmatch(w),
                        WORDS.fullmatch(w),MORE.search(w),NUM.fullmatch(w),ANNUAL.fullmatch(w),signs(w))) if x]
                if tags:
                    rows.append([k,loc(a,i),w," ".join(tags),example(a,i,i,5)])
        if k in LOOKUP:
            for b in index:
                if b["work"]==k:
                    lo,hi=int(b["start"]),int(b["end"])
                    q=int(b["unit"]),int(b["slot"])
                    if q==(8,17):
                        assert PLACE[k]==(lo,hi)
                    groups[k][q]=[a for a in units if lo<=a[0][0]<=hi]
    assert sum(map(len,groups.values()))==499
    save(dest,"annual-counts.csv","author item count",[[*k,v] for k,v in sorted(counts_.items())])
    save(dest,"annual-rank.csv","mask left right gate intended rank ties n score first shared contributions",rank_all(groups))
    save(dest,"annual-signs.csv","work place form markers context",rows)
    save(dest,"annual-terms.csv","work first last value status prefix suffix context",amounts)
    save(dest,"annual-near.csv","work family type first last match attached_before attached_after strictly_paired units annual context",scans)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source",type=Path,nargs="?")
    p.add_argument("out",type=Path,nargs="?")
    args=p.parse_args()
    verify()
    if args.source:
        if not args.out:
            p.error("please supply destination")
        run(args.source,args.out)
