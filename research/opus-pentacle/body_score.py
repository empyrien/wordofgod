"""Score the withheld reading decisions only after the two alignments are fixed.
See body-turns.md. The indicated strokes are uncertain. All counts are conditional.
"""
from collections import Counter
from pathlib import Path
import csv, json, sys
from bisect import bisect_left

from body_pauses import SAMPLES, ROLES, GROUPS, bundle, sha, versions, words
from body_prayer import spell, steps, line, starts, summary

FIXED = [34,73,102,137]
SHIFT = [34,73,103,137]
NAMES = ("pi","brl")
STRONG = ("strong", "pause")


def parse(raw,key):
    decision = {}
    problems=[]
    seen=set()
    for s in raw.strip().splitlines():
        row = s.strip().split()
        if len(row)>=2 and row[0].lower()=="recognized":
            decision["recognized"]=row[1].lower().strip(".,:")
        elif len(row)>=3 and row[0] in ("I","II") and row[1] in ("strong","weak"):
            label = next(t for t in ("control","prayer") if key[t]["mark"]==row[0])
            labs = key[label]["labels"]
            k = label+"_"+row[1]
            if k in seen:
                problems.append("repeated "+k)
            seen.add(k)
            marked=set(decision.get(k,[]))
            for x in row[2:]:
                if x=="-":
                    continue
                if x not in labs:
                    problems.append("unassigned "+k+" "+x)
                    continue
                j=labs.index(x)+1
                if j==len(labs):
                    problems.append("final "+k)
                    continue
                if j in marked:
                    problems.append("reused "+k+" "+x)
                marked.add(j)
            decision[k]=sorted(marked)
        else:
            problems.append("unparsed line")
    filled = len(seen)==4
    for k in ("prayer","control"):
        strong=set(decision.get(k+"_strong",[]))
        weak=set(decision.get(k+"_weak",[]))
        if strong & weak:
            problems.append("both "+k+" "+" ".join(map(str,sorted(strong & weak))))
        decision[k+"_pause"]=sorted(strong | weak)
    num = key["control"]["kind"]
    _,close,joins=SAMPLES[num]
    good=close in decision.get("control_strong",[])
    split=sorted(set(joins) & set(decision["control_pause"]))
    decision.update(control=num,split=split,correct=int(good),filled=int(filled),
                    problems=problems,usable=int(good and not split and filled))
    return decision


