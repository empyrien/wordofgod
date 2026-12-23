"""Fixed comparison in six-plan.md. The main orthographies are the first ones.

Without arguments run the spelling checks only. Otherwise pass the source
folder containing collection/ and prayers/, and the output folder.
"""
import argparse
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import product
from pathlib import Path

from annual_screens import DOWN
from fard import corpus, tokenize, parts, save
from gold import loc, example
from reduced import value


AR="_ واحد اثنان ثلاثة اربعة خمسة ستة سبعة ثمانية تسعة عشرة".split()
AR_ALT="_ واحدة اثنتان ثلاث اربع خمس ست سبع ثمان تسع عشر".split()
AR_T="_ عشرة عشرون ثلاثون اربعون خمسون ستون سبعون ثمانون تسعون".split()
FA="_ يك دو سه چهار پنج شش هفت هشت نه ده يازده دوازده سيزده چهارده پانزده شانزده هفده هجده نوزده".split()
FA_T="_ ده بيست سي چهل پنجاه شصت هفتاد هشتاد نود".split()
AR_OPTIONS={1:["احد","احدي"],2:["اثنين","اثنتين"],8:["ثمانيه","ثمانيا","ثمانية"]}
FA_OPTIONS={4:["چار"],18:["هيجده","هژده"]}
JOINERS=("","و","ف")


def variants(n,side):
    if side=="ar":
        if n<=10:
            yield AR[n]
            yield AR_ALT[n]
            yield from AR_OPTIONS.get(n,[])
        elif n<20:
            if n==11:
                yield "احد عشر"
                yield "احدي عشرة"
            elif n==12:
                for v in ("اثنا عشر","اثني عشر","اثنتا عشرة","اثنتي عشرة"):
                    yield v
            else:
                yield AR[n-10]+" عشر"
                yield AR_ALT[n-10]+" عشرة"
        else:
            t,u=divmod(n,10)
            units=(AR[u],AR_ALT[u],*AR_OPTIONS.get(u,[])) if u else ("",)
            for w,end in product(units,(AR_T[t],AR_T[t][:-2]+"ين")):
                yield (w+" و" if w else "")+end
    elif n<20:
        yield FA[n]
        yield from FA_OPTIONS.get(n,[])
    else:
        t,u=divmod(n,10)
        for a,b in product([FA_T[t]]+["شست"]*(t==6),
                           [FA[u],*FA_OPTIONS.get(u,[])] if u else [""]):
            yield a+(" و "+b if b else "")


def forms(n,side):
    found=list(dict.fromkeys(variants(n,side)))
    if side=="ar":
        found+=list(dict.fromkeys(w.replace("ة","ه") for w in found if "ة" in w))
    return list(dict.fromkeys(found))


def digits(n):
    return sum(map(int,str(n)))


def final(n):
    while n>9:
        n=digits(n)
    return n


def pairs():
    for n in range(1,100):
        for (i,a),(j,b) in product(enumerate(forms(n,"ar")),enumerate(forms(n,"fa"))):
            s,t=value(a.replace(" ","")),value(b.replace(" ",""))
            assert s and t
            yield [n,a,b,int(i==j==0),s,t,digits(s),digits(t),digits(n),final(s),final(t),final(n),
                   int(final(s)==final(t)==final(n)),int(digits(s)==digits(t)==digits(n)),int(s==n*100),int(t==n*100)]


def options():
    for form in ("ستة","سته","ستت","ستته","ستتة","ستتت","شش","ها","هاء","هو","شش هزار","شش هزار و پنج"):
        for use in ((0,1) if "ء" in form else (0,)):
            n=value(form.replace(" ",""))+use*form.count("ء")
            yield [form,use,n,digits(n),final(n)]


def vocabulary():
    """Explicit leading and trailing fusion allowances. Only the first spelling is strict."""
    out=defaultdict(set)
    for n in range(1,20):
        for side in ("ar","fa"):
            for i,form in enumerate(forms(n,side)):
                for prefix in JOINERS:
                    for article in (("","ال") if side=="ar" else ("","ب")):
                        for fusion in ("","اگر"):
                            w=fusion+prefix+article+form
                            out[w].add((n,side,i==0 and form==w))
                            if " " in w:
                                out[w.replace(" ","")].add((n,side,False))
    # Keep the strictest label for an identical analysis.
    return {w:sorted((n,s,b) for n,s,b in vals if b or (n,s,True) not in vals)
            for w,vals in out.items()}


