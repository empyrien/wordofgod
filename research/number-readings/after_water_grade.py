"""Recover masked votes and describe the full set of orders of the six advances."""
from pathlib import Path
import sys
from after import HERE, h, load, save, listnums, string
from after_water import FOUR, ACT, land


def main(out):
    out.mkdir()
    d=HERE/"after-water"
    orders=load(d/"orders.csv")
    print("Orders",len(orders))
    answers={};coverage=[]
    for p in load(d/"packets.csv"):
        k=p["reader"]
        body=(HERE/"after-water-answers"/(k+".psv")).read_text()
        a=[tuple(x.strip() for x in row.split("|"))for row in body.splitlines()]
        assert all(len(t)==3 and t[1]in ("N","S","F") and (t[1]=="N" or t[2])for t in a)
        assert [int(t[0])for t in a]==list(range(1,int(p["items"])+1))
        answers[k]={i:(y,g)for i,y,g in a}
        coverage.append(dict(reader=k,rows=len(a),request=p["digest"],answer=h(body)))
    rec=load(d/"assignment.csv")
    for k,v in answers.items():
        assert {r[k] for r in rec}==set(v)
        assert len({(r[k],r["digest"])for r in rec})==len(v)
    for a in rec:
        for k in answers:
            a[k+"_vote"],a[k+"_gloss"]=answers[k][a[k]]
        a["statement"]=sum(a[k+"_vote"]=="S"for k in answers)
        a["connected"]=sum(a[k+"_vote"]!="N"for k in answers)
        a["same_four"]=int(listnums(a["positions"])[-4:]==FOUR)
        a["original_six"]=int(listnums(a["positions"])==land(ACT))
    save(out/"votes.csv",rec)
    save(out/"coverage.csv",coverage)
    q={a["positions"]:a for a in rec if a["arm"]=="last"}
    assert set(q)=={o["final"]for o in orders} and len(q)==120
    ref=q[string(FOUR)]
    groups={}
    for lab,keep in (("all",orders),("fixed",[o for o in orders if o["fixed"]=="1"])):
        use=[q[o["final"]]for o in keep]
        groups[lab+"_orders"]=use
        groups[lab+"_positions"]=list({a["positions"]:a for a in use}.values())
        groups[lab+"_words"]=list({a["digest"]:a for a in use}.values())
    for same in (1,0):
        groups["six_same"if same else "six_other"]=[a for a in rec if a["arm"]=="six" and a["same_four"]==same]
    for mode in ("plain","mix"):
        for size in (4,6):
            groups[mode+str(size)]=[a for a in rec if a["arm"]==mode and int(a["size"])==size]
    rows=[]
    for lab,z in groups.items():
        for metric in ("statement","connected"):
            obs=ref[metric] if lab.startswith(("all_","fixed_"))else None
            vals=[x[metric] for x in z]
            t=dict(group=lab,criterion=metric,total=len(z),three=vals.count(3),two=vals.count(2),one=vals.count(1),
                   zero=vals.count(0),observed=obs if obs is not None else "",
                   at_least_observed=sum(x>=obs for x in vals)if obs is not None else "")
            rows.append(t)
            if "words"not in lab and "orders"not in lab:print(*t.values())
    save(out/"summary.csv",rows)
    print("Original",[(x["positions"],x["statement"],x["connected"])for x in rec if x["same_four"]])


if __name__=="__main__":main(Path(sys.argv[1]))