def panel(raw,p):
    lookup=json.loads((p/"speech.json").read_text())
    result = {}
    for i in range(16):
        g=GROUPS[i//8]
        k=NAMES[i//8]
        role="reader-"+ROLES[i%8]
        packet,m=bundle(i,(k,i%2),raw)
        m["prompt"]=sha(packet.encode())
        assert lookup[g][role]==m
        ans=json.loads((p/(g+".json")).read_text())[role]
        result.setdefault(k,{})[role]=parse(ans,m)
    return result


def totals(forms,size,only):
    counts=[Counter(),Counter()]
    for d in forms.values():
        if (not only or d["usable"]):
            for t,name in enumerate(STRONG):
                counts[t].update(d.get("prayer_"+name,[]))
    return [[x[j] for j in range(1,size)] for x in counts]


def arc(v,pts):
    counts=[v[j-1] for j in pts]
    ranges=list(zip([0]+pts,pts+[len(v)+1]))
    interior=[[i for i in range(a+1,b) if v[i-1]>=6] for a,b in ranges]
    return dict(positions=pts,votes=counts,score=sum(counts),matches=sum(c>=6 for c in counts),
                interiors=interior,strict=sum(c>=6 and not hits for c,hits in zip(counts,interior)))


def rotated(v,pts):
    scores = []
    n=len(v)
    for t in range(n):
        z = [v[(i+t-1)%n] for i in pts]
        scores.append((sum(z),sum(j>=6 for j in z)))
    ref=scores[0]
    return dict(trials=n,assumptions=arc(v,pts),
                at_least_total=sum(a>=ref[0] for a,b in scores),
                at_least_six=sum(b>=ref[1] for a,b in scores),best_total=max(a for a,b in scores))


def places(limit,seed):
    return sorted(sorted(range(1,limit),key=lambda i:sha(f"{seed}/{i}".encode()))[:4])


def physical(seq,ends,cut):
    length=[line(k)[-1] for k in range(5)]
    units=[sum(length[:k])/sum(length) for k in range(1,5)]
    letters=[len("".join(seq[:k])) for k in range(len(seq)+1)]
    close=lambda s:min(range(1,len(letters)),key=lambda i:abs(letters[i]-s))
    count=[round(len(seq)*v) for v in units]
    text=[close(letters[-1]*v) for v in units]
    exact=[35,70,105,140]
    table={}
    for k,locs in (("thirty_five",exact),("proportional_words",count),("proportional_letters",text)):
        table[k]=dict(cuts=locs,exact=[int(b==c) for b,c in zip(cut,locs)],
                      preceding_pair=[int(seq[b-2:b]==seq[c-2:c]) for b,c in zip(cut,locs)],
                      next_pair=[int(seq[b:b+2]==seq[c:c+2]) for b,c in zip(cut,locs)],
                      distance=sum(abs(b-c) for b,c in zip(cut,locs)),
                      letters_missed=sum(abs(letters[b]-letters[c]) for b,c in zip(cut,locs)))
    return dict(joined=cut,written=[ends[b-1] for b in cut],
                spans=[b-a for a,b in zip([0]+cut,cut+[len(seq)])],
                letters=[letters[b]-letters[a] for a,b in zip([0]+cut,cut+[len(seq)])],
                predicted=table)

def conduct(root, path):
    raw=versions(root)
    loc=Path(__file__).parent/"body-readings"
    assert json.loads((loc/"versions.json").read_text())==json.loads(json.dumps(summary(raw)))
    readers=panel(raw,loc)
    profiles={}
    with (path/"body-intervals.csv").open("x",encoding="utf8",newline="") as fp:
        write=csv.writer(fp,lineterminator="\n").writerow
        write("version calibrated threshold heading spelling earlier eligible target_met votes cue gaps".split())
        for ik,k in enumerate(NAMES):
            seq=words(raw[k])
            joined,ends=spell(seq)
            pro=profiles[k]={}
            pro["qualify"] = sum(r["usable"] for r in readers[k].values())
            pro["recognized"] = dict(Counter(r.get("recognized","unset") for r in readers[k].values()))
            fixed=[i+ik*2 for i in FIXED]
            shift=[i+ik*2 for i in SHIFT]
            pro["calibration"]=[]
            for i,(_,n,cuts) in enumerate(SAMPLES):
                r=[a for a in readers[k].values() if a["control"]==i]
                pro["calibration"].append(dict(assigned=len(r),correct=sum(a["correct"] for a in r),
                    unbroken={str(c):sum(c not in a["control_pause"] for a in r) for c in cuts}))
            pro["widths"]={t:physical(joined,ends,v) for t,v in (("first",fixed),("alternate",shift))}
            p={n:z["written"] for n,z in pro["widths"].items()}
            p.update({seed:places(len(seq),seed) for seed in ("papyrus","garden")})
            for only,name in enumerate(("all","qualified")):
                pro[name]={}
                for tag,votes in zip(STRONG,totals(readers[k],len(seq),only)):
                    pro[name][tag]=dict(counts=votes,comparisons={lab:rotated(votes,y) for lab,y in p.items()})
                    for hd,nb in (("with",0),("without",len(words(raw[k][:1])))):
                        coins=seq[nb:]
                        att,linked=spell(coins)
                        for typ,ss,anchors in (("written",coins,list(range(1,len(coins)+1))),("joined",att,linked)):
                            for r in range(11):
                                pts=steps(len(ss),r)
                                gaps=[anchors[j-1]+nb for j in pts]
                                marks=[votes[t-1] for t in gaps]
                                write([k,only,tag,hd,typ,r,len(gaps),sum(x>=6 for x in marks),
                                       sum(marks),sum(starts(ss,j) for j in pts)," ".join(map(str,gaps))])
    with (path/"body-votes.json").open("x",encoding="utf8") as f:
        json.dump(dict(answers=readers,summary=profiles),f,ensure_ascii=False,sort_keys=True,indent=1)
        f.write("\n")


def check():
    v=[0,8,0,7,6]
    assert rotated(v,[2,4])["at_least_total"]==1
    assert arc(v,[2,4])["strict"]==2
    assert arc(v,[4,5])["strict"]==1
    assert all(len(places(21,x))==4 for x in ("papyrus","garden"))
    assert steps(209,0)==list(range(11,209,11))
    print("Synthetic turn checks passed")


if __name__=="__main__":
    check()
    if len(sys.argv)>1:
        conduct(*map(Path,sys.argv[1:]))
