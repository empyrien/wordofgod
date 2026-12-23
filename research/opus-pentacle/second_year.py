"""Explicit years, temple totals and the word for 'it has passed'.

Only attested number spellings, not automatically interpreted statements.
Trace partial and joined numbers, including possible parts of larger numbers.
See second-year-plan.md. No arguments runs synthetic tests.
"""
import argparse
from bisect import bisect_right
from functools import lru_cache
from itertools import accumulate, permutations
from pathlib import Path
import re

from fard import tables,FIG,LINE,loc,inclusion,parts,tokenize,save,NUMBER,PREFIX
from second_temple import TEMPLE,where,QUANTITY

AR_U = ["","(?:واحده?|احدي?|احده)","ا?ثن(?:ت)?(?:ين|ان)",
        "ثلا?ثه?","اربعه?","خمسه?","سته?","سبعه?","ثمان(?:يه?|ي)?","تسعه?"]
AR_T = ["","عشره?"] + [x+"[يو]ن" for x in ("عشر","ثلا?ث","اربع","خمس","ست","سبع","ثمان","تسع")]
FA_U = "_ يك دو سه چهار پنج شش هفت هشت نه ده يازده دوازده سيزده چهارده پانزده شانزده هفده (?:هجده|هيجده) نوزده".split()
FA_T = "_ ده بيست سي چهل پنجاه ش[صس]ت هفتاد هشتاد نود".split()
FA_H = "_ (?:يك)?صد (?:دويست|دويصد) (?:سي|سه)صد چهارصد (?:پان|پنج)صد ششصد هفتصد هشتصد (?:نه|نوه)صد".split()
H="(?:ما?[ءئي]?[هت]|ماي?ه|مائه|ماءه)"
K="الفا?"
TARGETS=(540,571,662,693,1324,1386)
OTHERS=(65,130,19,216)
SCALE=TARGETS+OTHERS
EXTRA=(361,2)
Q=re.compile("(?:[وف]?)(?:قد|س|ي|ت|ن|ا|ل|لي|ب)?قض(?:ي|يت|ينا|ت|يتما|يتم|وا|وه|اه|يها|ياه|يه|يا|ين|يتن|يات|يتا|ائه|آء|اء|ائهم|ائهما|ا)")
B=re.compile(PREFIX+"بيان(?:ي|كم|ها|ه)?")
Y=re.compile(PREFIX+"(?:سنه|سنة|سنتي|سنتين|سنتان|سنين|سنون|سنوات|عام|عاما|اعوام|سال|سالي|سالها|سالهاي)")
G=re.compile(PREFIX+"(?:ذهب|فضه|فضة|زر|طلا|نقره|درهم|دينار|مثقال|مثاقيل)(?:ا|ها|ين|ان|ه|ي)?")
AFTER=re.compile("[فوب]?بعد(?:ما|از|ه|ها|ي)?|بما")
Q_HEAD=re.compile("قض[يتاوة]")
GOLD=re.compile(PREFIX+"(?:ذهب|زر|طلا)(?:ا|ها|ين|ان|ه|ي)?")
EXACT_LETTER=re.compile(PREFIX+"(?:مقت|متكبر)")


def together(xs):
    return "و?".join(x for x in xs if x)


def alternate(rows):
    return "(?:"+"|".join(sorted(set(rows),key=lambda w:(-len(w),w)))+")"


def ar_pair(n):
    t,u=divmod(n,10)
    if not t:
        return AR_U[u]
    if not u:
        return AR_T[t]
    a,b=AR_U[u],AR_T[t]
    if t==1:
        if u==2:
            a="ا?ثن(?:ت)?[اي]"
        return a+b
    return alternate([a+"و"+b,b+"و"+a])


def arabic(n):
    k,r=divmod(n,1000)
    h,z=divmod(r,100)
    first={0:"",1:K,2:"الف(?:ين|ان)"}.get(k)
    if k>=3:
        first=ar_pair(k)+"(?:الاف|الوف|الفا?)"
    mid={0:"",1:H,2:"ما?[ئيء]?ت[اي]ن"}.get(h)
    if h>=3:
        mid=AR_U[h]+H
    terms=[q for q in (first,mid,ar_pair(z)) if q]
    return alternate(together(arr) for arr in permutations(terms))


