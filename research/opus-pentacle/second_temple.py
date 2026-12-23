"""Endpoint comparison fixed in second-temple-plan.md.

Only words in inventory order, with no selected-number targets in the search.
All windows stop at omissions. The 40-token primary window stops at paragraphs
also. The output deliberately distinguishes definite articles and attachment.
"""
import argparse
from collections import defaultdict,Counter
from functools import lru_cache
from itertools import product,permutations
from pathlib import Path
import re

from fard import (tables,FIG,NUM,QUANTITY,NUMBER,PREFIX,save,loc,
                  parts,tokenize,inclusion,near)

GRID,_=tables(None)
START={r:GRID["OOL"][r,1][0] for r in FIG}
END={r:GRID["OOL"][r,11][0] for r in FIG}
A={w:i for i,w in START.items()}
B={w:i for i,w in END.items()}
ALL=set(A)|set(B)
FOCUS=("علم","مقت","هيكل","ذهب")
FOUR=set(FOCUS)
STEMS=ALL|FOUR
BASE=("literal","article","attached")
SUFFIX=r"(?:ا|ان|ين|ات|ي|ها|هما|كم|كن|هم|هن|ه|نا|تان|تين|هاي|تان|ش|اتكم|اتنا)?"
TEMPLE=re.compile(PREFIX+"(هيكل|هياكل)"+SUFFIX)
SON=re.compile(PREFIX+r"(?:ذري[ةته]|ذري|ذريات|ولد|اولاد|اولادها|فرزند|فرزندان|نسل)"+SUFFIX)
METAL=re.compile(PREFIX+r"(?:ذهب|فضه|فضة|الماس|ياقوت|زمرد|لعل|زر|طلا|نقره|درهم|دينار|مثقال|مثاقيل)"+SUFFIX)
ORDINAL = re.compile(PREFIX+r"(?:اول|اولي|اولين|دوم|دويم|دومين|سوم|سيم|سومين|چهارم|پنجم|ششم|هفتم|هشتم|نهم|دهم|"
                     r"ثان|ثاني|ثالث|رابع|خامس|سادس|سابع|ثامن|تاسع|عاشر|حادي|اخر|اخري|اولا|ثانيه|ثانية|ثالثة|خامسة|احدي|واحد)(?:ا|ه|ة|ي|ين)?")
BRIEF=re.compile(PREFIX+r"(?:ثان|ثاني|ثالث|خامس|دوم|دويم|سوم|سيم|پنجم)(?:ا|ه|ة|ين)?")
WIDE_WORDS=(re.compile(PREFIX+"علم"+SUFFIX),re.compile(PREFIX+"مقت"+SUFFIX),
            TEMPLE,re.compile(PREFIX+"ذهب"+SUFFIX))
EXPOSED={("BB00005",1151),("BB00035",14)}
SUPPORT=("child","metal","temple","number","ordinal","amount")


@lru_cache(maxsize=150000)
def interpretations(w):
    # Literal gives no permission to drop a prefix. The article arm also admits
    # a single fused conjunction. The wider arm extends the letters explicitly.
    seen={}
    for p in ("","و","ف"):
        for q in ("","ال","ب","بال","ل","لل","ك","كال"):
            s=p+q
            if w.startswith(s) and w[len(s):] in STEMS:
                base=w[len(s):]
                tier=0 if not s else 1 if q in ("","ال") else 2
                seen[base]=min(tier,seen.get(base,2))
    return tuple(sorted(seen.items()))


@lru_cache(maxsize=150000)
def flag(t):
    return tuple(k for k,expr in zip(SUPPORT,(SON,METAL,TEMPLE,NUMBER,ORDINAL,QUANTITY))
                 if expr.fullmatch(t) or (k=="amount" and t.isdigit()))


def subsets(a):
    """Generate unordered pairs of endpoint positions, in reading order."""
    places=[]
    for i,(_,_,w) in enumerate(a):
        u=[(stem,n) for stem,n in interpretations(w) if stem in ALL]
        if u:
            places.append((i,u))
    for jj,(i,z) in enumerate(places):
        for k in range(jj+1,len(places)):
            j,v=places[k]
            if j-i>80:
                break
            for (iword,di),(jword,dj) in product(z,v):
                if iword in A and jword in B:
                    yield i,j,"forward",A[iword],B[jword],max(di,dj)
                if iword in B and jword in A:
                    yield i,j,"reverse",A[jword],B[iword],max(di,dj)


