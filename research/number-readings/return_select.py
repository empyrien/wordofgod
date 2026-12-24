"""Fresh proposals bounded by the next occurrence of the opening word."""
from collections import defaultdict, Counter
from hashlib import sha256
from pathlib import Path
import json
import sys
from after import HERE, h, load, save, listnums, inv, string, phrase, readzip
from land_scan import Book

SOURCE="BH00012"
WORD="فاعلم"
LABELS=("cypress","willow","spruce")
REQUEST="""Make new, connected clauses or fragments of literary Arabic by deletion alone. Each of the three short passages is quoted material. Work without tools or other sources. Select in each passage up to six different readings of exactly five words. Start with word 1, keep the original order, and make at least two separate omissions between selected words. The openings and endings may be incomplete. Do not force a quota. Avoid lists of unrelated words, unexplained transitions, adding internal material, changing spellings or altering the words. Give a precise literal English gloss of every selection.
Output one line per reading in three fields separated by vertical bars: the passage letter, the five numbers separated by spaces, and the English gloss. No other text, headings or vertical bars.
"""


def find(raw):
    meta=json.loads((HERE/"prepared.json").read_text())
    for f in ("forms.tsv","records.csv"):
        assert sha256((raw/f).read_bytes()).hexdigest()==meta["sha256"][f]
    main={a["pin"] for a in load(raw/"records.csv") if a["pin"]==a["family"]}
    values=listnums(readzip(HERE/"land-lookup/sites.csv.gz")[2123]["steps"])[:17]
    assert values==(4,10,4,5,6,30,20,50,600,6,4,600,6,4,4,200,40)
    records=defaultdict(list)
    for line in (raw/"forms.tsv").open(encoding="utf8"):
        if not line.startswith("BH"):continue
        pin,n,*w=line.rstrip().split("\t")
        if pin in main:records[pin].append((int(n),w))
    for k in sorted(records):
        a=records[k]
        for i,(n,w) in enumerate(a):
            if not w or inv.normalize(w[0])!=WORD:continue
            words=[word for _,p in a[i:] for word in p]
            code=f"{k}-{n}"
            book=Book(dict(target=k,code=code),words,words)
            b=book.v[0]
            close=1+b.index(WORD,1) if WORD in b[1:] else 0
            end=book.b["letter"][0][close-1] if close else 0
            z,q,t,why=book.read("letter",values)
            fit=close>=21 and end<=3000
            row=dict(code=code,pin=k,paragraph=n,available=len(b),words=len(w),next=close,
                     final_letter=end,eligible=int(fit),prior=int(k in (SOURCE,"BH00031")),
                     source_book=int(k==SOURCE),transfer=string(z),through=t,
                     result="hit" if t==17 and close==z[-1] else why if t<17 else "miss",
                     first50=h(string(words[:50])),digest=h(string(words)))
            yield row,book


def groups(raw):
    return [(a,b) for a,b in find(raw) if a["eligible"] and not a["source_book"]]


def draw(raw,out,private):
    out.mkdir()
    private.mkdir(mode=0o700)
    data=list(find(raw))
    save(out/"starts.csv",[r for r,b in data])
    eligible=sorted([(r,b) for r,b in data if r["eligible"] and not r["source_book"]],
                    key=lambda u:h("return-draw/"+u[0]["code"]))
    assert len(eligible)==9
    rows=[]
    (out/"instructions.txt").write_text(REQUEST)
    for i,name in enumerate(LABELS):
        buf=REQUEST
        subset=[]
        for tag,(r,b) in zip("ABC",eligible[i::3]):
            assert r["words"]>=12
            buf+="\n"+tag+"\n"+"".join(f"{j} {w}\n" for j,w in enumerate(b.w[0][:12],1))
            subset.append(dict(writer=name,tag=tag,code=r["code"]))
        for r in subset:
            r["request"]=h(buf)
        rows.extend(subset)
        (private/(name+".txt")).write_text(buf)
    save(out/"writers.csv",rows)
    print(len(data),len(eligible))


def freeze(raw,out):
    meta=load(out/"writers.csv")
    books={r["code"]:b for r,b in groups(raw)}
    replies={r["writer"]:r for r in load(out/"checks.csv")}
    yes=[];no=[];seen=set()
    counts=Counter()
    for k in LABELS:
        keys={r["tag"]:r["code"] for r in meta if r["writer"]==k}
        a=replies[k]
        assert all(r["request"]==a["request"] for r in meta if r["writer"]==k)
        if not a["answer"]:continue
        text=(out/(k+".psv")).read_text()
        assert h(text)==a["answer"]
        for i,line in enumerate(text.splitlines(),1):
            if not line.strip():continue
            reason=""
            try:
                label,num,gloss=[v.strip() for v in line.split("|")]
                c=keys[label]
                p=listnums(num)
                if len(p)!=5 or not gloss:reason="fields"
                elif p[0]!=1 or p[-1]>12 or any(y<=x for x,y in zip(p,p[1:])):reason="order"
                elif sum(y>x+1 for x,y in zip(p,p[1:]))<2:reason="gaps"
                elif (c,p) in seen or counts[c]>=6:reason="repeat or quota"
            except (KeyError,ValueError):
                reason="format"
            if reason:
                no.append(dict(writer=k,line=i,reason=reason))
                continue
            counts[c]+=1
            seen.add((c,p))
            yes.append(dict(seed=len(yes)+1,code=c,n=5,positions=string(p),gloss=gloss,
                       digest=h(phrase(books[c].w[0],p)),writer=k,line=i))
    save(out/"frozen.csv",yes,["seed","code","n","positions","gloss","digest","writer","line"])
    save(out/"excluded.csv",no,["writer","line","reason"])
    print(counts,len(yes),len(no))


if __name__=="__main__":
    {"draw":draw,"freeze":freeze}[sys.argv[1]](*map(Path,sys.argv[2:]))
