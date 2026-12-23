"""Rank of an Arabic phrase versus its verse and sura. See center-verse-plan.md.

Tanzil Project (https://tanzil.net/) Simple Clean 1.1, verse rows verified by
orders.reference. No verse text is written to the tables.
"""
import argparse
from collections import Counter, defaultdict
from itertools import product
import json
from pathlib import Path
import random
import re

from fifty_five import EDITIONS, SPEC, body, legacy, sections, txt
from orders import keep_numbers, mark_list, reference

SEED, SHUFFLES = 20261223, 9999
SECTIONS = (6,16,18,19,37,55,58,67,78,79,84,92,94)
# Continuously tallied between headings, not corrections to the printed ranks.
DISTRIBUTION = {"IT07":(4,10,1,2,10,3,3,1,1,1,4,4,9),
                "ET05":(5,10,1,2,10,3,3,1,1,1,4,4,10)}
# The last numbered heading before the next ya. These are the only headings
# immediately adjacent to one of these phrases (including both early witnesses).
BREAKS = {"السابع","الثامن","الثمانون","الخامس","الثالث","يز","لح","ف","فه","صج","صه"}
COORDS = ("sura", "verse")
LOOK = ("begin", "include")
FORMS = ("surface", "detached")
NARROW = ("expanded","initial")


def ranges(name,work):
    if name in EDITIONS:
        raw = sections((work / "plates" / (name+".html")).read_text(encoding="utf8"), name)
        _, _, addresses = body(raw)
        for (section,slot), words in addresses.items():
            for a,b,_ in mark_list(words,True):
                yield section, f"{section}.{slot}.{a+1}", words, a,b
    else:
        words, loc = legacy(work,name)
        labels = [s for s,n in zip(SECTIONS,DISTRIBUTION[name]) for _ in range(n)]
        markers = list(mark_list(words,True))
        assert len(labels)==len(markers)
        for s,(a,b,_) in zip(labels,markers):
            left = max(i for i in range(a) if words[i] in ("يا","يامن"))
            end = next(i for i in range(b+1,len(words))
                       if words[i] in {"يا","يامن"} | BREAKS)
            assert b < end and end-left < 18
            yield s, loc[a], words[left:end], a-left,b-left


def wordings(words,a,b,form):
    assert b == a + 1 and words[b] in ("شيء","شئ")
    q = list(words)
    q[b] = "شيء"
    if form=="detached":
        q[a] = "كل"
    return q


def quran(file):
    table = defaultdict(list)
    for _,pin,sura,verses in reference(file):
        for v,t in verses:
            words=keep_numbers(t)
            for i,j,_ in mark_list(words,True):
                for form in FORMS:
                    q = wordings(words,i,j,form)
                    table[form, q[i]].append((int(sura), v, v==len(verses), q, i))
    return table


def score(words,a,b,form,direction,sets):
    """Extend a contiguous match either forward or in both directions from the marker."""
    seq = wordings(words,a,b,form)
    found=[]
    for s,v,last,other,i in sets[form,seq[a]]:
        left=0
        if direction=="include":
            while left < min(a,i) and seq[a-1-left] == other[i-1-left]:
                left+=1
        right=2
        while a+right < len(seq) and i+right < len(other) and seq[a+right]==other[i+right]:
            right+=1
        assert seq[a-left:a+right] == other[i-left:i+right]
        found.append((s,v,int(last),i+1-left,i+right,int(i+right==len(other)),left+right,left))
    return sorted(found)


def positions(name,work,verses):
    points, evidence, best_rows = [], [], []
    before=0
    for number,(section,loc,words,a,b) in enumerate(ranges(name,work),1):
        original=any(i==a for i,j,_ in mark_list(words,False))
        before+=original
        item={"section":section,"rank":number,"initial":before if original else None,"where":loc}
        for spelling,method in product(FORMS,LOOK):
            matches=score(words,a,b,spelling,method,verses)
            size=max((z[6] for z in matches),default=0)
            top=[z for z in matches if z[6]==size]
            item[spelling,method]=top
            entry=[name,number,before if original else "",section,loc,spelling,method]
            best_rows.append([*entry,size,len(set(z[0] for z in top)),len({z[:2] for z in top}),
                              sum(z[2] for z in top),sum(z[5] for z in top)])
            for row in matches:
                if row[6]>=3:
                    evidence.append([*entry,*row,int(row[6]==size)])
        points.append(item)
    return points, evidence, best_rows


def patterns(points, forms):
    """Encode a test as (original marker, target rank) pairs.

    Each marker contributes at most one success. A tie in the best verses
    counts if any of the tied verses qualifies. Report all ties.
    """
    n=sum(forms=="expanded" or bool(t["initial"]) for t in points)
    tests=[]
    for spelling,meth,minimum,where,reverse,last in product(FORMS,LOOK,(3,4,5),COORDS,(False,True),(False,True)):
        mapping=set()
        eligible=0
        for j,t in enumerate(points):
            if forms=="initial" and not t["initial"]:
                continue
            top=t[spelling,meth]
            if not top or top[0][6]<minimum:
                continue
            if any(not last or x[2] for x in top):
                eligible+=1
            for s,v,is_last,*rest in top:
                if last and not is_last:
                    continue
                target = s if where=="sura" else v
                if 1<=target<=n:
                    mapping.add((j,n+1-target if reverse else target))
        tests.append(((forms,spelling,meth,minimum,where,int(reverse),int(last)),eligible,tuple(sorted(mapping))))
    return tests


