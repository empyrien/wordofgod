"""Mechanical checks of the visible lists in paragraphs 192, 197 and 198.

The matches below are of standardized nouns, never of pronouns or supplied
synonyms. The alternative grouping is a hand comparison. No separate words
discovered in a missing manuscript are proposed. See waw-continuation.md.
"""
from collections import Counter
from itertools import permutations
from pathlib import Path
import argparse

from alphabet import get_text,titles,two,normalize,txt
from waw import joined


def continuation(raw):
    # An exact adjacent doubling after discounting the preposition
    # and conjunctions. The numbering in the first paragraph is known.
    out=[]
    for j,i,k,phrase,attr in titles(raw[197]):
        word,word2=phrase.split()[:2]
        stem=word if j==1 else word[1:]
        out.append([j,197,i,k,phrase,stem,word2,"nineteen",int(stem==word2)])
    t=normalize(raw[198]).split()
    # Show *all* second-person phrases through the end, even after failure.
    bounds=[0,4,8,15,19,23,27,31,35,40,44,54,59,64,69]
    first=[1,5,13,17,21,25,29,33,37,42,51,56,61,66]
    assert len(t)==bounds[-1] and len(first)==len(bounds)-1
    for j,(i,k,u) in enumerate(zip(bounds,bounds[1:],first),20):
        words=t[i:k]
        assert words[-1].endswith("ك") and len(words)>2
        if j<=21:
            name=t[u-1][1:]
            assert t[u-1][0]=="ب"
            kind="bi"
        else:
            name=t[u-1]
            kind="min" if j<=29 else "fi"
        out.append([j,198,i+1,k," ".join(words),name,t[u],kind,int(name==t[u])])
    assert [z[0] for z in out if not z[-1]]==[5,26,27,28,29,30,31,32,33]
    after=[z[5] for z in out[21:25]]
    pred="ظهورات تجليات علامات دلالات".split()
    alternatives=Counter(sum(a==b for a,b in zip(after,p)) for p in permutations(pred))
    print("Forecast",pred,"read",after,"agreements in any order",alternatives)
    return out


def assignments(names):
    # Three prespecified orders. Keep a possible odd tail in its own position.
    yield "forward",names
    yield "reverse",names[::-1]
    yield "exchange",[names[i^1] if (i^1)<len(names) else w for i,w in enumerate(names)]


def common(a,b):
    return sum((Counter(a)&Counter(b)).values())


def monotone(a,b):
    row=[0]*(1+len(b))
    for x in a:
        n=[0]
        for j,y in enumerate(b,1):
            n.append(row[j-1]+1 if x==y else max(n[-1],row[j]))
        row=n
    return row[-1]


def compare(forms,doubles):
    labels=("comparison","request","nineteen","through twenty-five")
    # In the comparisons, the k form is unambiguous for item 9 (عزتك).
    # As a check retain the shorter first-person عزّي in another set.
    # In the requests, the second-person plural at place 26 is fully
    # recorded whether or not the option in brackets is taken.
    for spell in ("first","editorial"):
        for side in ("possessor","other"):
            x=forms["comparison",spell,"noun_right" if side=="possessor" else "noun_left"]
            y=forms["request",spell,"noun_left" if side=="possessor" else "noun_right"]
            z=[row[5] for row in doubles[:25]]
            for profile in ("literal","related"):
                near={"منن":"من","مليك":"ملك","انوار":"نور","عز":"عزة","سازجيات":"ساذجيات"}
                def names(s):
                    return [near.get(v,v) if profile=="related" else v for v in s]
                panels=dict(zip(labels,map(names,(x,y,z[:19],z))))
                for i,label in enumerate(labels[:2]):
                    a=panels[label]
                    for target in labels[i+1:]:
                        b=panels[target]
                        only_a=" ".join((Counter(a)-Counter(b)).elements())
                        only_b=" ".join((Counter(b)-Counter(a)).elements())
                        for order,c in assignments(b):
                            which=[j+1 for j,(v,w) in enumerate(zip(a,c)) if v==w]
                            yield [spell,side,profile,label,target,order,len(a),len(c),
                                   common(a,c),monotone(a,c),len(which),joined(which),only_a,only_b]



def equality(forms,out):
    # Compare written forms in their syntactic roles, leaving the
    # attached conjunction off exactly when it coordinates requests.
    rows=[]
    for spell in ("first","editorial"):
        a,b=forms["comparison",spell,"left"],forms["comparison",spell,"right"]
        c,d=forms["request",spell,"left_no_conj"],forms["request",spell,"right"]
        raw=forms["request",spell,"left"]
        for i,(x,y,z,w) in enumerate(zip(a,b,c,d),1):
            rows.append([spell,i,x,w,int(x==w),y,z,int(y==z),int(y==raw[i-1])])
        lengths=Counter((x==w,y==z) for x,y,z,w in zip(a,b,c,d))
        assert lengths=={(True,True):7,(False,True):7,(False,False):14}
    txt(rows,out,"waw-roles.csv","spelling slot first_subject request_object equal_subject compared_to petition equal_your equal_with_waw")


def check():
    cases={"forward":"abcd","reverse":"dcba","exchange":"badc"}
    assert {k:"".join(v) for k,v in assignments("abcd")}==cases
    assert "".join(dict(assignments("abc"))["exchange"])=="bac"
    assert monotone("abcd","badc")==2 and common("abcc","bcdd")==2
    assert common("aaaa","baaa")==3 and monotone("xyxy","yxy")==3


def report(base,out):
    raw=get_text(base)
    _,forms=two(raw[192])
    doubles=continuation(raw)
    out.mkdir(exist_ok=True,parents=True)
    txt(doubles,out,"waw-continuation.csv","slot paragraph first last words name next class exact")
    equality(forms,out)
    rows=list(compare(forms,doubles))
    txt(rows,out,"waw-alignment.csv",
        "spelling side profile a b order n1 n2 common longest_order exact positions only_in_a only_in_b")
    for row in rows:
        if row[0:2]==["first","possessor"] and row[3]=="comparison" and (row[4]=="request" or row[5]=="forward"):
            print(*row[2:11],row[-2],"/",row[-1])


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("collection",type=Path,nargs="?")
    ap.add_argument("dest",type=Path,nargs="?")
    args=ap.parse_args()
    check()
    if args.collection:
        report(args.collection,args.dest)