def persian(n):
    k,r=divmod(n,1000)
    h,z=divmod(r,100)
    t,u=divmod(z,10)
    first="" if not k else "(?:يك)?هزار" if k==1 else FA_U[k]+"هزار"
    mid=FA_H[h] if h else ""
    unit="" if not z else FA_U[z] if z<20 else together([FA_T[t],FA_U[u] if u else ""])
    return together([first,mid,unit])


@lru_cache(None)
def expression(n):
    return re.compile(alternate([arabic(n),persian(n)]))


def candidates(a,numbers):
    """Report numbers with intervening blanks ignored and both edges labelled."""
    strings=[t[-1].replace("ة","ه") for t in a]
    offsets=[0]+list(accumulate(map(len,strings)))
    text="".join(w if not w.isdigit() else "#"*len(w) for w in strings)
    for j,w in enumerate(strings):
        if w.isdigit() and int(w) in numbers:
            yield j,j,int(w),"digits","",""
    for n in numbers:
        for m in expression(n).finditer(text):
            i=bisect_right(offsets,m.start())-1
            j=bisect_right(offsets,m.end()-1)-1
            left=text[offsets[i]:m.start()]
            right=text[m.end():offsets[j+1]]
            label="plain" if not left and not right else (
                "prefix" if (not right and re.fullmatch("[وف]?[بل]?(?:ال)?",left)) else "partial")
            yield i,j,n,label,left,right


@lru_cache(maxsize=150000)
def describe(w):
    return tuple(k for k,p in (("year",Y),("temple",TEMPLE),("precious",G),("gold",GOLD),
                                ("q",Q),("number",NUMBER),("bayan",B),("after",AFTER),
                                ("quantity",QUANTITY),("maqt_mutakabbir",EXACT_LETTER))
                 if p.fullmatch(w)) + (("quantity",) if w.isdigit() else ())


def neighbours(a,l,h):
    return [(j,key) for j in range(max(0,l),min(h+1,len(a))) for key in describe(a[j][-1])]


def cues(a,marked,keys):
    return where(a,sorted({j for j,k in marked if k in keys}))


def role(a,i,j,n,label,left,right):
    marked=neighbours(a,i-25,j+25)
    def collect(*keys):
        return cues(a,marked,keys)
    return [loc(a[i]),loc(a[j]),n,label,left,right," ".join(w for _,_,w in a[i:j+1]),
            collect("year"),collect("temple"),collect("gold"),collect("precious"),
            collect("bayan"),collect("q"),collect("number"),collect("after"),
            " ".join(t[-1] for t in a[max(0,i-5):j+6])]


def qspace(a,pin,fam):
    for i,t in enumerate(a):
        if not Q_HEAD.search(t[-1]):
            continue
        for span in (25,60):
            m=neighbours(a,i-span,i+span)
            def which(*keys):
                return cues(a,m,keys)
            b=which("bayan")
            exact=Q.fullmatch(t[-1])
            amount=which("year","number","quantity","maqt_mutakabbir")
            if b or pin=="BB00035":
                yield [pin,fam,loc(t),t[-1],int(bool(exact)),span,b,amount,
                       which("year"),which("temple"),which("gold"),which("after"),
                       " ".join(t[-1] for t in a[max(0,i-6):i+12])]


def grid_totals(html):
    gs,b=tables(html)
    for source,cells in gs.items():
        for f in FIG:
            q=[cells[f,l] for l in LINE if (f,l) in cells]
            a=sum(r[1] for r in q)
            v=sum(r[2] for r in q)
            calc=sum(b)*f
            yield [source,f,len(q),calc,693*f,361*f,19*f,65*f,2*f,108*f,
                   a,v,a-calc if len(q)==11 else "",v-calc if len(q)==11 else "",
                   " ".join(w for w,x,y in q)," ".join(str(x) for w,x,y in q),
                   " ".join(str(y) for w,x,y in q)]


