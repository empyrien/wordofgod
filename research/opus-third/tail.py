"""Sensitivity only. See tail-plan.md. The primary corpus and tables stay unchanged."""
from pathlib import Path
import argparse
import re
import study as s


def truncate(paragraphs):
    rows=[]
    assert paragraphs[-1][0]==57
    for i,t in paragraphs:
        if i<54:
            rows.append((i,t))
        if i==54:
            a=list(re.finditer(r"و\s*ما\s*اضاء(?=\s+احد)",t))
            assert len(a)==1
            rows.append((i,t[:a[0].end()]))
    assert len(rows)==54 and rows[-1][1].endswith("اضاء")
    return rows


def smaller(c):
    def one(pin,f,body):
        return pin,f,truncate(body) if pin=="BB00045" else body
    result=s.Corpus(one(*entry) for entry in zip(c.pins,c.labels,c.texts))
    assert (result.pins,result.labels)==(c.pins,c.labels)
    i=c.pins.index("BB00045")
    assert [j for j in range(len(c.pins)) if result.words[j]!=c.words[j]]==[i]
    return result,{"before":c.words[i],"after":result.words[i],
                   "removed_written":c.words[i]-result.words[i],
                   "removed_matching":sum(map(bool,c.ids))-sum(map(bool,result.ids))}


def record_key(row):
    return row["kind"]+"/"+row["id"]


def run(collection,series,out):
    stamp=s.guard(series)
    source=series/"k7"
    primary=s.load_json(source/"full.json")
    initial=list(s.frozen_rows(source,"full"))
    saved={record_key(x):x for x in initial}
    assert len(saved)==len(initial)
    base=s.collection(collection)
    reduced,counts=smaller(base)
    del base
    out.mkdir(exist_ok=False)
    stamp["secondary"]="BB00045 through وما اضاء at 54 only, no restoration"
    post=s.save_build(out,"cut",reduced,s.Build(reduced,s.K,s.fragments_seen()),s.catalogue_languages(),stamp)
    compare={record_key(x):x for x in s.frozen_rows(out,"cut")}
    assert len(compare)==sum(v for k,v in post["joins"].items() if "," not in k)
    both=sorted(set(saved)&set(compare))
    changes={k:sorted(f for f in set(saved[k])|set(compare[k])
                      if saved[k].get(f)!=compare[k].get(f)) for k in both}
    delta={k:sorted(set(x)-set(y)) for k,x,y in (
        ("lost",saved,compare),("added",compare,saved))}
    def pathmap(place,name):
        return {x["passage"]:x for x in s.frozen_rows(place,name,"-passages")}
    before,after=pathmap(source,"full"),pathmap(out,"cut")
    def proof(row, lookup):
        if row["kind"] == "false":
            assert row["passage"] is None
            return ("fork", row["fork"])
        return ("path", lookup[row["passage"]])
    paths={k:proof(saved[k],before)==proof(compare[k],after) for k in both}
    summary=dict(counts,**delta,changed_fields=changes,same_passage_trace=paths,
                 primary_build=primary["build"],partial_build=post["build"],before_joins=primary["joins"],after_joins=post["joins"])
    s.save_json(out/"tail.json",summary)
    print(counts,{k:len(x) for k,x in delta.items()},sum(bool(x) for x in changes.values()))
    print("new rows and traces agree",sum(k.startswith("new/") and paths[k] and not changes[k] for k in both))


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("collection",type=Path)
    cli.add_argument("series",type=Path)
    cli.add_argument("out",type=Path)
    a=cli.parse_args()
    run(a.collection,a.series,a.out)
