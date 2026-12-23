"""Freeze flanks and grammatical predictions ahead of comparing the intervening words.
python3 -B will_forecast.py COLLECTION NEW_FILE.csv
See will-method.md for exposures, earlier results and competing forms.
"""
from bisect import bisect_right
from collections import Counter,defaultdict
from pathlib import Path
from hashlib import sha256
import csv
import re
import sys
import epithet
inclusion=epithet.p.inclusion

MONTH=epithet.BASE
ONE="بهي جلل جمل عظم نور رحم كلم كمل سمو عزز شيء علم قدر قول سأل شرف سلط ملك علي".split()
TWO="بهي جلل جمل عظم نور وسع تمم كمل كبر عزز قدم نفذ طول رضي حبيب شرف دوم فخر علي".split()
assert len(ONE)==len(TWO)==len(MONTH)==19
CAL=list(range(1,20))
DAWN=CAL[:11]+[13,12]+CAL[13:]
ORDER={"calendar":CAL,"prayer":DAWN}
SAMPLE=inclusion.GROUPS["BB00005"]["main"]
VERB=re.compile("[وف]?(?:م?ما)?شاء(?:الله)?$")
FIELDS="panel pin family seen part lex order slot kind frame places positions anchors coded will verbguess terms sameguess counts".split()


def schemes():
    (d,e),ambiguous=epithet.build()
    assert not ambiguous
    literal={p+w:i for p in ("","ال") for i,w in enumerate(MONTH,1)}
    basic={k:v for k,v in d.items() if v>0}
    multi=defaultdict(set)
    for k,v in e.items():
        multi[k].add(abs(v))
    for words in (ONE,TWO):
        for i,key in enumerate(words,1):
            for p in ("","و","ف"):
                multi[p+"ال"+epithet.normalize(key)].add(i)
    related={k:min(v) for k,v in multi.items() if len(v)==1}
    scanned={**related,**{p+"الحبب":15 for p in ("","و","ف")}}
    return dict(related=related,narrow=basic,literal=literal,print=scanned)


def flanks(a,order):
    """Left-to-right, earliest eligible flank, without a search for the middle."""
    pos=defaultdict(list)
    for i,n in a:
        if n:
            pos[n].append(i)
    for i in range(2,17):
        for start in pos[order[i-2]]:
            kept=[start]
            for q,maximum in ((i-1,30),(i+1,60),(i+2,30)):
                target=pos[order[q]]
                j=bisect_right(target,kept[-1])
                if j>=len(target) or target[j]-kept[-1]>maximum:
                    break
                kept.append(target[j])
            if len(kept)==4:
                yield order[i],tuple(kept)


def side(text,ix,p,move,width):
    """Nearest to farthest, truncated at a page unit or at another flank."""
    context=[]
    for n in range(1,width+1):
        u=p+move*n
        if not(0<=u<len(text.words)) or u in ix or text.locations[p][0]!=text.locations[u][0]:
            break
        context.append(text.words[u])
    return context


def frame(text,ix):
    for name,move in (("prefix",-1),("suffix",1)):
        width=min(2,ix[1]-ix[0]-1,ix[3]-ix[2]-1)
        if width<1:
            break
        ss=[side(text,ix,p,move,width) for p in ix]
        for n in range(width,0,-1):
            if min(map(len,ss))>=n and len({tuple(v[:n]) for v in ss})==1:
                return name,move,ss[0][:n]
    return "none",-1,[]


def frequency(seq):
    seen=Counter()
    for offsets in seq:
        seen.update(set(offsets))
    return max(seen.values(),default=0)


def guess(n):
    return "gap" if n>=3 else "present" if n==0 else "abstain"


def expressions(windows,lex,move):
    """Positions are counted from the changing word to the start of the expression."""
    verbs=[]
    ids=defaultdict(list)
    for v in windows:
        z={}
        for j,w in enumerate(v):
            if w in lex:
                z.setdefault(lex[w],set()).add(j)
        for k,values in z.items():
            ids[k].append(values)
        verbs.append({j for j,w in enumerate(v) if VERB.fullmatch(w) and
                      (w.endswith("الله") or (0<=j+move<len(v) and v[j+move]=="الله"))})
    return frequency(verbs),[frequency(ids[i]) for i in CAL]