def quadruples(a,wide=False):
    """A single event is four different positions, one for each of four words."""
    picks=defaultdict(list)
    for i,(_,_,w) in enumerate(a):
        if wide:
            for y,exp in zip(FOCUS,WIDE_WORDS):
                if exp.fullmatch(w):
                    picks[y].append((i,3))
        else:
            for stem,tier in interpretations(w):
                if stem in FOUR:
                    picks[stem].append((i,tier))
    if set(picks)!=FOUR:
        return
    for i,tier in picks["مقت"]:
        options=[[(j,t) for j,t in picks[name] if abs(i-j)<=40] for name in FOCUS]
        options[1]=[(i,tier)]
        for combo in product(*options):
            pos=sorted((j,word,t) for word,(j,t) in zip(FOCUS,combo))
            if pos[-1][0]-pos[0][0]>40 or len({j for j,w,t in pos})<4:
                continue
            yield [j for j,w,t in pos],[w for j,w,t in pos],max(t for j,w,t in pos)


def where(a,positions):
    return " ".join(loc(a[i])+"."+a[i][-1] for i in positions)


def cues(a,lo,hi):
    return " ".join(s+"."+loc(a[i])+"."+a[i][-1]
                    for i in range(max(0,lo),min(len(a),hi+1))
                    for s in flag(a[i][-1]))


def places(a,i):
    near6=[j for j in near(i,len(a),6) if flag(a[j][-1])]
    key=i>0 and NUM.fullmatch(a[i-1][-1])
    whole=any(BRIEF.fullmatch(a[j][-1]) for j in near6)
    nums=any({"amount","ordinal"} & set(flag(a[j][-1])) for j in near6)
    gold=any("metal" in flag(a[j][-1]) for j in near6)
    return [int(bool(key)),int(whole),int(nums),int(gold),
            int(any("number" in flag(a[j][-1]) for j in near6)),cues(a,i-6,i+6)]


def test():
    def t(s):
        return list(tokenize([(1,s)],digits=True))
    sample=t("شرح العلم تسئلون عدد المقت عن البيان ملك الحي علي ذريته عدد هيكل الثاني ذهبا")
    assert list(subsets(sample))==[(1,4,"forward",5,5,1)]
    assert list(quadruples(sample))==[]
    assert list(quadruples(sample,True))==[([1,4,12,14],list(FOCUS),3)]
    assert set(flag("ذريته"))=={"child"}
    assert flag("ذهبا")==("metal",) and "ordinal" in flag("الثاني")
    assert places(sample,12)[:5]==[1,1,1,1,1]
    assert not TEMPLE.fullmatch("الكهيكل")
    assert not interpretations("المقتدر")
    assert interpretations("بالمقت")==(("مقت",2),)
    assert list(subsets(t("المقت فالعلم")))==[(0,1,"reverse",5,5,1)]
    assert list(subsets(t("علم "+"ذلك "*79+"مقت")))[0][1]==80
    assert not list(subsets(t("علم "+"ذلك "*80+"مقت")))
    assert not list(quadruples(t("علم "+"ذلك "*38+"مقت هيكل ذهب")))
    assert len(list(quadruples(t("علم هيكل مقت مقت ذهب "))))==2
    assert len(A)==len(B)==19
    print("Synthetic comparisons passed.")

def describe(pin,fam,a,first,last):
    return [pin,fam,loc(a[first]),loc(a[last]),last-first,
            int(a[first][0]==a[last][0]),
            int((pin,a[first][0]) in EXPOSED or (pin,a[last][0]) in EXPOSED)]


