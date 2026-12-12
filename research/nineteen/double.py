"""Two copies of a sequence, scored without a dictionary or a guessed reading."""
from prayers import Path, sys, records, paragraphs, normalize, save
from comparisons import comparison_files
from itertools import combinations, groupby
from collections import Counter

SLOTS=[(w,c) for w in (1,2,3,4,5,-5,-4,-3,-2,-1) for c in (1,2)]
PRIMARY=((5,1),(-2,2))


def index(slot,row):
    w,_=slot
    return w-1 if w>0 else len(row)+w


def collect(ps,r,pin):
    numbered=enumerate((s.split() for s in ps),1)
    for eligible,group in groupby(numbered,key=lambda pair:len(pair[1])>=7):
        if not eligible:continue
        sequence=list(group)
        n=len(sequence)
        if n<19:continue
        first=sequence[0][0]
        rows=[w for _,w in sequence]
        r["windows"]+=n-18
        # Use an empty string for a missing character. It never earns credit.
        chars={slot:[w[index(slot,w)][slot[1]-1:slot[1]] for w in rows] for slot in SLOTS}
        for a,b in combinations(SLOTS,2):
            if a[0]==b[0]:continue
            primary=(a,b)==PRIMARY
            x,y=chars[a],chars[b]
            shared=[p if p and p==q else "" for p,q in zip(x,y)]
            same=[index(a,w)==index(b,w) for w in rows]
            if not primary and len(set(shared)-{""})<10:continue
            for i in range(n-18):
                j=i+19
                if any(same[i:j]):continue
                letters=shared[i:j]
                diversity=len(set(letters)-{""})
                if diversity<10:continue
                score=19-letters.count("")
                key="primary" if primary else "other"
                tally=r[key]
                tally["scores"][score]+=1
                tally["best"]=max(score,tally["best"] or 0)
                if score>=17:
                    identical=sum(w[index(a,w)]==w[index(b,w)] for w in rows[i:j])
                    streams=["".join(c or "-" for c in col[i:j]) for col in (x,y)]
                    tally["hits"].append(dict(id=pin,first=first+i,slots=[a,b],agreements=score,
                        diversity=diversity,identical=identical,streams=streams))


def empty():
    return dict(windows=0,**{k:dict(scores=Counter(),hits=[],best=None) for k in ("primary","other")})


def study(folder,external):
    data={k:empty() for k in ("BB00227","BB","BH","comparison")}
    for pin,_,raw in records(folder):
        collect([normalize(p) for p in paragraphs(raw)],data[pin if pin=="BB00227" else pin[:2]],pin)
    for pin,ps in comparison_files(external):
        collect(ps,data["comparison"],pin)
    for k,g in data.items():
        print(k,g["windows"],[(g[s]["best"],len(g[s]["hits"])) for s in ("primary","other")])
    assert {h["first"] for h in data["BB00227"]["primary"]["hits"]} >= set(range(3,13))
    return data


if __name__=="__main__":
    save("double.json",study(Path(sys.argv[1]),Path(sys.argv[2])))