def record(text,part,kind,lex,order,slot,ix):
    author,_,pin,family=text.key
    how,move,ctx=frame(text,ix)
    w=text.words
    width=min(8,ix[1]-ix[0]-1,ix[3]-ix[2]-1)
    verb,counts=expressions([side(text,ix,p,move,width) for p in ix],lex,move)
    t=counts[slot-1]
    label=lambda v:" ".join(map(str,v))
    places=label("{}.{}".format(*text.locations[i]) for i in ix)
    return dict(zip(FIELDS,(author,pin,family,int(family==SAMPLE),part,kind,order,slot,how,
                            label(ctx[::-1] if move==-1 else ctx),places,label(j+1 for j in ix),
                            label(w[j] for j in ix),label(lex[w[j]] for j in ix),
                            verb,guess(verb) if slot==11 else "",t,guess(t),label(counts))))


def stream(source):
    for pin,family,paragraphs in inclusion.readings(source):
        for part,data in enumerate(epithet.primary(pin,family,paragraphs),1):
            yield pin,part,data


def forecasts(source):
    maps=schemes()
    for pin,part,data in stream(source):
        for kind,d in maps.items():
            tokens=[(i,d[a]) for i,a in enumerate(data.words) if a in d]
            if len(tokens)<4:
                continue
            for order,sequence in ORDER.items():
                for slot,ix in flanks(tokens,sequence):
                    yield record(data,part,kind,d,order,slot,ix)

def test():
    d=schemes()["related"]
    def trial(v):
        words=v.split()
        t=epithet.Data(("BB","excluded","BB00005",SAMPLE),words,[(1,j+1)for j in range(len(words))])
        a=[(j,d.get(x))for j,x in enumerate(words)]
        return [record(t,1,"related",d,"calendar",s,ix)for s,ix in flanks(a,CAL) if s==11]
    toy="قل ما شاء الله من ذلك ال{}"
    keys=["كبر","عزز","علم","قدر"]
    original=" ".join(toy.format(w) for w in keys)
    q,=trial(original)
    assert q["frame"]=="من ذلك" and q["will"]==4 and q["verbguess"]=="gap"
    assert q["seen"]==1 and q["sameguess"]=="present" and q["coded"]=="9 10 12 13"
    assert trial(original.replace("ما شاء الله","ماشاءالله"))[0]["will"]==4
    assert trial(original.replace("ما شاء الله","مما شاءالله"))[0]["will"]==4
    assert trial(original.replace("شاء","يشاء"))[0]["will"]==0
    assert trial(original.replace("شاء","امر",2))[0]["verbguess"]=="abstain"
    assert trial(original.replace("شاء","امر",1))[0]["verbguess"]=="gap"
    assert trial(original.replace("ما","المشية"))[0]["sameguess"]=="gap"
    assert trial(original.replace("ما","المشية",1))[0]["sameguess"]=="abstain"
    assert trial(original.replace("القدر","القدير"))==[]
    assert trial(original.replace("العلم",("صف "*80)+"العلم"))==[]
    assert not trial(original.replace("العلم","_").replace("القدر","العلم").replace("_","القدر"))
    assert not trial(original.replace("العزز","-"))
    assert trial("الاسماء كلها العزة كلها العلم كلها القدرة كلها")[0]["kind"]=="suffix"
    assert trial("الاسماء العزة العلم القدرة")[0]["kind"]=="none"
    assert set(schemes()["print"]) - set(d)=={"الحبب","والحبب","فالحبب"}


if __name__=="__main__":
    test()
    if len(sys.argv)>1:
        path=Path(sys.argv[2])
        with path.open("x",encoding="utf8",newline="") as f:
            out=csv.DictWriter(f,FIELDS,lineterminator="\n")
            out.writeheader()
            out.writerows(forecasts(Path(sys.argv[1])))
        print("assignments",sum(1 for _ in path.open())-1,"sha256",sha256(path.read_bytes()).hexdigest())
