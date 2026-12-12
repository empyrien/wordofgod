"""Score the two locked comparisons, plus a labeled exploratory source census."""
from litany import HERE,Path,records,paragraphs,normalize,sys,Counter,json,re

NOUN="ارادتك قدرتك قضائك بدائك اذنك اجلك كتابك علمك".split()
ADJ="اسرعها اقدره اعدله اقربه ارفعه الطفه احسنه انفذه".split()
CAL="علمك قدرتك قولك مسائلك شرفك سلطانك ملكك علائك".split()
PREFIXES={"من","ومن"}
ANCHORS={"مشيتك","بمشيتك"}
VAR=[{"ارادتك"},{"قدرتك","قدرك"},{"قضائك","قضاءك","قضاك"},{"بدائك","بداءك","بداك"},
     {"اذنك"},{"اجلك"},{"كتابك"},{"علمك"}]


def attrs(ps):
    w=[(i+1,t) for i,p in enumerate(ps) for t in p]
    for j,(_,t) in enumerate(w[:-2]):
        if t not in PREFIXES:continue
        a=j+1+(w[j+1][1]=="كل")
        if a+1<len(w) and w[a][1].endswith("ك"):
            yield dict(token=w[a][1],next=w[a+1][1],paragraph=w[a][0],position=a+1)


def infer(seq):
    idx=next((j for j,x in enumerate(seq) if x["token"] in ANCHORS),None)
    tail=[] if idx is None else seq[idx+1:idx+9]
    def count(target,label):
        return sum(q==w[label] for q,w in zip(target,tail))
    return dict(anchor=seq[idx] if idx is not None else None,observed=tail,noun=count(NOUN,"token"),
                adj=count(ADJ,"next"),calendar=count(CAL,"token"),
                pairs=sum(n==w["token"] and a==w["next"] for n,a,w in zip(NOUN,ADJ,tail)))


def fit(folder):
    data=json.loads((HERE/"litany.json").read_text())
    forecasts=json.loads((HERE/"forecasts.json").read_text())
    lookup={q["pin"]:q for q in forecasts}
    calendar=data["orders"]["Calendar, primary"]
    res={}
    for z in data["tails"]:
        pin=z["pin"]
        issue=lookup[pin]
        (label,target),=issue["forecasts"].items()
        act=z["next_words"]
        n=len(target)
        competing=calendar[19-n:]
        res[pin]=dict(n=n,attribute=sum(a==b[0] for a,b in zip(target,act)),
                      standard=sum(a==b[0] for a,b in zip(competing,act)),
                      definite=sum("ال"+a==b[1] for a,b in zip(target,act)),
                      calendar=label.startswith("Calendar"))
    tests={}
    census=[]
    counts=Counter()
    for k,m,raw in records(folder):
        ps=[normalize(s).split() for s in paragraphs(raw)]
        seq=list(attrs(ps))
        own=m["Title"].startswith("Du'a'-i-Salavat-i-") and k.startswith("BB")
        if own:
            tests[k]=dict(title=m["Title"],**infer(seq))
        counts[k[:2]+"_records"]+=1
        for i,x in enumerate(seq):
            if x["token"] not in ANCHORS:continue
            counts[k[:2]+"_anchors"]+=1
            # Require that all eight addressed nouns be consecutive in the
            # extracted list and that each be within eight words of its predecessor.
            matched=[]
            prev=x["position"]
            for y,alts in zip(seq[i+1:i+9],VAR):
                if y["token"] not in alts or y["position"]-prev>8:break
                matched.append(y)
                prev=y["position"]
            counts[k[:2]+"_length_"+str(len(matched))]+=1
            if len(matched)>=2:census.append(dict(pin=k,cycle=own,anchor=x,matched=matched))
    assert len(tests)==14
    for cal in [False,True]:
        g=[r for r in res.values() if r["calendar"]==cal]
        print(cal,len(g),sum(v["n"]>0 for v in g),sum(v["n"]==v["attribute"] and v["n"]>0 for v in g),
              {key:sum(v[key] for v in g) for key in ("n","attribute","standard","definite")})
    print({k:v for k,v in res.items() if not v["calendar"]})
    for k,v in sorted(tests.items()):
        print(k,v["noun"],v["adj"],v["pairs"],v["calendar"]," ".join(row["token"] for row in v["observed"]))
    print(counts)
    return dict(continuations=res,cycle=tests,counts=counts,matches=census)


if __name__=="__main__":
    dest=HERE/"splice.json"
    s=json.dumps(fit(Path(sys.argv[1])),sort_keys=True,ensure_ascii=False,indent=2)+"\n"
    if "--create" in sys.argv:
        with dest.open("x",encoding="utf8") as f:f.write(s)
    else:assert dest.read_text()==s
