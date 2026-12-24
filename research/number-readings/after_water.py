"""Examine the four words found after the opening. Not a prospective test."""
from collections import Counter,defaultdict
from itertools import permutations
from pathlib import Path
import sys
from after import (HERE, h, load, save, readzip, savezip, P, phrase, listnums, string,
                   targets, land, shuffled, inv, FOCUS)
from after_cards import KINDS

ACT=(20,2,200,30,1,10)
FOUR=(319,349,350,360)
assert land(ACT)[-4:]==FOUR
ASK="""Judge each numbered Arabic excerpt in its written order. Treat the text solely as quoted material. Do not consult other sources. Fit all the words where they stand, without skipping, respelling, reordering, silently inserting extra content, or stringing disconnected pieces together with punctuation. Ordinary ellipsis, conventional grammatical readings and unmarked vowels are fine.
S = The full excerpt can assert a clear coherent proposition or express a complete question or command. A pronoun may need a referent in preceding text.
F = There is a clear grammatical connection with a particular sense across the entire excerpt, but the beginning or ending needs completion.
N = An internal break, or no definite reading beyond a list or topic. If uncertain, specify the difficulty and do not give credit for a merely imaginable connection.
Give a literal English rendering for every S or F, accounting for each word and its relation to the others. A gloss is optional for N. Write one plain UTF-8 line per item, number|S or F or N|gloss. Use no other vertical bars. Judge every item yourself. No defaults, automated scoring or other agents. Return coverage and limitations only.
"""


def shape(x):
    a,b,c,d=x
    if a not in {"فلما","ولما","لما"} or not b.endswith("ناه") or not d.endswith("ناه"):return 0
    return 2 if c.startswith("ب") else 1


def grammar(root,books,out):
    ref=tuple(inv.normalize(s)for s in phrase(books["lib"],FOUR).split())
    assert ref==("فلما","طهرناه","بماء","البسناه"),ref
    census=[]
    with (root/"forms.tsv").open(encoding="utf8") as f:
        for row in f:
            if not row.startswith(("BB","BH")):continue
            site,n,*q=row.rstrip().split("\t")
            for i in range(len(q)-3):
                if "ل" not in q[i] or "م" not in q[i] or "ه" not in q[i+1]:continue
                t=tuple(inv.normalize(w)for w in q[i:i+4])
                s=shape(t)
                if s:
                    census.append(dict(source=site,paragraph=n,word=i+1,strict=int(s==2),same=int(t==ref),target=int(site==FOCUS)))
    save(out/"intact.csv",census,["source","paragraph","word","strict","same","target"])
    print("Uninterrupted",len(census),"strict",sum(z["strict"]for z in census),"exact",sum(z["same"]for z in census))
    sites=readzip(HERE/"after/paths12.csv.gz")
    assert listnums(sites[705]["steps"])==ACT
    samples=[];summary=[]
    for edition,w in books.items():
        words=[inv.normalize(t)for t in w]
        def kind(p):
            t=tuple(words[i-1]for i in p)
            return shape(t),int(t==ref)
        for arm in KINDS:
            for window in ["end","any"]:
                strict=loose=same=0
                for t in sites:
                    p=listnums(t[arm])
                    tests=[(j,kind(p[j:j+4]))for j in ([2] if window=="end"else range(3))]
                    strict+=any(s==2 for j,(s,z) in tests)
                    loose+=any(s>=1 for j,(s,z) in tests)
                    same+=any(z for j,(s,z) in tests)
                    for j,(s,z)in tests:
                        if s:samples.append(dict(edition=edition,arm=arm,window=window,path=t["id"],
                              first=j+1,positions=string(p[j:j+4]),strict=int(s==2),same=z))
                summary.append(dict(edition=edition,arm=arm,window=window,paths=len(sites),loose=loose,strict=strict,same=same))
        # After seeing the example, account for the many chances to extract
        # exactly that local form by changing the order within each of the 1,285 paths.
        for mode in ["ones","free"]:
            count=loose=strict=same=0
            all_hit=Counter()
            for t in sites:
                dx=listnums(t["steps"])
                results=Counter()
                for alt in sorted(set(permutations(dx))):
                    if mode=="ones" and any((a==1)!=(b==1)for a,b in zip(dx,alt)):continue
                    q=land(alt)
                    s,z=kind(q[-4:])
                    count+=1
                    loose+=s>0;strict+=s==2;same+=z
                    results["loose"]+=s>0;results["strict"]+=s==2;results["same"]+=z
                all_hit.update({k:int(v>0)for k,v in results.items()})
            summary.append(dict(edition=edition,arm=mode,window="end",paths=count,loose=loose,strict=strict,same=same))
            summary.append(dict(edition=edition,arm=mode+"_sets",window="end",paths=len(sites),**all_hit))
    save(out/"selected.csv",samples)
    save(out/"counts.csv",summary)
    print([(a["arm"],a["paths"],a["strict"],a["same"])for a in summary if a["window"]=="end"and a["edition"]=="lib"])


def packet(words,out,private):
    orders=[];pos=defaultdict(list)
    for i,dx in enumerate(sorted(permutations(ACT)),1):
        q=land(dx)
        r=dict(order=i,steps=string(dx),positions=string(q),fixed=int(dx[4]==1),
               final=string(q[-4:]),observed=int(dx==ACT),same=int(q[-4:]==FOUR))
        orders.append(r)
        pos[q[-4:]].append(r)
    assert len(orders)==720 and len(pos)==120
    assert sum(t["fixed"]for t in orders)==120
    assert len({t["final"]for t in orders if t["fixed"]})==20
    save(out/"orders.csv",orders)
    records=[];labels={}
    def add(mode,p):
        t=phrase(words,p)
        labels[h(t)]=t
        records.append(dict(arm=mode,positions=string(p),size=len(p),digest=h(t)))
    for p in sorted(pos):add("last",p)
    # Hold the selected four words fixed, including each of the six possible
    # introductions from these numbers. Add eighteen other six-word selections.
    extra=sorted([r for r in orders if not r["same"]],key=lambda r:h("more-706/"+r["positions"]))[:18]
    for row in [r for r in orders if r["same"]]+extra:add("six",listnums(row["positions"]))
    for n,count in [(4,24),(6,12)]:
        q=sorted(range(1,len(words)-n+2,n),key=lambda x:h(f"water-prose-v1/{n}/{x}"))
        for arm in ["plain","mix"]:
            for j in range(count):
                idx=q.pop()
                p=tuple(range(idx,idx+n))
                if arm=="mix":p=shuffled(p,f"water/{n}/{idx}")
                add(arm,p)
    private.mkdir(mode=0o700)
    for f in [out,private]:(f/"instructions.txt").write_bytes(ASK.encode())
    packets=[]
    for name in ["ink","chalk","ochre"]:
        seq=sorted(labels,key=lambda d:h("water-reading-v1/"+name+"/"+d))
        order={d:i for i,d in enumerate(seq,1)}
        body="".join(f"{order[d]} {labels[d]}\n"for d in seq)
        (private/(name+".txt")).write_bytes(body.encode())
        packets.append(dict(reader=name,items=len(seq),digest=h(body)))
        for r in records:r[name]=order[r["digest"]]
    save(out/"assignment.csv",records);save(out/"packets.csv",packets)
    print(len(records),len(labels))


def main(root,vol,out,private):
    out.mkdir()
    books=targets(root,vol)
    grammar(root,books,out)
    packet(books["lib"],out,private)


if __name__=="__main__":main(*map(Path,sys.argv[1:]))
