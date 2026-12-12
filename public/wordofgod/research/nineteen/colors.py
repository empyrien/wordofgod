"""Two prospective initial-letter tests on works previously missed by double.py."""
from prayers import records, normalize, paragraphs, Path, sys, save
from counts import ABC

COLORS={"BB00227":"red","BB00181":"green","BB00212":"yellow","BB00254":"white"}


def attribute(w):
    if len(w)<4:return "-"
    if w[3] in {"من","في"}:
        return w[4][0] if len(w)>4 else "-"
    if w[3].startswith("ب"):return w[3][1:2] or "-"
    return w[3][0]


def result(s):
    missing=[j+1 for j,c in enumerate(ABC) if s[j:j+1]!=c]
    return dict(stream=s,correct=len(ABC)-len(missing),miss=missing)


def score(ps):
    words=[p.split() for p in ps]
    start=next((i for i,w in enumerate(words) if w[:3]==["اللهم","اني","اسئلك"]),len(ps))
    rows=words[start:start+28]
    fields={}
    for n in [*range(1,9),*range(-8,0)]:
        for c in [1,2]:
            s="".join((w[n-1 if n>0 else n][c-1:c] or "-") if len(w)>=abs(n) else "-" for w in rows)
            fields[f"{n},{c}"]=result(s)
    primary=result("".join(map(attribute,rows)))
    return dict(first=start+1 if rows else None,lengths=list(map(len,rows)),primary=primary,
                passed=len(rows)==28 and primary["correct"]>=26,fields=fields)


def study(folder):
    out={"alphabet":ABC}
    for pin,color in COLORS.items():
        _,_,raw=next(records(folder,pin))
        ps=[normalize(p) for p in paragraphs(raw)]
        r=score(ps)
        out[color]=dict(id=pin,**r)
        print(color,r["first"],r["primary"],r["passed"])
        print([(s,d["correct"]) for s,d in r["fields"].items() if d["correct"]>=10])
    return out


if __name__=="__main__":
    save("colors.json",study(Path(sys.argv[1])))
