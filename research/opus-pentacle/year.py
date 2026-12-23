"""Count written lists after bi, and test the prayer headings. See year-plan.md."""
from collections import Counter,defaultdict
from itertools import permutations
from pathlib import Path
import argparse
from math import factorial
import re

from waw import tokenize,txt,inclusion,parts

START=(2,34,60,83,135,157,180,203,219,239,265,289,307)
SAMPLE=[i for i in range(3,len(START)+1) if i!=7]
SEVEN=re.compile("[وف]?[بلك]?(?:ال)?(?:سبع|سبعة|هفت)")
LETTERS=re.compile("[وف]?[بلك]?(?:ال)?(?:احرف|حروف)(?:ات)?(?:ي|ك|ه|ها|هم|نا|كم)?")
FORMS="ما ينسب الي بما ينسب اليك".split()


def one(words,i,prefix,joined):
    if i>=len(words):
        return None
    w=words[i][2]
    if w.startswith(prefix) and w.endswith("ك") and len(w)>=4:
        return i+1
    if joined and w==prefix and i+1<len(words):
        v=words[i+1][2]
        if v.endswith("ك") and len(v)>=3:
            return i+2
    return None


def lists(words,joined):
    # Every eligible beginning. Only its maximal continuation is used.
    for j,(_,_,w) in enumerate(words):
        if w[0]!="ب":
            continue
        k=one(words,j,"ب",joined)
        if k is None:
            continue
        n=1
        while True:
            new=one(words,k,"و",joined)
            if new is None:
                break
            n+=1
            k=new
        if n>=3:
            yield j,k,n


def number_hits(nos,allowed):
    return sum(v in allowed[u] for u,v in zip(SAMPLE,nos))


def counts(allowed,keys):
    # In a partial assignment the identities of the used numbers
    # determine all choices that are still available.
    s={(0,0):1}
    for key in keys:
        nxt=Counter()
        for (mask,hits),weight in s.items():
            for index,x in enumerate(keys):
                if mask&(1<<index):
                    continue
                nxt[mask|(1<<index),hits+int(x in allowed[key])]+=weight
        s=nxt
    result={k:n for (mask,k),n in sorted(s.items())}
    assert sum(result.values())==factorial(len(keys))
    return result


def places(words,p):
    return " ".join(str(i) for _,i,w in words if p.fullmatch(w))


def token(s):
    return " ".join(x[2] for x in s)


def replacement(words):
    text=[w for _,_,w in words]
    for j,w in enumerate(text):
        if w=="بدل":
            a=j+1
            if text[a:a+1]==["اللهم"]:
                a+=1
            if text[a:a+6]==FORMS:
                yield j,a+6


def assess(rows):
    for policy in ("join","literal"):
        for code in ("last_two","all","last150"):
            hits={x:set() for x in SAMPLE}
            for row in rows:
                year,mode,length,*_=row
                if year in SAMPLE and mode==policy and (code=="all" or row[-2 if code=="last_two" else -1]):
                    hits[year].add(length)
            obs=number_hits(SAMPLE,hits)
            hist=counts(hits,SAMPLE)
            p=sum(n for k,n in hist.items() if k>=obs)/sum(hist.values())
            print(policy,code,obs,p,{k:sorted(v) for k,v in hits.items() if v})
            for k,n in hist.items():
                yield [policy,code,obs,k,n,p]


def blanks():
    # opportunity and zero-hit counts by author
    return Counter({k:0 for k in ("records","sections","both_paragraphs","both_sections","lists","both_lists",
                                 "both_6","both_7","both_8","both_other","bridges")})