VOCAB=vocabulary()
BEGIN={k.split()[0] for k in VOCAB if " " in k}


@lru_cache(260000)
def lookup(w):
    out=list(VOCAB.get(w,()))
    if "را" in w:
        before,_,after=w.partition("را")
        # Keep the tail visible in the context, including possible false positives.
        for n,side,b in VOCAB.get(before,()):
            if not any(t[:2]==(n,side) for t in out):
                out.append((n,side,False))
    return out


def hits(a):
    for i,t in enumerate(a):
        w=t[2]
        for n,s,b in lookup(w):
            yield n,s,i,i,b
        if w in BEGIN and i+1<len(a):
            for n,s,b in lookup(w+" "+a[i+1][2]):
                yield n,s,i,i+1,b


def comparisons(a,items):
    near=[i for i,t in enumerate(a) if DOWN.search(t[2])]
    for k,(n,s,i,j,b) in enumerate(items):
        for m,t,f,g,c in items[k+1:]:
            if f-j>5:
                break
            if f<=j or n!=m or s==t:
                continue
            cues=[q for q in near if max(max(i-q,q-j,0),max(f-q,q-g,0))<=12]
            # Explicit distances are from the nearest edge of each phrase.
            assert cues==[q for q in near if max(i-q,q-j,f-q,q-g,0)<=12]
            yield [n,s,t,loc(a,i),loc(a,j),loc(a,f),loc(a,g),int(b and c),f-j,
                   " ".join(loc(a,u) for u in cues),example(a,i,g,13)]


def descent(a,items):
    near=[i for i,t in enumerate(a) if DOWN.search(t[2])]
    for u in near:
        for n,s,i,j,strict in items:
            if max(i-u,u-j,0)<=12:
                yield [loc(a,u),a[u][2],n,s,loc(a,i),loc(a,j),int(strict),example(a,min(i,u),max(j,u),5)]


def test():
    def scan(text):
        a=list(tokenize([(1,text)],digits=True))
        return list(comparisons(a,list(hits(a))))
    assert scan("ستة شش")[0][7:9]==[1,1]
    assert scan("اگرسته را تنزّل دهی بشش")[0][7:10]==[0,4,"1.3"]
    assert scan("اثنا عشر دوازده")[0][7]==1
    assert scan("دو ثلاث عشرة")==[]
    assert scan("تسعة عشر را نوزده")[0][0]==19
    assert scan("شش از آن رقم که در ستة")==[]
    assert scan("ستة را در آن جای شش")[0][8]==5
    assert len([q for q in pairs() if q[3]])==99
    assert all(k==final(k) or k%9==final(k)%9 for k in range(1,999))
    assert value("ستة")==465 and value("شش")==600


def run(root,dest):
    dest.mkdir(parents=True,exist_ok=True)
    save(dest,"switch-pairs.csv","number ar fa main va vf sa sf sn ra rf rn both_root both_step ar100 fa100",pairs())
    save(dest,"switch-spellings.csv","form hamza total step final",options())
    density=Counter()
    transit,down=[],[]
    for pin,family,raw in corpus(root):
        by=pin[:2]
        density[by,"texts"]+=1
        for a in parts(tokenize(raw,digits=True),False):
            density[by,"runs"]+=1
            density[by,"words"]+=len(a)
            items=list(hits(a))
            for n,s,i,j,b in items:
                density[by,s+"-all"]+=1
                density[by,s+"-main"]+=int(b)
            if items:
                transit.extend([pin,family,*v] for v in comparisons(a,items))
                down.extend([pin,family,*v] for v in descent(a,items))
    save(dest,"switch-extent.csv","source kind count",[[*k,v] for k,v in sorted(density.items())])
    save(dest,"switch-meets.csv","work family number first second start end next last strict distance descent context",transit)
    save(dest,"switch-descents.csv","work family place cue number side start end strict context",down)
    assert sum(m for (side,k),m in density.items() if k=="texts")==23230
    assert any(t[0]=="BB00001" and t[2]==6 and t[-2]=="1526.24" for t in transit)


if __name__=="__main__":
    test()
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root",type=Path,nargs="?")
    parser.add_argument("out",type=Path,nargs="?")
    args=parser.parse_args()
    if args.root:
        if not args.out:
            parser.error("supply output directory")
        run(args.root,args.out)