def search(root,out):
    out.mkdir(parents=True,exist_ok=True)
    main=[]
    quadruple=[]
    nearby=[]
    allpairs=[]
    metals=[]
    total=Counter()
    for pin,fam,raw in inclusion.readings(root):
        panel=pin[:2]
        total[panel,"works"]+=1
        for a in parts(tokenize(raw,digits=True),True):
            total[panel,"words"]+=len(a)
            for i,j,d,r,q,form in subsets(a):
                record=describe(pin,fam,a,i,j)
                allpairs.append([*record,d,r,q,BASE[form],a[i][-1],a[j][-1]])
                if r==q==5:
                    main.append([*record,d,BASE[form],a[i][-1],a[j][-1],
                                 cues(a,i-6,j+6),where(a,range(i,j+1))])
            # Check an inflectional extension in addition to the exact forms.
            for wide in [False,True]:
                for indices,seq,form in quadruples(a,wide):
                    i,j=indices[0],indices[-1]
                    quadruple.append([*describe(pin,fam,a,i,j),("inflected" if wide else BASE[form]),
                                      " ".join(seq),where(a,indices),where(a,range(i,j+1))])
            for block in parts(a,False):
                for i,(_,_,name) in enumerate(block):
                    if pin=="BB00035" and METAL.fullmatch(name):
                        metals.append([pin,loc(block[i]),name,cues(block,i-10,i+10),
                                       " ".join(t[-1] for t in block[max(0,i-7):i+8])])
                    if not TEMPLE.fullmatch(name):
                        continue
                    total[panel,"temples"]+=1
                    bits=places(block,i)
                    if any(bits[:-1]):
                        nearby.append([pin,fam,loc(block[i]),name,*bits,
                                       " ".join(t[-1] for t in block[max(0,i-6):i+7])])
    head="pin family first last distance paragraph exposed "
    save(out,"temple-endpoints.csv",head+"direction start end minimum_form a b",allpairs)
    save(out,"temple-fifth.csv",head+"direction minimum_form a b signals text",main)
    save(out,"temple-four.csv",head+"minimum_form order matches text",quadruple)
    save(out,"temple-near.csv","pin family place temple after_number second_third_fifth "
         "quantified metal any_number cues line",nearby)
    save(out,"temple-gold.csv","pin place metal cues line",metals)
    save(out,"temple-totals.csv","panel category n",([p,k,n] for (p,k),n in sorted(total.items())))

    ranks=[]
    for panel,scope,span in product(["BB","BH"],["paragraph","record"],[40,80]):
        selected=[r for r in allpairs if r[0][:2]==panel and r[4]<=span
                  and (scope=="record" or r[5])]
        for tier,level in enumerate(BASE):
            by=defaultdict(list)
            for r in selected:
                if BASE.index(r[10])<=tier:
                    by[tuple(r[7:10])].append(r)
            for key,rows in sorted(by.items()):
                q=[x for x in rows if not x[6]]
                ranks.append([panel,scope,span,level,*key,len(rows),
                              len({r[0] for r in rows}),len({r[1] for r in rows}),
                              len(q),len({r[0] for r in q}),len({r[1] for r in q})])
    save(out,"temple-counts.csv","panel scope span form direction start end n works families "
         "fresh fresh_works fresh_families",ranks)

    qtab=[]
    for panel,scope in product(["BB","BH"],["paragraph","record"]):
        eligible=[r for r in quadruple if r[0][:2]==panel and (scope=="record" or r[5])]
        for tier,level in enumerate((*BASE,"inflected")):
            if level=="inflected":
                chosen=[r for r in eligible if r[7]==level]
            else:
                chosen=[r for r in eligible if r[7] in BASE[:tier+1]]
            for order in permutations(FOCUS):
                seq=" ".join(order)
                r=[t for t in chosen if t[8]==seq]
                qtab.append([panel,scope,level,seq,len(r),len({e[0] for e in r}),
                             len({e[1] for e in r}),sum(1-e[6] for e in r)])
    save(out,"temple-orders.csv","panel scope form order n works families fresh",qtab)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("collection",type=Path,nargs="?")
    parser.add_argument("out",type=Path,nargs="?")
    args=parser.parse_args()
    test()
    if args.collection:
        if not args.out:
            parser.error("Please supply the results directory.")
        search(args.collection,args.out)
