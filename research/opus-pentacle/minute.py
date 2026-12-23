"""Match an attested quotation and look for independent cues to a paraphrase.

See minute-plan.md. No translation, assigned duration or conjectural OCR
change is an input. Coordinates retain numbers. Index 1 begins a record.
"""
from pathlib import Path
from collections import Counter, defaultdict
from bisect import bisect_left, bisect_right
from random import Random
import argparse
import re

from waw import tokenize,inclusion
from same import save
from mim import normalize

START="تو را محتجب نكند كثرت اين خلق"
MID="اگر فرض تصور شود در يك ظهوري شجره حقيقت"
MINUTE="تسع تسع عشر عشر"
TIME=re.compile("[وف]?[بل]?(?:ال)?(دقيق[هة]|ان|لحظ[هة]|ثاني[هة]|ساعت|ساعة)")
GH=re.compile("[وف]?ب?(?:ال)?غريس")
LESS=re.compile("[وف]?ب?(?:ال)?غرس")
DELAY=re.compile("تاخير|صبر|معطل|مهلت")
FIRST="اولمنامن"
KEYS="mcag"
LOOSE="rdag"
SAMPLES=9999
SEED=346210


def occurrence(w,i,stem):
    # Ignore whitespace, never a letter or the rest of a word.
    part=""
    for j in range(i,min(len(w),i+len(stem))):
        if w[j] is None:
            break
        part+=w[j]
        if part==stem:
            return j
        if not stem.startswith(part):
            break
    return None


def quotation(base):
    ref=None
    for pin,fam,paras in inclusion.readings(base,"BH"):
        if pin=="BH00004":
            ref=normalize(dict(paras)[344])
            break
    assert ref and START in ref and MID in ref
    return ref[ref.index(START):].split("انتهي")[0].split()


def best(quote,source):
    # Longest contiguous run, all ties. A None breaks any run.
    lookup=defaultdict(list)
    for j,w in enumerate(quote):
        lookup[w].append(j)
    maximum=0
    prev={}
    found=[]
    for i,w in enumerate(source):
        now={}
        for j in lookup.get(w,()):
            size=1+prev.get(j-1,0)
            now[j]=size
            if size>=maximum:
                if size>maximum:
                    found=[]
                found.append((i+1-size,i,j+1-size,j))
                maximum=size
        prev=now
    return maximum,found


def nearest(group,val,span):
    return group[bisect_left(group,val-span):bisect_right(group,val+span)]


def cues(w):
    types=defaultdict(list)
    following=[]
    for i,s in enumerate(w):
        if s is None:
            continue
        if "استعداد" in s:
            types["r"].append(i)
        if DELAY.search(s):
            types["d"].append(i)
        if GH.fullmatch(s):
            types["g"].append(i)
        if LESS.fullmatch(s):
            types["s"].append(i)
        if s.startswith("اول") and occurrence(w,i,FIRST) is not None:
            types["a"].append(i)
        if s.startswith("تسع"):
            j=occurrence(w,i,MINUTE.replace(" ",""))
            exact=any(occurrence(w,i,MINUTE.replace(" ","")+t) is not None for t in ["دقيقه","دقيقة"])
            if j is not None or exact:
                types["f"].append(i)
            if exact:
                types["m"].append(i)
        if s=="تسع":
            for j in range(max(i-5,0),min(len(w),i+6)):
                if w[j] and TIME.fullmatch(w[j]) and None not in w[min(i,j):max(i,j)+1]:
                    following.append((i,j))
    for i in types["r"]:
        if any(None not in w[min(i,j):max(i,j)+1] for j in nearest(types["d"],i,40)):
            types["c"].append(i)
    return types,following


def spans(w):
    begin=0
    for i,v in enumerate(w):
        if v is None:
            if begin<i:
                yield begin,i
            begin=i+1
    if begin<len(w):
        yield begin,len(w)


def windows(hits,keys,lo,hi):
    # Only a marker of a scoring type may center a window.
    centers=sorted({j for k in keys for j in hits.get(k,()) if lo<=j<hi})
    for i in centers:
        selected={}
        for k in keys:
            z=hits.get(k,())
            a=bisect_left(z,max(i-80,lo))
            b=bisect_right(z,min(i+80,hi-1))
            if b>a:
                selected[k]=z[a:b]
        yield i,selected


def permute(eligible,threshold):
    if not eligible or threshold<3:
        return 0,0,""
    rng=Random(SEED)
    hits=0
    for _ in range(SAMPLES):
        anywin=False
        for n,groups,blocks in eligible:
            h={}
            for key in KEYS:
                step=rng.randrange(n)
                h[key]=sorted((j+step)%n for j in groups.get(key,()))
            for lo,hi in blocks:
                if any(len(test)>=threshold for i,test in windows(h,KEYS,lo,hi)):
                    anywin=True
                    break
            if anywin:
                break
        hits+=int(anywin)
    return hits,SAMPLES,(hits+1)/(SAMPLES+1)


def point(t):
    return f"{t[0]}.{t[1]}" if t is not None else "-"


def sources(w,t,quote):
    size,seen=best(quote,w)
    for i,j,k,m in seen:
        yield ["words",size,i+1,j+1,point(t[i]),point(t[j]),k+1,m+1," ".join(w[i:j+1])]
    for label,phrase in (("start",START),("middle",MID)):
        for i,s in enumerate(w):
            if s and s.startswith(phrase[0]):
                j=occurrence(w,i,phrase.replace(" ",""))
                if j is not None:
                    yield [label,j+1-i,i+1,j+1,point(t[i]),point(t[j]),"",""," ".join(w[i:j+1])]


