"""Assess record dependence and verify the word-order comparison on planted data."""
from litany import HERE,Path,records,paragraphs,normalize,sys,Counter,json,forms,orders,streams,opportunities,scan,SOURCES
from joint import windows
from difflib import SequenceMatcher


def verify():
    tables=orders()
    trans=forms(tables)
    for label,items in tables.items():
        assert len(items)==19
        # A non-attribute word between successive nouns and one extra literal repetition.
        example=[" ثم ".join(list(items[:8])+[items[7]]+["المن" if t=="من" else t for t in items[8:]])]
        spans=list(streams(example,trans))
        assert tuple(w[0] for w in spans[0])==items
        assert label in list(opportunities({"BBTEST":spans},tables))[0]["forecasts"]
    # Check prefixed Arabic, detached and attached conjunctions, spelling and the nested boundary.
    sample="و بمشيتك و ارادتك وقدرك و قضائك و بدائك واذنك و اجلك وكتابك و علمك و قدرتك"
    (n,j,part,before),=windows([sample])
    seq=[l for l,t,i in part]
    assert seq=="مشية ارادة قدر قضاء بداء اذن اجل كتاب علم قدرة".split()
    assert [l for l,t,i in next(windows([sample.replace("وقدرك","وقدرتك")]))[2]]!=seq
    assert [l for l,t,i in next(windows([sample.replace("اذنك","اذنك دوما")]))[2]]!=seq


def blocks(a,b):
    d=SequenceMatcher(None,a,b,autojunk=False)
    matches=d.get_matching_blocks()
    return dict(length=[len(a),len(b)],ratio=d.ratio(),aligned=sum(r.size for r in matches),
                longest=max(r.size for r in matches),
                blocks=[[r.a+1,r.b+1,r.size] for r in matches if r.size])


def tokens(ps):
    return " ".join(ps).split()


def audit(f):
    verify()
    candidates={r["pin"] for r in json.loads((HERE/"forecasts.json").read_text())}
    originals={}
    titles={}
    overlaps=[]
    quotes=[]
    for k,m,raw in records(f):
        if k.startswith("BH"):
            for i,p in enumerate(paragraphs(raw),1):
                s=normalize(p)
                if "من بهائك بابهاه" in s:quotes.append([k,i])
            continue
        if k not in candidates|SOURCES and not m["Title"].startswith("Du'a'-i-Salavat-i-"):continue
        originals[k]=[normalize(p) for p in paragraphs(raw)]
        titles[k]=m["Title"]
    # The two PI texts include the Qaim prayer as paragraph 6. Withhold that entire
    # paragraph to measure overlap outside the selected passage.
    a,b=[originals[k] for k in ["BB00257","BB00261"]]
    full=blocks(tokens(a),tokens(b))
    control=blocks(tokens(a[:5]+a[6:]),tokens(b[:5]+b[6:]))
    # A separate screening of shared language across all the sources in this investigation.
    grams={}
    for k,ps in originals.items():
        w=tokens(ps)
        grams[k]={tuple(w[i:i+7]) for i in range(len(w)-6)}
    for a in sorted(grams):
        for b in sorted(k for k in grams if k>a):
            n=len(grams[a]&grams[b])
            if n>=15 and n>=min(len(grams[a]),len(grams[b]))*.30:
                overlaps.append(dict(records=[a,b],counts=[len(grams[a]),len(grams[b])],shared=n))
    print(len(grams),len(overlaps),len(quotes))
    for o in [full,control]:print({k:v for k,v in o.items() if k!="blocks"})
    print(overlaps[:4])
    return dict(full=full,without_selected_paragraph=control,sources=titles,review_pairs=overlaps,quotation_locations=quotes)


if __name__=="__main__":
    out=HERE/"check.json"
    buf=json.dumps(audit(Path(sys.argv[1])),ensure_ascii=False,indent=2,sort_keys=True)+"\n"
    if "--create" in sys.argv:
        with out.open("x",encoding="utf8") as f:f.write(buf)
    else:assert out.read_text()==buf
