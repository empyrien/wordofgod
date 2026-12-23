"""Opportunity for other 28-member lists and for a direct textual instruction.

This file is an independent coverage test, not part of the six pair forecast.
Coordinates of the context screen use the stream retaining digits.
"""
from pathlib import Path
import argparse
from collections import defaultdict,Counter
from itertools import combinations,groupby
import re
from math import comb

from waw import inclusion,parts,tokenize,numbers,joined,item
from same import save,total
from light_sum import equal,repair

# All four candidates are retained for hand inspection. A bare alif may
# be a word about a letter and not a thousand at all.
THOUSAND=re.compile(r"[وف]?[بلك]?(?:ال)?(?:الف|1000|هزار|غين)(?:ا|ي|ه)?")
CARDINAL=re.compile(r"[وف]?[بلك]?(?:ال)?(?:سبع|سبعة|سبعه|هفت|7|14|چهارده|اربعة?عشر|اربعهعشر|اربععشرة)")
CHANGE=re.compile(r"بدل|عوض|ساوي|مساو|طابق|مطابق|مثل|تكرار|مكرر")
LARGER=re.compile(r"[وف]?[بلك]?(?:ال)?(?:ماتين|مايتين|مائة|مايه|مئة|ميه|الف|هزار|صد|دويست|دويستم)")
END="ك"


def nouns(words):
    return [w[2][1:] if len(w[2])>=4 and w[2][0]=="و" else w[2] for w in words]


def shapes(block,low=26):
    # The unattached waw is combined with the following word, without
    # renumbering that word. Keep it standalone before punctuation gaps.
    words=[w for i,w in enumerate(block) if not (w[2]=="و" and i+1<len(block) and
           block[i+1][2].endswith(END) and len(block[i+1][2])>=3)]
    good=[j for j,w in enumerate(words) if w[2].endswith(END) and len(w[2])>=3]
    if len(good)<low:
        return
    start=set(good)
    for step in (1,2):
        for i in good:
            if i-step in start:
                continue
            idx=i
            while idx in start:
                idx+=step
            seq=words[i:idx:step]
            if len(seq)<low:
                continue
            yield ("adjacent" if step==1 else "alternating"),"-",seq
    # Maximal two-step lists with a constant separator. Count a new
    # run beginning at the last noun if the separator changes there.
    for j in good:
        if j+2 not in start:
            continue
        middle=words[j+1][2]
        if j-2 in start and words[j-1][2]==middle:
            continue
        k=j
        while k+2 in start and words[k+1][2]==middle:
            k+=2
        seq=words[j:k+1:2]
        if len(seq)>=low:
            yield "fixed",middle,seq


def cues(block):
    qs=numbers(block)
    big=[j for j,w in enumerate(block) if THOUSAND.fullmatch(w[-1])]
    if not big and not qs:
        return
    ts=[s[2] for s in block]
    places={r[:2]:j for j,r in enumerate(block)}
    def row(kind,p,k,marks,relation):
        left=ts[p-1] if p else ""
        return [kind,item(block[p]),item(block[k])," ".join(ts[p:k+1]),left,int(bool(LARGER.fullmatch(left))),
                " ".join(item(block[j])+"="+ts[j] for j in marks),
                " ".join(item(block[j])+"="+ts[j] for j in relation)]
    for a,b,num,near in qs:
        if not near:
            continue
        p,k=places[a],places[b]
        marks=[j for j in big if p-200<=j<=k+200]
        relations=[j for j in range(max(0,p-200),min(len(ts),k+201)) if CHANGE.search(ts[j])]
        yield row("letters",p,k,marks,relations)
    if not big:
        return
    for p,v in enumerate(ts):
        if CARDINAL.fullmatch(v):
            k=p
        elif p+1<len(ts) and CARDINAL.fullmatch(v+ts[p+1]):
            k=p+1
        else:
            continue
        marks=[j for j in big if p-200<=j<=k+200]
        if marks:
            relations=[j for j in range(max(0,p-200),min(len(ts),k+201)) if CHANGE.search(ts[j])]
            if relations:
                yield row("other",p,k,marks,relations)


def compare(records):
    for (i,(k,a)),(j,(h,b)) in combinations(records.items(),2):
        if min(len(set(a)),len(set(b)),len(set(a)&set(b)))<14:
            continue
        m=equal(a,b)
        yield [i,j,k,h,len(m),total(m),joined(m),int(len(m)==14 and total(m)==1000),repair(m)]


def run(base,dest):
    dest.mkdir(exist_ok=True,parents=True)
    available=[]
    matches=[]
    counts=Counter()
    opportunities=Counter()
    covered=Counter()
    sets={}
    for pin,fam,pp in inclusion.readings(base):
        panel=pin[:2]
        for seg in parts(tokenize(pp,digits=True),True):
            for row in cues(seg):
                matches.append([pin,fam,*row])
        if fam=="BB00011":
            continue
        opportunities[panel]+=1
        for seg in parts(tokenize(pp),True):
            for mode,w,rows in shapes(seg):
                size=len(rows)
                counts[panel,mode,size]+=1
                if 26<=size<=30:
                    seq=nouns(rows)
                    ident=f"{pin}-{mode}-{item(rows[0])}"
                    available.append([ident,pin,fam,mode,w,len(rows),len(set(seq)),item(rows[0]),item(rows[-1]),
                                      joined(item(t) for t in rows),joined(seq)])
                    if size==28:
                        covered[panel,mode]+=1
                        assert ident not in sets
                        sets[ident]=(fam,seq)
    save(dest,"same-extents.csv","id pin family mode separator length distinct start end places words",available)
    save(dest,"same-screen.csv","panel records mode length runs",
         [[k,opportunities[k],mode,n,counts[k,mode,n]] for k in ("BB","BH")
          for mode in ("adjacent","alternating","fixed")
          for n in sorted({*range(26,31),*(n for x,y,n in counts if (k,mode)==(x,y))})])
    save(dest,"same-cues.csv","pin family type start end number preceding possible_compound adjacent_1000 nearby_relations",matches)
    pairs=list(compare(sets))
    save(dest,"same-candidates.csv","id1 id2 family1 family2 matches total positions exact flips",pairs)
    print("Eligible 28-term lists",covered,"pairs before criteria",comb(len(sets),2),"after",len(pairs))
    print("Contexts",Counter(r[2] for r in matches),"letters with marker",sum(r[2]=="letters" and bool(r[-2]) for r in matches))


def check():
    examples=[(1,"نورك و علمك و نفعك"+" … "+"حمدك عند مجدك عند عزتك و حبك فخرك عند رحمتك عند حلمك")]
    a,b=list(parts(tokenize(examples),True))
    assert [len(x) for m,w,x in shapes(a,3)]==[3]
    assert any((m,w,len(x))==("fixed","عند",3) for m,w,x in shapes(b,3))
    x=list(tokenize([(1,"من الحروف ثمانية و عشرين حرفا وعددها الف")],digits=True))
    assert len(list(cues(x)))==1 and list(cues(x))[0][6]=="1.8=الف"
    d=list(tokenize([(1,"سبعة احرف بدل اولها بالالف")],digits=True))
    assert len(list(cues(d)))==1


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("collection",type=Path,nargs="?")
    cli.add_argument("dest",type=Path,nargs="?")
    args=cli.parse_args()
    check()
    if args.collection:
        run(args.collection,args.dest)
