"""Give the remaining paths the same comparison and recheck selected joins."""
from bisect import bisect_left
from collections import Counter
from itertools import accumulate
from pathlib import Path
import sys
from after import HERE, h, save, savezip, load, readzip, listnums, string, inv, phrase, shuffled
from first_cards import pack
from land_read import reorder, catalogue, samples

RESERVE=("pinecone","salmon","starling","swan","finch","larch","acorn","sorrel","speck","stone")
NOTE = """
Give a precise explanation even for N. For a readable passage explain every internal transition, including any change in subject, pronouns, connectives, omitted copulas or Persian ezāfe. Identify the most strained link. A meaningful open edge is fine. Keep the whole gloss on one line.
"""
ASK="""Read these excerpts as a scholar of literary Arabic and Persian. They are selections of words from public historical texts. Each may be connected writing, a fragment with open edges, or disconnected. Judge each on its own as printed, without supplying new material, moving, skipping or changing words. Classify each as clear (Y), one uncertain internal link (U), or broken (N). Explain the grammar in English, including the first uncertain or broken link. Give a short literal English rendering of every word for Y or U. Natural punctuation, vocalization, Persian ezafe and genuine ellipsis are allowed. A plausible theme alone is insufficient. Use only the quoted material without tools. Return each number with its own judgment and explanation, in the order shown.
"""


def cases(books,r,hit,more,kind):
    n = int(r["n"])
    p = listnums(hit["pi"])[:n+more]
    t = listnums(hit["steps"])[:n+more]
    assert len(p)==len(t)==n+more
    b = books[r["code"]]
    method = r["method"]
    v,other,counts = reorder(b,method,t,n,more)
    scramble = p[:n]+shuffled(p[n:],f"landing-v1/{r['path']}")
    if more==int(r["more"]) and r["rival"]:
        assert listnums(r["rival"])==other and listnums(r["mix"])==scramble
    # One row per order. Preserve the old path id and separate the lengths.
    for a,positions,dx in (("actual",p,t), ("rival",other,v), ("mix",scramble,())):
        yield dict(code=r["code"],path=r["path"],seed=r["seed"],n=n,method=method,
                   more=more,arm=a,positions=string(positions),site=hit["site"],
                   steps=string(dx),panel=kind)


def printed(books,r,hit):
    """For a repeated landing retain every word, including multiple copies."""
    book=books[r["code"]]
    n=int(r["n"])
    steps=listnums(hit["steps"])[:n+18]
    if len(steps)<n+18 or min(steps)<=0:
        return
    ix=[]
    for b in book.b[r["method"]]:
        a=tuple(bisect_left(b,k)+1 for k in accumulate(steps))
        if a[-1]>len(b):
            return
        ix.append(a)
    if inv.normalize(phrase(book.w[0],ix[0]))!=inv.normalize(phrase(book.w[1],ix[1])):
        return
    assert len(set(ix[0]))<len(ix[0])
    return dict(code=r["code"],path=r["path"],seed=r["seed"],n=n,method=r["method"],
                more=18,arm="repeated",positions=string(ix[0]),site=hit["site"],steps=string(steps),
                panel="diagnostic")


def extras(rows,books,tag,limit):
    counts=Counter((r["code"],r["n"],r["more"]) for r in rows if r["arm"]in ("actual","repeated"))
    for (code,n,m),k in sorted(counts.items()):
        for a in samples(books[code],code,n,m,max(1,(k+limit-1)//limit),tag):
            rows.append(dict(**a,site="",steps="",panel="comparison"))


def ask(rows,books,output,private):
    output.mkdir()
    private.mkdir(mode=0o700)
    (output/"instructions.txt").write_text(ASK)
    chosen=[r for r in rows if str(r["path"]) in ("433","986") and r["more"]>=12 and r["arm"] in ("actual","rival","repeated")]
    chosen += [r for r in rows if r["n"]==5 and r["code"]in ("ar2","fa1")
               and r["more"]==12 and r["arm"]=="plain"]
    key=[]
    for language,name in (("ar","arches"),("fa","garden")):
        lines=[]
        subset = [r for r in chosen if r["code"].startswith(language)]
        def text(r):
            return phrase(books[r["code"]].w[0],listnums(r["positions"]))
        for j,r in enumerate(sorted(subset,key=lambda r:h("grammar37/"+text(r))),1):
            lines.append(str(j)+" "+text(r))
            key.append(dict(reader=name,item=j,path=r["path"],length=r["n"]+r["more"],
                            arm=r["arm"],digest=h(text(r))))
        prompt=ASK+"\n"+"\n".join(lines)+"\n"
        (private/(name+".txt")).write_text(prompt)
    save(output/"key.csv",key)
    save(output/"packets.csv",[dict(reader=k,items=sum(r["reader"]==k for r in key),
          digest=h((private/(k+".txt")).read_text())) for k in ("arches","garden")])

def make(raw,volume,out,private):
    books=catalogue(raw,volume)
    words={c:b.w[0] for c,b in books.items()}
    paths=readzip(HERE/"land-reading/paths.csv.gz")
    origins={r["site"]:r for r in readzip(HERE/"land-lookup/sites.csv.gz")}
    flagged={a["path"] for a in load(HERE/"land-review/paired.csv")
             if a["more"]=="12" and a["code"]!="known" and
             any("N" not in a[k] or "Y" in a[k] for k in ("actual","mix","rival"))}
    assert flagged=={"55","433","986","1029","1063"}
    left=[]
    check=[]
    for r in paths:
        if r["code"]=="known" or r["more"]!="12":
            continue
        hit=origins[r["first"]]
        if r["review"]=="0":
            left.extend(cases(books,r,hit,12,"remaining"))
        elif r["path"] in flagged:
            assert r["sites"]=="1"
            for m in (6,12,18):
                if int(hit["stable"])>=m:
                    check.extend(cases(books,r,hit,m,"recheck"))
                elif m==18 and hit["stop"]=="repeat":
                    other=printed(books,r,hit)
                    if other:check.append(other)
    assert len(left)==226*3
    extras(left,books,"left",12)
    extras(check,books,"joined",2)
    for name,data,names in (("left",left,RESERVE),("next",check,("iris","opal","ebony"))):
        target=out/("land-"+name)
        hidden=private/name
        pack(raw,data,len(names) if name=="next" else 2,names,target,hidden,"land-final/"+name,True,words)
        if name=="next":
            # These extra directions are part of the reader assignment.
            for d in (target,hidden):
                q=d/"instructions.txt"
                q.write_text(q.read_text()+NOTE)
    ask(check,books,out/"land-opus",private/"consult")


if __name__=="__main__":
    make(*map(Path,sys.argv[1:]))
