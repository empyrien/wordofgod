"""Compare the three visitations, preserving misses and the literal split."""
from read import Path,sys,json,records,normalize,paragraphs,Counter,defaultdict
from itertools import combinations

folder=Path(__file__).resolve().parent
ORDER=json.loads((folder.parent/"nineteen/affirmation.json").read_text())["BB00127"]["strict"]["stream"]
PINS=["BH01570","BB00166","BB00185"]
assert ORDER=="ابتثجحخدذرزسشصضطظعغفقكلمنوهي"


def literal(p):
    return [s.strip() for s in " ".join(p).split("ثم عليك يا ")]


def align(text):
    h,a,b=[text[k] for k in PINS]
    H=literal(h[1:])
    # Editorial alignment, made after the literal split. See visits.md.
    A=[s.split(" "+t+" ")[0] for s,t in zip(a[2:8],"بجوهر بمجرد بنور ببهاء بكافور بساذج".split())]
    continuation=" ".join(a[8:29]).split(" بابي ")
    assert len(continuation)==23
    A+=continuation[:21]+[continuation[22].split(" اشهد الله ")[0]]
    b_parts=" ".join(b[1:]).split(" بابي ")
    assert len(b_parts)==32
    B=b_parts[:27]+[b_parts[28]]
    # Strip the response before the next unit. Do not repair irregular rhyme words.
    A=[s.removeprefix("و ما في علم ربي ").removeprefix("و ما في صفحه علم ربي ") for s in A]
    B=[s.removeprefix("انت ").removeprefix("ومن في علم محبوبي ").removeprefix("ومن في علم ربي ") for s in B]
    B[0]=B[0][B[0].index("عليك يا "):]
    for rows in (H,A,B):
        assert len(rows)==len(ORDER)
        for j,s in enumerate(rows):
            rows[j]=s.removeprefix("ثم ").removeprefix("عليك يا ").split()
    return dict(zip(PINS,[H,A,B]))


def pairs(w):
    return {a+" "+b for a,b in zip(w,w[1:]) if len(a)>=2 and len(b)>=2}


def compare(a,b):
    r=[]
    for c,x,y in zip(ORDER,a,b):
        r.append(dict(letter=c,end=x[-1],other=y[-1],terminal=x[-1]==y[-1],
                      anywhere=x[-1] in y,terminal_pair=" ".join(x[-2:]) in pairs(y),
                      pairs=sorted(pairs(x)&pairs(y)),
                      exact_rhymes=list(dict.fromkeys(w for w in x if len(w)>=3 and w.endswith(c) and w in y))))
    return r


def audit(stream,groups,bigrams):
    # Search every span of 50, including shorter records and final partial windows.
    lookup={t:c for c,words in groups.items() for t in words}
    freq=Counter()
    counts=defaultdict(Counter)
    examples=defaultdict(list)
    n=0
    for pin,w in stream:
        n+=1
        freq.update(pairs(w)&bigrams)
        positions=defaultdict(list)
        for j,t in enumerate(w):
            if t in lookup:positions[lookup[t]].append((j,t))
        for c,v in positions.items():
            left=0
            best=0
            active=Counter()
            for end,t in v:
                active[t]+=1
                while end-v[left][0]>=50:
                    prev=v[left][1]
                    active[prev]-=1
                    if not active[prev]:del active[prev]
                    left+=1
                if len(active)>best:
                    best=len(active)
                    loc=v[left][0]+1
            counts[c][best]+=1
            if best>=4:examples[c].append([pin,loc,best])
    return dict(record_count=n,pair_document_counts=freq,
                groups={c:dict(target=words,histogram=counts[c],four_or_more=examples[c]) for c,words in groups.items()})


def run(f):
    data={k:[normalize(p) for p in paragraphs(raw)] for k,_,raw in records(f) if k in PINS}
    split={k:dict(literal=[s.split()[-1] for s in literal(ps)],
                  before_response=[s.split()[-1] for s in " ".join(ps).split(" بابي ")[:-1]]) for k,ps in data.items()}
    aligned=align(data)
    result={a+"-"+b:compare(aligned[a],aligned[b]) for a,b in combinations(PINS,2)}
    bigrams={s for v in result.values() for r in v for s in r["pairs"]}
    groups={c:list(dict.fromkeys(t for t in row if t.endswith(c) and len(t)>=3))
            for c,row in zip(ORDER,aligned[PINS[0]])}
    stream=((k,normalize(" ".join(paragraphs(raw))).split()) for k,_,raw in records(f))
    census=audit(stream,groups,bigrams)
    w=" ".join(data[PINS[0]]).split()
    start=w.index("الطلاق")+1
    end=next(i for i in range(start,len(w)) if w[i:i+5]=="ثم عليك يا رافع العلو".split())
    return dict(order=ORDER,segmentation=split,comparisons=result,windows=census,
                between=dict(first=start+1,last=end,length=end-start))


if __name__=="__main__":
    out=run(Path(sys.argv[1]))
    for key,v in out["comparisons"].items():
        print(key,{k:[r["letter"] for r in v if r[k]] for k in ("terminal","anywhere","terminal_pair")})
        print([(r["letter"],r["pairs"]) for r in v if r["pairs"]])
    print(out["windows"]["pair_document_counts"])
    print(out["between"])
    for c,g in out["windows"]["groups"].items():
        if g["four_or_more"]:print(c,g["target"],len(g["four_or_more"]),g["four_or_more"][:4])
    f=Path(__file__).with_suffix(".json")
    buf=json.dumps(out,sort_keys=True,indent=2,ensure_ascii=False)+"\n"
    if "--create" in sys.argv:
        with f.open("x",encoding="utf8") as file:file.write(buf)
    else:assert f.read_text()==buf