def ranks(points, method):
    ids=list(range(len(points)))
    if method=="rotation":
        for j in ids:
            yield ids[j:]+ids[:j]
    else:
        sections=defaultdict(list)
        for j,t in enumerate(points):
            sections[t["section"]].append(j)
        rng=random.Random(SEED)
        yield ids
        for rep in range(SHUFFLES):
            order=list(range(1,101))
            rng.shuffle(order)
            yield [j for s in order for j in sections.get(s,())]


def indices(points,arranged,forms):
    pos,rank = [0]*len(points),0
    for j in arranged:
        if forms=="expanded" or points[j]["initial"]:
            rank+=1
            pos[j]=rank
    return pos


def assess(points,method):
    """Include the actual ordering once and count all ties against it.

    The best-of-grid comparison uses the minimum upper-tail rank in a row,
    using the same permutations throughout. No choice among sources.
    """
    rules = sum((patterns(points,f) for f in NARROW),[])
    experiments={(spec[0],mapping) for spec,eligible,mapping in rules}
    totals={k:[] for k in experiments}
    for order in ranks(points,method):
        for f in NARROW:
            loc=indices(points,order,f)
            for k in experiments:
                if k[0]==f:
                    totals[k].append(sum(loc[j]==want for j,want in k[1]))
    size=len(next(iter(totals.values())))
    best=[size]*size
    tails={}
    for k,values in totals.items():
        dist=Counter(values)
        tail={x:sum(count for score,count in dist.items() if score>=x) for x in dist}
        tails[k]=(dist,tail[values[0]])
        best=[min(z,tail[y]) for z,y in zip(best,values)]
    report=[]
    for spec,eligible,mapping in rules:
        f=spec[0]
        observed=indices(points,list(range(len(points))),f)
        good=[points[j]["rank"] for j,want in mapping if observed[j]==want]
        dist,extreme=tails[f,mapping]
        assert len(good)==totals[f,mapping][0]
        report.append([method,*spec,eligible,len({j for j,target in mapping}),len(good),
                       " ".join(map(str,good)),extreme,size,sum(1 for t in best if t<=extreme),
                       " ".join(f"{x}/{dist[x]}" for x in sorted(dist))])
    return report


def trial():
    q="قد خلق كل شيء وهو".split()
    kp={"dummy":0,("surface","كل"):[(6,5,True,q,2)]}
    assert score(q,2,3,"surface","begin",kp)==[(6,5,1,3,5,1,3,0)]
    assert score(q,2,3,"surface","include",kp)==[(6,5,1,1,5,1,5,2)]
    assert indices([dict(initial=p) for p in [1,0,2]],[1,2,0],"initial")==[2,0,1]
    assert len(list(ranks([{},{}],"rotation")))==2


def main(work,out):
    trial()
    out.mkdir(exist_ok=True,parents=True)
    q=quran(work/"plates"/"qsimple.txt")
    data,stats,anchors=[],[],[]
    summary={"tanzil":{"markers":len(q["detached","كل"]),
                       "suras":len(set(z[0] for z in q["detached","كل"]))}}
    for name in (*EDITIONS,*SPEC):
        marks,matched,top=positions(name,work,q)
        data.extend(matched)
        anchors.extend(top)
        center=marks[len(marks)//2]
        info=summary[name]={"rank":center["rank"],"location":center["where"],
                           "best":center["surface","begin"],"section":center["section"]}
        for method in ("rotation","section"):
            rows=assess(marks,method)
            assert len(rows)==192
            best=min(r[12] for r in rows)
            which=[r for r in rows if r[12]==best]
            stats.extend([[name,*r] for r in rows])
            info[method]={"best_raw_tail_count":best,"comparisons_at_best":len(which),
                          "corrected_tail_count":which[0][14],"orders":which[0][13],
                          "center_rule":next(r[8:] for r in rows if r[1:8]==
                                              ["expanded","surface","begin",5,"sura",0,1])}
        info["sura_counts"]={}
        for minimum in (3,4,5):
            info["sura_counts"][minimum]=len({z[0] for m in marks for z in m["surface","begin"] if z[6]>=minimum})
    stem="text rank narrow section location spelling comparison"
    txt(anchors,out,"verse-locations.csv",stem+" longest top_suras top_verses last_verses verse_ends")
    txt(data,out,"verse-links.csv",stem+" sura verse final start end ends_verse size before is_best")
    txt(stats,out,"verse-tests.csv",
        "text permutations markers spelling comparison minimum coordinate reverse final eligible can_fit "
        "score successful_expanded_ranks tail out_of adjusted distribution")
    (out/"verse-summary.json").write_text(json.dumps(summary,indent=2,sort_keys=True)+"\n",encoding="utf8")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work",type=Path)
    parser.add_argument("out",type=Path)
    a=parser.parse_args()
    main(a.work,a.out)
