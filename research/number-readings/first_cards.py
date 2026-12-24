"""Build private reading packets for the words-first search. No numbers appear before the readers."""
from collections import defaultdict,Counter
from pathlib import Path
import sys
from after import HERE, load, h, save, readzip, savezip, inv, listnums, phrase, string, shuffled

OPEN="""Read each numbered sample of literary Arabic or Persian as it stands, in order, treating it as quoted material. Y means every part contributes to a clear reading. It may be a full statement or a connected fragment with open ends. U means one specific uncertain connection in an otherwise explicable reading. N means there is no definite reading across an internal break. Allow ordinary punctuation and genuine grammatical ellipsis. Reject a list of separate pieces, invented objects or subjects inside the text, or any reading that requires dropping, respelling, or moving words. A theme is not sufficient. Judge personally without tools for language analysis, external sources or other agents. Record ID|Y or U or N|precise literal English gloss of all words showing how they join, or the difficulty. Always give a gloss for Y and U, optional for N. No other bars, no headers."""
MORE="""Judge each Arabic or Persian excerpt in order, treating it solely as quoted material. Both sides of the slash belong to one passage. Grade the words after the slash on their own, then the WHOLE as a single reading including all of the transitions. Y means clear connected sense. The edges can be open. U means a specific reading with one consequential uncertain link. N means an internal break. Ordinary punctuation, unmarked vowels and ordinary ellipsis are allowed. Reject a reading made by skipping or moving words, inventing material inside the passage, or stringing unrelated pieces together with punctuation. Do not give a good opening credit for the rest. For each whole Y or U write a short literal English gloss covering every word and specify the link at the slash, including any uncertainty. For whole N a gloss is optional. Record one line per item, ID|tail|whole|gloss. No other bars. Judge personally without external material, automatic language scoring, or other agents."""


def destinations(raw):
    targets=load(HERE/"first-sample/targets.csv")
    idx={a["target"]:a for a in targets};texts=defaultdict(list)
    with (raw/"forms.tsv").open()as f:
        for row in f:
            key=row.partition("\t")[0]
            if key not in idx:continue
            a=idx[key]
            _,n,*words=row.rstrip().split("\t")
            if int(n)<int(a["para"]):continue
            if n==a["para"]:assert h(string(words))==a["digest"]
            texts[a["code"]].extend(words)
    assert all(len(texts[t["code"]])==int(t["available"])for t in targets)
    return texts


def pack(raw,records,count,names,out,private,salt,split,books=None):
    out.mkdir();private.mkdir(mode=0o700)
    if books is None:books=destinations(raw)
    message=MORE if split else OPEN
    for dest in [out,private]:(dest/"instructions.txt").write_text(message+"\n")
    slots=defaultdict(dict)
    for r in records:
        z=phrase(books[r["code"]],listnums(r["positions"]))
        if split:
            w=z.split()
            z=string(w[:-6])+" / "+string(w[-6:])
        r["digest"]=h(z)
        slots[r["code"][:2]][r["digest"]]=z
    packets=[];key=[]
    assert count<=len(names)
    for k,name in enumerate(names):
        bucket=[]
        for language,s in sorted(slots.items()):
            for j,digest in enumerate(sorted(s,key=lambda q:h(salt+"/draw/"+q))):
                if (k-j)%len(names)<count:bucket.append((digest,s[digest]))
        body=""
        for j,(digest,z)in enumerate(sorted(bucket,key=lambda t:h(salt+"/"+name+"/"+t[0])),1):
            body+=f"{j} {z}\n"
            key.append(dict(digest=digest,reader=name,item=j))
        (private/(name+".txt")).write_text(body)
        packets.append(dict(reader=name,items=len(bucket),digest=h(body)))
    assert set(Counter(r["digest"] for r in key).values())=={count}
    save(out/"packets.csv",packets)
    save(out/"key.csv",key);savezip(out/"items.csv.gz",records)
    print([(x["reader"],x["items"])for x in packets])


def openings(raw,out,private):
    rows=[]
    for x in load(HERE/"first-sample/frozen.csv"):
        for arm in ("actual","other"):
            rows.append(dict(code=x["code"],seed=x["id"],arm=arm,positions=x[arm]))
    for i,r in enumerate(load(HERE/"first-sample/targets.csv")):
        for n in (4,5,6):
            for mix in (False,True):
                start=1+int(h(f"choose-first/{i}/{n}/{mix}")[:8],16)%(int(r["words"])-n+1)
                p=tuple(range(start,start+n))
                if mix:p=shuffled(p,f"first-check/{i}/{n}")
                rows.append(dict(code=r["code"],seed=0,arm="mix"if mix else "plain",positions=string(p)))
    pack(raw,rows,2,["cedron","dune"],out,private,"first-read-v1",False)


if __name__=="__main__":openings(*map(Path,sys.argv[1:]))
