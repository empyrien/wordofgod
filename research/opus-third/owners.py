"""An independent check on word ownership and both sides of a splice.

Every sentence of length four from eight symbols, at all paragraph
breaks. The neighbours of words are determined before creating the
corpus. Coordinates, not just printed forms, must agree. No archive input.
"""
from collections import Counter
from itertools import product
import study

ACTUAL = {"A":"بيت", "B":"نور", "W":"و", "H":"ء", "F":"ؤ", "Z":"…",
          "E":"انتهى", "O":"..."}
ANCHOR = set("AB")
STOP = {"E":"closing word","O":"omission","Z":"omission"}


def build(spec, cuts):
    chunks=[[]]
    loc=[]
    absent=[]
    for i,w in enumerate(spec):
        if i and cuts[i-1]:
            chunks.append([])
        here=chunks[-1]
        here.append(w)
        loc.append((len(chunks),sum(1 for u in here if u not in "ZO")))
    src=[(j," ".join(ACTUAL[x] for x in words)) for j,words in enumerate(chunks,1)]
    kept=[i for i,v in enumerate(spec) if v in ANCHOR]
    assigned={j:[j] for j in kept}
    for i,s in enumerate(spec):
        if s not in "WHF":
            continue
        # A hamza belongs to the nearest prior word if nothing
        # intervenes other than additional hamzas. Everything else
        # is a prefix of the next word, unless a stop comes first.
        left=next((j for j in range(i-1,-1,-1) if spec[j]!="H"),-1)
        if s=="H" and left in assigned:
            assigned[left].append(i)
            continue
        right=next((j for j in range(i+1,len(spec)) if spec[j] not in "WHF"),-1)
        if right in assigned:
            assigned[right].append(i)
        else:
            absent.append(i)
    units={j:sorted(v) for j,v in assigned.items()}
    return src,loc,units,absent


def test():
    counts=Counter()
    rows=[]
    refs=[]
    for spec in product(ACTUAL,repeat=4):
        for cuts in product((False,True),repeat=3):
            paras,loc,units,absent=build(spec,cuts)
            name=f"BH{len(rows):05d}"
            rows.append((name,name,paras))
            refs.append((spec,loc,units,absent))
    corpus=study.Corpus(rows)
    for r,(spec,loc,units,absent) in enumerate(refs):
        def expected(indices):
            return [(*loc[i],ACTUAL[spec[i]]) for i in indices]
        def actual(vals):
            return [(p,i,x.written) for p,i,x in vals]
        first,last=corpus.starts[r:r+2]
        lookup=dict(zip(units,(i for i in range(first,last) if corpus.ids[i])))
        assert len(lookup)==len(units)==sum(bool(corpus.ids[i]) for i in range(first,last))
        counts["records"]+=1
        leftovers=[row for t in range(first-1,last-1) for row in corpus.gap(t)
                   if row[-1].flags.endswith("u")]
        assert expected(absent)==actual(leftovers)
        counts["unattached"]+=len(leftovers)
        for a,i in lookup.items():
            for b,j in lookup.items():
                if j<i:
                    continue
                if any(s in STOP for s in spec[a:b]):
                    try:
                        corpus.written(i,j)
                    except ValueError:
                        counts["rejected"]+=1
                    else:
                        raise AssertionError("read across a break")
                else:
                    assert actual(corpus.written(i,j))==expected(range(units[a][0],units[b][-1]+1))
                    counts["spans"]+=1
            for d in (-1,1):
                ix=units[a][0]-1 if d<0 else units[a][-1]+1
                crossed=[]
                end="start of text" if d<0 else "end of text"
                while 0<=ix<len(spec):
                    if spec[ix] in STOP:
                        end=STOP[spec[ix]]
                        break
                    crossed.append(ix)
                    if ix in lookup:
                        end=None
                        break
                    ix+=d
                evidence,stop=corpus.beside(i,d==1)
                assert (stop,actual(evidence))==(end,expected(sorted(crossed)))
                counts["neighbours"]+=1
    print(dict(counts))


if __name__=="__main__":
    test()
