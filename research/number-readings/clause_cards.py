"""No external services. Prepare masked texts outside version control."""
from pathlib import Path
from collections import Counter,defaultdict
from itertools import accumulate,permutations,chain
from positions import HERE,h,load,save
from rehearsal import ROLES
from reverse import listnums,string
import sys

P=(30,60,65,66,96,97)
BATCHES="poppy cherry sequoia hornbeam fennel oat juniper orchid sassafras".split()
GIVE="""Read the four independent short Arabic samples as they stand. No files or other tools. Judge each on its own. Every internal word has to work where it is. Allow normal unmarked vowels, pauses and grammatical ellipsis, including an antecedent available in prior context. Do not add, skip, move or respell words. A topic in common alone is insufficient. Mark one of these statuses.
SENTENCE means all six words together can express a complete coherent proposition.
FRAGMENT means all six words together make sense but need a continuation or a missing beginning.
BROKEN means there is a break somewhere inside the six words.

{quote}

Return one line per sample, sorted by item number, in four fields separated by vertical bars. Item number | SENTENCE or FRAGMENT or BROKEN | very literal English rendering with uncertainty retained | strongest grammatical reason, including any uncertain references. On broken items translate only the readable pieces and identify the break. Record recognition if any. No general observations or other text."""


def getwords(root):
    with (root/"forms.tsv").open(encoding="utf8")as src:
        w=next(line.rstrip().split("\t")[2:]for line in src if line.startswith("BH00031\t16\t"))
    assert len(w)==318
    return w


def pools():
    steps=(30,30,5,1,30,1)
    z=sorted({tuple(accumulate(dx))for dx in permutations(steps)})
    seq=[(30,),(60,),(65,66),(96,97)]
    b=sorted(tuple(chain.from_iterable(r))for r in permutations(seq))
    assert len(z)==60 and len(b)==24 and set(z)&set(b)=={P}
    return z,b


def population(w):
    steps,blocks=pools()
    report=[];texts={}
    occupied=set(P)
    for arm,orders in (("steps",steps),("blocks",blocks),
                       ("plain",[tuple(range(i,i+6)) for i in sorted(range(1,len(w)-4),key=lambda i:h("six-read-plain-v1/"+str(i)))])):
        count=0
        for p in orders:
            phrase=string(w[i-1]for i in p)
            if arm=="plain":
                if occupied.intersection(p)or phrase in texts.values():continue
                occupied.update(p)
            label=h("clause-id-v1/"+phrase)[:12]
            assert texts.setdefault(label,phrase)==phrase
            count+=1
            report.append(dict(arm=arm,order=count,actual=int(p==P),label=label,positions=string(p),digest=h(phrase)))
            if arm=="plain"and count==14:break
    assert Counter(t["arm"] for t in report)=={"steps":60,"blocks":24,"plain":14}and len(texts)==96
    return report,texts


def packets(report,texts):
    blocks={t["label"]for t in report if t["arm"]=="blocks"}
    assert len(blocks)==24
    for rep in (1,2,3):
        def key(x):
            return h("six-packets-v1/"+str(rep)+"/"+x)
        others=sorted(set(texts)-blocks,key=key)
        for j,l in enumerate(sorted(blocks,key=key)):
            labels=sorted([l,*others[3*j:3*j+3]],key=lambda x:key("in/"+x))
            q="\n".join(str(i)+". "+texts[k]for i,k in enumerate(labels,1))
            yield dict(batch=BATCHES[3*(rep-1)+j//8],role="reader-"+ROLES[j%8],
                       rep=rep,labels=string(labels),hash=h(GIVE.format(quote=q)),q=q)


def main(root,out,private):
    report,texts=population(getwords(root))
    z=list(packets(report,texts))
    assert len(z)==72 and Counter(l for t in z for l in t["labels"].split())=={l:3 for l in texts}
    out.mkdir();private.mkdir()
    save(out/"arms.csv",report)
    save(out/"assignment.csv",[{k:v for k,v in t.items()if k!="q"}for t in z])
    save(private/"cards.csv",z)
    (out/"prompt.txt").write_text(GIVE+"\n",encoding="utf8")
    print(len(texts),"items",len(z),"packets")


if __name__=="__main__":main(*map(Path,sys.argv[1:]))
