"""Local equal-letter spans, with all start positions and a vocabulary control."""
from collections import Counter, defaultdict, deque
from pathlib import Path
import argparse
import json
import sys
import unicodedata
sys.dont_write_bytecode = True
from anagram import source, records, paragraphs, normalize, SNAPSHOT, abjad


def unmerged(p):
    # Keep base glyphs distinct. Match the project's treatment of tatwil, joiners and marks.
    keep=[]
    for c in unicodedata.normalize("NFKC", p):
        if c in "ـ\u200c\u200d" or unicodedata.category(c).startswith("M"):
            continue
        keep.append(c if c.isalpha() and "ARABIC" in unicodedata.name(c,"") else " ")
    return "".join(keep).split()


def scan(words, maps, tally):
    previous = defaultdict(list)
    recent = deque()
    for i in range(len(words)-2):
        while recent and recent[0][0]<i-50:
            _, old = recent.popleft()
            previous[old].pop(0)
            if not previous[old]:
                del previous[old]
        text = ""
        for j in range(i,len(words)):
            text += words[j]
            if len(text)>30:
                break
            if len(text)<15 or j-i<2:
                continue
            tally["spans"] += 1
            tally["length_15"] += len(text)==15
            signature = "".join(sorted(text))
            for a,b,left in previous[signature]:
                if not 0<=i-b<=20 or text==left:
                    continue
                tally["reordered"] += 1
                tally["reordered_15"] += len(text)==15
                if not set(words[a:b]).isdisjoint(words[i:j+1]):
                    continue
                fits = []
                if len(text)==15:
                    fits=[k+1 for k,m in enumerate(maps) if "".join(left[z] for z in m)==text]
                yield a,b,i,j+1,fits
            previous[signature].append((i,j+1,text))
            recent.append((i,signature))


def calibration(vocabulary, origin, first):
    pool=Counter(origin)
    compatible=[w for w in vocabulary if len(w)<=len(origin) and not (Counter(w)-pool)]
    same=[w for w in compatible if abjad(w)==abjad(first)]
    both=[w for w in same if len(w)==len(first)]
    assert abjad(first)==456
    return dict(types=len(vocabulary), fits=len(compatible), first_attested=first in vocabulary,
                length=sum(len(w)==len(first) for w in compatible), value=sorted(same),
                both=sorted(both), with_initial=sorted(w for w in both if w[0]==first[0]))


def study(folder):
    seed, maps=source(folder)
    x=normalize(seed["question"]).replace(" ","")
    y=normalize(seed["answer"]).split()
    planted=normalize(seed["question"]).split()+["فجاء","الجواب","بحروف","السوال","بعينه","من","الجفر"]+y
    assert any(len(fits)==96 for a,b,c,d,fits in scan(planted,maps,Counter()))
    stats=Counter()
    candidates=[]
    vocab={"BB":set(),"BH":set()}
    for pin,meta,raw in records(folder):
        if pin=="BB00506":
            continue
        author=pin[:2]
        paras=paragraphs(raw)
        if author=="BH" and paras:
            stats["records"]+=1
        for n,p in enumerate(paras,1):
            w=normalize(p).split()
            vocab[author].update(w)
            if author!="BH":
                continue
            stats["paragraphs"]+=1
            stats["tokens"]+=len(w)
            for a,b,c,d,fits in scan(w,maps,stats):
                u=unmerged(p)
                assert [normalize(s) for s in u]==w
                x0="".join(u[a:b])
                y0="".join(u[c:d])
                candidates.append(dict(pin=pin,paragraph=n,left=[a+1,b],right=[c+1,d],
                        n=len("".join(w[a:b])),glyph_match=sorted(x0)==sorted(y0),maps=fits))
    return dict(commit=SNAPSHOT["commit"],counts=stats, planted_maps=96,
                first_word={k:calibration(v,x,y[0]) for k,v in vocab.items()},
                candidates=sorted(candidates,key=lambda h:(h["pin"],h["paragraph"],h["left"],h["right"])))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("collection",type=Path)
    p.add_argument("out",type=Path)
    a=p.parse_args()
    a.out.write_text(json.dumps(study(a.collection),ensure_ascii=False,sort_keys=True,indent=2)+"\n",encoding="utf8")
