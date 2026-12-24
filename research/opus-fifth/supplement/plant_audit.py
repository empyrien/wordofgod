"""Read-only check on planted word positions. An intact local trial is needed to re-create the host selection.
python3 -B plant_audit.py COLLECTION ORIGINAL_RUN NEW_OUTPUT
"""
from pathlib import Path
from collections import Counter
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import study as S
from fragments import read,put
from shorter import getorder,describe,longest


def audit(collection,trial,out):
    run=S.Z.Run(trial)
    run.verify("plant")
    run.verify("report")
    run._same_program("score")
    run.same_texts(S.X.Source(collection))
    data=S.Texts(S.X.Source(collection))
    shared=data.shared(S.REGISTERED)
    sets_=S.held_sets(run,data,S.REGISTERED,shared)
    answer,ss=S.P.plant_sets(data.study,data.runs,shared.windows,sets_["explained"][0])
    original=read(trial/"05-plant/index/hidden.csv")
    assert len(ss)==len(original)==60 and answer["back"]==47
    items=[];swapped=lambda x,y:(min(x,y),max(x,y))
    offsets=lambda ii:" ".join(str(data.offset(i)) for i in ii)
    orig_result=run.load("plant","index/result.json")["test 3"]
    for k,v in answer.items():
        assert orig_result[k]==v, k
    for i,(r,a) in enumerate(zip(ss,original),1):
        check=[data.pin(r["home"]),data.offset(r["start"]),offsets(r["places"])]
        for host,first,spots in r["sides"]:
            check.extend((data.pin(host),data.offset(first),offsets(spots)))
        assert list(a.values())==list(map(str,check+[r["words"],r["result"]]))
        put_in={(data.study.cut[pos],)+swapped(x,y) for pos,x,y in
                zip(r["places"],r["sides"][0][2],r["sides"][1][2])}
        assert len(put_in)==len(r["places"])
        seen=sorted(((w,)+swapped(x,y) for w,x,y in r["set"]["words"]),key=lambda t:t[1]) if r["set"] else []
        mask=[int(s in put_in)for s in seen]
        exact=sum(mask)
        assert exact<=r["words"]
        eligible=r["result"] in ("not in step","in step")
        results=dict(row=i,origin=a["record"],status=r["result"],eligible=int(eligible),
                     planted=len(put_in),reported=r["words"],exact_pairs=exact,
                     missing=len(put_in)-exact,not_planted=len(seen)-exact,
                     where="".join(map(str,mask)),first_pin=data.pin(data.texts.record(seen[0][1])) if seen else "",
                     first=offsets([u for w,u,v in seen]),second_pin=data.pin(data.texts.record(seen[0][2])) if seen else "",
                     second=offsets([v for w,u,v in seen]),original=int(r["back"]))
        if seen:
            p=getorder([x for w,x,y in seen],[y for w,x,y in seen])
            assert max(p)<=8
            stat=describe(p)
            roots=longest(p)
            recovered=[sum(mask[j]for j in z)for z in roots]
            minback,maxback=min(recovered),max(recovered)
        else:
            stat={k:""for k in describe([1,2,3,4,5])}
            minback=maxback=0
        forward=bool(eligible and stat["one_drop"] and stat["five"])
        results.update(**stat,min_back=minback,max_back=maxback,relaxed=int(forward),
                       possible=int(forward and maxback>=5),certain=int(forward and minback>=5),
                       unique_five=int(forward and minback>=5 and stat["packet"]))
        items.append(results)
    out.mkdir()
    put(out,"recovery",items)
    keys="original relaxed possible certain unique_five".split()
    for status in ["all",*sorted(set(r["status"]for r in items))]:
        part=[r for r in items if status=="all" or r["status"]==status]
        print(status,len(part),Counter((r["missing"],r["not_planted"])for r in part),
              {key:sum(r[key]for r in part)for key in keys})
    print("Verified all 60 original rows")


if __name__=="__main__":
    audit(*map(Path,sys.argv[1:]))
