"""Recover masked decisions. Compare paths at matched lengths and both target editions."""
from pathlib import Path
from collections import Counter, defaultdict
import sys
from after import HERE, h, load, save, readzip, savezip, LIMITS, listnums, FOCUS, P
from after_cards import KINDS


def get(n):
    if n==15:
        d=HERE/"after-forms"
        paths=load(d/"paths.csv")
        key=load(d/"assignment.csv")
        packets=load(d/"packet.csv")
        for r in key:r.update(reader="teal",path=r.pop("site"))
    else:
        d=HERE/"after-cards"
        paths=readzip(HERE/f"after/paths{n}.csv.gz")
        key=readzip(d/f"assignment{n}.csv.gz")
        packets=load(d/f"packets{n}.csv")
    return paths,key,packets


def responses(packets,base):
    results={}
    coverage=[]
    for meta in packets:
        name=meta["reader"]
        body=(base/(name+".psv")).read_text(encoding="utf8")
        order=[]
        for line in body.splitlines():
            if not line.strip():continue
            row=line.split("|")
            assert len(row)==4,(name,row[0])
            i,t,w,g=[s.strip()for s in row]
            assert t in ("N","Y","U") and w in ("N","Y","U"),(name,i,t,w)
            assert w=="N" or g,(name,i)
            order.append(int(i))
            results[name,i]={"tail":t,"whole":w,"account":g}
        assert sorted(order)==list(range(1,int(meta["items"])+1)),name
        coverage.append(dict(reader=name,items=len(order),request=meta["digest"],answer=h(body)))
    return coverage,results


def count(cases,arm,read,source,edition,cut,reader):
    a=Counter(x[read]for x in cases)
    sd={x["digest"]:x[read] for x in cases}
    b=Counter(sd.values())
    return dict(source=source,edition=edition,cut=cut,arm=arm,reading=read,reader=reader,
                cases=len(cases),clear=a["Y"],uncertain=a["U"],broken=a["N"],
                distinct=len(sd),unique_clear=b["Y"],unique_uncertain=b["U"],unique_broken=b["N"])


def main(n,out,base):
    out.mkdir()
    paths,key,packets=get(n)
    coverage,results=responses(packets,base)
    assert set(results)=={(x["reader"],x["item"]) for x in key}
    for r in key:r.update(results[r["reader"],r["item"]])
    assert len({x["digest"] for x in key})==len(results)
    buckets=defaultdict(dict)
    for r in key:
        if r["arm"] in KINDS:
            buckets[r["edition"],r["path"]][r["arm"]]=r
    assert all(len(z)==3 for z in buckets.values()) and len(buckets)==2*len(paths)
    peers=[r["reader"]for r in packets]
    summary=[];pairs=[]
    for edition in ("lib","pi"):
        for cut in LIMITS:
            for source in (("all","BB","BH","one_paragraph","new_first_six") if n!=15
                           else ("all","BB","BH","paragraph_opening")):
                def eligible(x):
                    if int(x["last"])>cut:return False
                    if source=="BB":return int(x["bb"])>0
                    if source=="BH":return int(x["cases"])>int(x["bb"])
                    if source=="one_paragraph":return int(x["same_para"])>0
                    if source=="new_first_six":return x["previous"]=="0"
                    if source=="paragraph_opening":return int(x["start"])>0
                    return True
                ids=[x["id"]for x in paths if eligible(x)]
                z=[buckets[edition,i] for i in ids]
                for read in ("tail","whole"):
                    for arm in KINDS:
                        for who in (["all"]+peers if source=="all" else ["all"]):
                            cases=[t[arm]for t in z if who=="all" or t[arm]["reader"]==who]
                            summary.append(count(cases,arm,read,source,edition,cut,who))
                    for arm in KINDS[1:]:
                        for threshold in ("Y","YU"):
                            c=Counter((v["actual"][read] in threshold,v[arm][read] in threshold) for v in z)
                            pairs.append(dict(source=source,edition=edition,cut=cut,reading=read,against=arm,
                                      accept=threshold,paths=len(z),both=c[True,True],actual_only=c[True,False],
                                      other_only=c[False,True],neither=c[False,False]))
    for arm in sorted({t["arm"]for t in key}-set(KINDS)):
        for edition in ("lib","pi"):
            for read in ("tail","whole"):
                for who in ["all"]+peers:
                    use=[t for t in key if t["arm"]==arm and t["edition"]==edition and (who=="all" or t["reader"]==who)]
                    if use:summary.append(count(use,arm,read,"checks",edition,"",who))
    save(out/"coverage.csv",coverage)
    savezip(out/"items.csv.gz",key)
    for name,rows in (("summary",summary),("paired",pairs)):
        save(out/(name+".csv"),rows)
    # Every flag in either edition and the actual control decisions.
    save(out/"review.csv",[r for r in key if (r["arm"]in KINDS and (r["whole"]!="N" or r["tail"]!="N")) or
                                        r["arm"]in ("extra","neighbor")],list(key[0]))
    for r in summary:
        if r["edition"]=="lib" and r["reader"]=="all" and r["source"] in ("all","checks") and r["reading"]=="whole":
            print(n,r["cut"],r["arm"],r["cases"],r["clear"],r["uncertain"],r["broken"])


if __name__=="__main__":
    main(int(sys.argv[1]),Path(sys.argv[2]),Path(sys.argv[3]) if len(sys.argv)>3 else HERE/"after-answers")