def run(source,dest):
    dest.mkdir(exist_ok=True,parents=True)
    local=[]
    occurrences=[]
    verbal=[]
    ledger=defaultdict(blanks)
    prayers=[]
    for key,fam,raw in inclusion.readings(source):
        src=key[:2]
        if key=="BB00011":
            by_year={year:[(n,t) for n,t in raw if n>=start and (year==13 or n<START[year])]
                     for year,start in enumerate(START,1)}
            for year,pars in by_year.items():
                assert pars[0][0]==START[year-1]
                tokens=list(tokenize(pars))
                number=sum(t is not None for t in tokens)
                prayers.append([year,pars[0][0],pars[-1][0],len(pars),number])
                seen=0
                for section in parts(tokens,False):
                    for policy in ("join","literal"):
                        for a,b,n in lists(section,policy=="join"):
                            seg=section[a:b]
                            local.append([year,policy,n,seg[0][0],seg[0][1],seg[-1][1],token(seg),
                                          int(seg[0][0]>=pars[-2][0]),int(number-seen-a<=150)])
                    seen+=len(section)
                assert seen==number
        setname="same" if fam=="BB00011" else "rest"
        for policy in ("join","literal"):
            ledger[src,setname,policy]["records"]+=1
        previous=None
        markers={}
        sections=list(parts(tokenize(raw),False))
        for block in sections:
            par=block[0][0]
            markers.setdefault(par,[[],[]])
            for i,p in enumerate((SEVEN,LETTERS)):
                found=places(block,p)
                if found:
                    markers[par][i].append(found)
        for block in sections:
            par=block[0][0]
            # A marker may be anywhere in the paragraph. A list may
            # never cross an interruption or a paragraph break.
            seven,letters=(" ".join(ns) for ns in markers[par])
            both=bool(seven and letters)
            bridges=list(replacement(block))
            for a,b in bridges:
                verbal.append([key,fam,par,block[a][1],block[b-1][1],token(block[a:b])])
            for policy in ("join","literal"):
                tally=ledger[src,setname,policy]
                tally["sections"]+=1
                tally["bridges"]+=len(bridges)
                tally["both_sections"]+=int(both)
                tally["both_paragraphs"]+=int(both and previous!=par)
                for a,b,n in lists(block,policy=="join"):
                    tally["lists"]+=1
                    if both:
                        tally["both_lists"]+=1
                        tally["both_"+(str(n) if n in (6,7,8) else "other")]+=1
                        occurrences.append([key,fam,par,seven,letters,policy,n,block[a][1],block[b-1][1],token(block[a:b])])
            if both:
                previous=par
    assert len(prayers)==13
    txt(prayers,dest,"years.csv","year first last paragraphs words")
    txt(local,dest,"year-lists.csv","year policy count paragraph start end list last_two last150")
    txt(list(assess(local)),dest,"year-null.csv","policy window observed matches assignments p")
    txt(occurrences,dest,"year-seven.csv","pin family paragraph seven letters policy n start end list")
    txt(verbal,dest,"year-replace.csv","pin family paragraph start end words")
    labels=list(blanks())
    txt([[*key,*(r[z] for z in labels)] for key,r in sorted(ledger.items())],
        dest,"year-opportunity.csv","panel set policy "+" ".join(labels))
    print("Planned construction and letters with seven",len(occurrences),"verb phrase",len(verbal))


def check():
    seq=list(tokenize([(1,"بنعمتك وعفوك ورحمتك ومغفرتك ثم ب فضلك و نعمك و عفوك … و سؤالك")]))
    portions=list(parts(seq,False))
    assert len(portions)==2
    assert list(lists(portions[0],True))==[(0,4,4),(5,11,3)]
    assert list(lists(portions[0],False))==[(0,4,4)]
    seq=list(tokenize([(1,"بدل اللهم ما ينسب الي بما ينسب اليك بدل ما ينسب الي بما ينسب اليك")]))
    assert list(replacement(seq))==[(0,8),(8,15)]
    opts={1:{1,2},2:{2,3},3:{3}}
    assert counts(opts,[1,2,3])==Counter(sum(y in opts[x] for x,y in zip(opts,p)) for p in permutations(opts))


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("collection",type=Path,nargs="?")
    ap.add_argument("dest",type=Path,nargs="?")
    args=ap.parse_args()
    check()
    if args.collection:
        run(args.collection,args.dest)