def test():
    def hits(s):
        w=list(tokenize([(1,s)],digits=True))
        return {n for i,j,n,label,x,y in candidates(w,SCALE) if label!="partial"}
    assert 662 in hits("بعدما قضى من البیان ستماة واثنین وستین سنة")
    assert 662 in hits("ششصد و شصت و دو")
    assert 662 in hits("ستّمائة و اثنان و ستّون")
    assert 540 in hits("پانصد و چهل")
    assert 571 in hits("خمسمائة و احد و سبعون")
    assert 693 in hits("۶۹۳")
    assert 1386 in hits("هزار و سيصد و هشتاد و شش")
    assert 1324 in hits("الف وثلاثمائة واربعة وعشرون")
    assert 1324 in hits("هزار و سیصد و بیست و چهار")
    assert 19 in hits("تسعة عشر")
    assert 216 in hits("مائتين و ستة عشر")
    assert not hits("ستماة ۳ اثنين و ستين")
    assert "year" in describe("سنة") and "q" in describe("قضي")
    assert "after" in describe("بعدما")
    assert "temple" in describe("هيكل")
    assert "bayan" in describe("البيان")
    assert "gold" in describe("ذهبا")
    assert all(expression(n) for n in range(662,19*662+1,662))
    assert sum(tables(None)[1])==662

def run(root,out):
    out.mkdir(exist_ok=True,parents=True)
    html=root/"plates/japa16.html"
    _,base=tables(html)
    grid=list(grid_totals(html))
    save(out,"temple-sums.csv","source figure n times662 times693 times361 times19 "
         "times65 times2 times108 summed_print summed_words difference_print "
         "difference_words names printed values",grid)
    totals={n*f for f in FIG for n in base+[662,693]}
    totals.update(row[j] for row in grid if row[2]==11 for j in (10,11))
    totals.update(SCALE+EXTRA)
    allrows,arr,q,letters=[],[],[],[]
    for pin,fam,raw in inclusion.readings(root/"collection"):
        book=pin=="BB00035"
        for a in parts(tokenize(raw,digits=True),False):
            q.extend(qspace(a,pin,fam))
            for i,j,n,k,l,r in candidates(a,sorted(totals) if book else SCALE):
                row=[pin,fam,*role(a,i,j,n,k,l,r)]
                if n in SCALE:
                    allrows.append(row)
                if book:
                    arr.append(row)
            for i,t in enumerate(a):
                if EXACT_LETTER.fullmatch(t[2]):
                    if book or any(k in ("year","number","bayan","temple","gold")
                                   for _,k in neighbours(a,i-25,i+25)):
                        letters.append([pin,fam,*role(a,i,i,"","letters","","")])
    asc="pin family first last value form prefix suffix phrase year temple gold precious bayan q number after context"
    save(out,"temple-years.csv",asc,allrows)
    save(out,"temple-book.csv",asc,arr)
    save(out,"temple-letter-years.csv",asc,letters)
    save(out,"temple-passed.csv","pin family place form exact span bayan any_amount year "
         "temple gold after context",q)
    stats=[]
    for m in base+[662,693]:
        for f in FIG:
            n=m*f
            rows=[r for r in arr if r[4]==n]
            exact=[r for r in rows if r[5]!="partial"]
            stats.append([m,f,n,len(exact),len(rows)-len(exact),
                          " ".join(r[2] for r in exact),
                          " ".join(r[2] for r in rows if r[5]=="partial")])
    save(out,"temple-scale.csv","base figure value exact partial places partial_places",stats)
    sumrows=[]
    for author in ("BB","BH"):
        for n in SCALE:
            for shape in ("digits","plain","prefix","partial"):
                selected=[r for r in allrows if r[0][:2]==author and r[4]==n and r[5]==shape]
                sumrows.append([author,n,shape,len(selected),len(set(r[0] for r in selected)),
                                len(set(r[1] for r in selected)),
                                *[sum(bool(r[z]) for r in selected) for z in range(9,17)]])
    save(out,"temple-explicit.csv","author value form n pins families year temple gold "
         "precious bayan q number after",sumrows)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root",type=Path,nargs="?")
    parser.add_argument("out",type=Path,nargs="?")
    args=parser.parse_args()
    test()
    if args.root:
        if not args.out:
            parser.error("Please supply the results directory.")
        run(args.root,args.out)