def merged(regions):
    p=[]
    for a,b in sorted(regions):
        if p and a<=p[-1][1]+1:
            p[-1][1]=max(b,p[-1][1])
        else:
            p.append([a,b])
    return p


def trial():
    expected=[(1,2,0,1),(4,5,0,1)]
    assert best(["a","b","c"],["z","a","b",None,"a","b"])==(2,expected)
    x=MINUTE.split()
    assert occurrence(x,0,"تسعتسععشرعشر")==3
    assert occurrence(["تسع",None,"تسع"],0,"تسعتسع") is None
    assert cues(x+["دقيقه"])[0]["m"]==[0]
    assert not cues(x+["دقايق"])[0]["m"]
    assert cues(["تسعتسع","عشرعشردقيقة"])[0]["m"]==[0]
    assert cues(["استعداد"]+["ع"]*39+["يتاخر","صبر"])[0]["c"]==[]
    assert cues(["استعداد"]+["ع"]*39+["صبر"])[0]["c"]==[0]
    assert cues(["استعداد",None,"معطل"])[0]["c"]==[]
    assert cues(["اول","منامن"])[0]["a"]==[0]
    assert list(spans(["ا","ب",None,"ة"]))==[(0,2),(3,4)]
    h={"c":[1],"g":[81],"a":[161]}
    assert [len(x) for i,x in windows(h,KEYS,0,162)]==[2,3,2]
    assert [len(x) for i,x in windows(h,KEYS,0,161)]==[2,2]
    assert merged([(1,4),(8,10),(3,6),(11,14)])==[[1,6],[8,14]]

def run(base,out):
    out.mkdir(exist_ok=True,parents=True)
    quote=quotation(base)
    marks=[]
    time=[]
    bands=[]
    reads=[]
    nearby=[]
    high=0
    possible=[]
    covered=Counter()
    for pin,fam,paras in inclusion.readings(base):
        arr=list(tokenize(paras,digits=True))
        w=[item[2] if item else None for item in arr]
        types,minutes=cues(w)
        covered[pin[:2]]+=1
        # Original positions for display, gap-free word indices for rotation.
        indices=[]
        blocks=[]
        for lo,hi in spans(w):
            blocks.append((len(indices),len(indices)+hi-lo))
            indices.extend(range(lo,hi))
        test={k:[bisect_left(indices,m) for m in vals] for k,vals in types.items()}
        if pin.startswith("BB") and sum(bool(test.get(k)) for k in KEYS)>=3:
            possible.append((len(indices),test,blocks))
        for typ,vals in sorted(test.items()):
            for j in vals:
                m=indices[j]
                marks.append([pin,fam,typ,j+1,point(arr[m]),w[m]])
        for i,j in minutes:
            time.append([pin,fam,point(arr[i]),point(arr[j]),j-i,w[j]])
        for keys in (KEYS,LOOSE):
            if sum(bool(test.get(k)) for k in keys)<2:
                continue
            for lo,hi in blocks:
                for i,subset in windows(test,keys,lo,hi):
                    if keys==KEYS and pin.startswith("BB"):
                        high=max(high,len(subset))
                    if len(subset)<2:
                        continue
                    bands.append([pin,fam,keys,point(arr[indices[i]]),len(subset),"".join(subset),
                                  " ".join(k+"."+point(arr[indices[u]]) for k,v in subset.items() for u in v)])
        if pin=="BB00005":
            columns=list(sources(w,arr,quote))
            for mode,n,i,j,p1,p2,a,b,raw in columns:
                reads.append([mode,n,bisect_left(indices,i-1)+1,bisect_left(indices,j-1)+1,p1,p2,a,b,
                              " ".join(raw.split()[:18])])
            domains=[]
            for mode,n,i,j,*_ in reads:
                if mode!="words" or n<5:
                    continue
                for lo,hi in blocks:
                    if lo<=i-1<hi:
                        domains.append((max(lo,i-1-1000),min(hi-1,j-1+1000)))
            for lo,hi in merged(domains):
                for k,vals in sorted(test.items()):
                    for i in vals:
                        if lo<=i<=hi:
                            nearby.append([pin,k,i+1,point(arr[indices[i]]),lo+1,hi+1,w[indices[i]]])
                if not any(a[4]==lo+1 and a[5]==hi+1 for a in nearby):
                    nearby.append([pin,"none","","",lo+1,hi+1,""])
    save(out,"minute-hits.csv","pin family type token place word",marks)
    save(out,"minute-times.csv","pin family nine time distance term",time)
    save(out,"minute-bands.csv","pin family test center n types positions",bands)
    save(out,"minute-quote.csv","method length start end first last quote_first quote_last opening",reads)
    save(out,"minute-anchor.csv","pin type token place windowstart windowend word",nearby)
    def tally():
        for tag in ["BB","BH"]:
            for k in sorted(set(KEYS+LOOSE+"sf")):
                matches=[r for r in marks if r[0].startswith(tag) and r[2]==k]
                yield [tag,covered[tag],k,len(matches),len({r[0] for r in matches}),len({r[1] for r in matches})]
    save(out,"minute-totals.csv","author records type tokens pins families",tally())
    counts=permute(possible,high)
    save(out,"minute-random.csv","eligible max successes samples corrected",
         [[len(possible),high,*counts]])
    print(covered,len(possible),high,counts)


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("base",type=Path,nargs="?")
    ap.add_argument("out",type=Path,nargs="?")
    args=ap.parse_args()
    trial()
    if args.base:
        if not args.out:
            ap.error("supply an output path")
        run(args.base,args.out)
