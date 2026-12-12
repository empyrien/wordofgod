"""A fixed width is both the number of occurrences and words per occurrence."""
from collections import defaultdict, Counter
from pathlib import Path
import sys
from prayers import records, normalize, paragraphs, save, abjad
from comparisons import comparison_files


def find(w, paragraph):
    n=len(w)
    if n<25:
        return
    pos=defaultdict(list)
    for j,triple in enumerate(zip(w,w[1:],w[2:])):
        pos[triple].append(j)
    for places in pos.values():
        k=len(places)
        if k<5 or (paragraph and k>40):
            continue
        gaps=[b-a for a,b in zip(places,places[1:])]
        widths=[k] if paragraph else [d for d,c in Counter(gaps).items() if 5<=d<=min(40,k) and c>=d-2]
        for d in widths:
            for i in range(k-d+1):
                run=gaps[i:i+d-1]
                if places[i+d-1]+d>n or min(run)<d or run.count(d)<d-2:
                    continue
                start=places[i:i+d]
                rows=[w[j:j+d] for j in start]
                distinct=[len(set(col)) for col in zip(*rows)]
                if distinct.count(1)*2<d or distinct.count(d)<2:
                    continue
                yield dict(width=d,paragraph=paragraph,first=start[0]+1,last=start[-1]+d,
                           fixed=distinct.count(1),vary=[j+1 for j,c in enumerate(distinct) if c==d],
                           gaps=run)


def panels(pin,ps):
    for i,p in enumerate(ps,1):
        for m in find(p.split(),i):
            yield dict(id=pin,**m)
    for m in find(" ".join(ps).split(),0):
        yield dict(id=pin,**m)


def local(ps):
    t=ps[5].split()
    starts=[i for i in range(len(t)) if t[i:i+3]==["و","انا","قد"]]
    rows=[t[j:j+19] for j in starts]
    assert len(rows)==19 and starts[-1]+19==len(t)
    bridge=t[starts[6]+19:starts[7]]
    assert len(bridge)==30
    cols=[len(set(c)) for c in zip(*rows)]
    pairs=[]
    for j,(i,r) in enumerate(zip(starts,rows),1):
        assert r.count("و")==4
        predicted="لن"+r[3][:-3]+"نك" if r[3].endswith("ناك") else None
        pairs.append(dict(n=j,first=i+1,last=i+19,past=r[3],future=r[12],prediction=predicted,
                          hit=r[12]==predicted,first_close=r[9],second_close=r[-1],response=r[15]))
    assert "ايتين علي عدد المقتدر" in ps[6]
    return dict(paragraph=6,words=len(t),columns=cols,bridge=[starts[6]+20,starts[7]],
                bridge_attached=len(bridge)-bridge.count("و"),short_pairs=pairs,
                name_value=abjad("المقتدر"),bare=abjad("مقتدر"),
                first_seven=sum(d["hit"] for d in pairs[:7]),last_twelve=sum(d["hit"] for d in pairs[7:]),
                past_letters=sum(len(d["past"]) for d in pairs),future_letters=sum(len(d["future"]) for d in pairs))


def scan(folder,external):
    counts=Counter()
    matches=[]
    for pin,meta,raw in records(folder):
        ps=list(map(normalize,paragraphs(raw)))
        if not any(ps):continue
        counts[pin[:2]]+=1
        if pin=="BB00116":example=local(ps)
        matches.extend(panels(pin,ps))
    for label,ps in comparison_files(external):
        matches.extend(panels(label,ps))
    return dict(works=counts,example=example,panels=matches)


if __name__=="__main__":
    r=scan(Path(sys.argv[1]),Path(sys.argv[2]))
    print(r["works"],r["example"]["columns"],r["example"]["first_seven"],r["example"]["last_twelve"])
    for mode in (True,False):
        hits=[x for x in r["panels"] if bool(x["paragraph"])==mode]
        print(mode,len(hits),Counter(x["width"] for x in hits))
        print([x for x in hits if x["width"]>=19][:4])
    save("square.json",r)
