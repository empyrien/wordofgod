"""An independent check of the triple sample using displayed words, then first decisions using the CSVs.
python3 -B verify_offers.py origins COLLECTION trial REPORT.json
python3 -B verify_offers.py decisions trial REPORT.json
"""
import csv
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import permutations,combinations,product
from pathlib import Path
import sys

from check_context import direct,grams,inclusion,study
from case_sources import inventory
from order_check import load,put,encoded
from two_sources import lcs,letters


def hashof(obj):
    return sha256(obj).hexdigest()


def show(para):
    words=[]
    places=[]
    for no,line in para:
        index=0
        for i,chunk in enumerate(study.OMISSION.split(line)):
            if i:
                words.append(None)
                places.append(None)
            for token in chunk.split():
                for word in direct(token):
                    index+=1
                    words.append(word)
                    places.append([no,index])
    return words,places


def origins(collection,dest,out):
    folder=dest/"three"
    info=load(folder/"selection.json")
    cases=load(folder/"cases.json")
    cat=inventory.catalog(collection)
    excluded=set(info["excluded"])
    occurrence=Counter()
    origin={}
    middle=set()
    twelve=set()
    fams=set()
    authored=Counter()
    for code,row in cases.items():
        mid=tuple(row["middle"])
        assert mid not in middle
        assert hashof(("three-open-1/"+" ".join(mid)).encode())==code
        middle.add(mid)
        for branch in ("left","right"):
            for a,b in combinations(row[branch],2):
                u,v=map(letters,(a,b))
                assert 20*lcs(u,v)<7*(len(u)+len(v))
        for j,src in enumerate(row["sources"]):
            p=src["pin"]
            assert src["family"] not in excluded|fams and p not in origin
            fams.add(src["family"])
            assert row["language"]==cat[p]["Language"] and p[:2]==row["author"]
            origin[p]=(src,row["left"][j]+list(mid)+row["right"][j])
    # Independent dictionary of sevens present at least once in BB.
    # The corpus iterator need not start with BB. Index only the Báb, then all authors.
    bb={}
    units={}
    for p,f,para in inclusion.readings(collection,"BB"):
        if f in excluded:
            continue
        words,_=show(para)
        units[p]=words
        for k,g in enumerate(grams(words,7)):
            if None in g:
                continue
            prev=bb.get(g)
            if prev is None:
                bb[g]=((p,k),)
            elif 0<len(prev)<3:
                bb[g]=prev+((p,k),)
            else:
                bb[g]=()
    eligible={g:v for g,v in bb.items() if len(v)==3}
    del bb
    for p,f,para in inclusion.readings(collection):
        if f in excluded:
            continue
        authored[p[:2]]+=1
        words,places=show(para)
        if p in origin:
            src,unit=origin[p]
            assert f==src["family"]
            a=places.index(src["positions"][0])
            assert places[a:a+71]==src["positions"] and words[a:a+71]==unit
            local={g for g in grams(words,12) if None not in g}
            assert not twelve.intersection(local)
            twelve.update(local)
        for g in grams(words,7):
            if g in middle:
                occurrence[g]+=1
            if p[:2]!="BB" and g in eligible:
                del eligible[g]
    assert sum(authored.values())==info["records"]
    assert set(occurrence)==middle and all(v==3 for v in occurrence.values())
    reasons=Counter()
    probes=set(study.normalize("است نيست كه را اين آن از در بود باشد شده شود نمود فرمود ميشود هستند").split())
    from three import previous
    ban,used=previous(dest.parent if "inherited" in info else dest)
    assert ban==excluded
    for k,items in eligible.items():
        reasons["three source places in BB only"]+=1
        if len({inclusion.GROUPS[p]["main"] for p,i in items})!=3:
            continue
        reasons["families different"]+=1
        languages={cat[p]["Language"] for p,i in items}
        if len(languages)!=1 or not languages<={"Ara","mixed","Per"}:
            continue
        reasons["one language label"]+=1
        windows=[units[p][i-32:i+39] if i>=32 else [] for p,i in items]
        if any(len(w)!=71 or None in w for w in windows):
            continue
        reasons["full windows"]+=1
        if min(len({w[a] for w in windows}) for a in (31,39))!=3:
            continue
        reasons["distinct immediate neighbors"]+=1
        if len({bool({study.normalize(w) for w in side} & probes)
                for line in windows for side in (line[:32],line[39:])})!=1:
            continue
        reasons["same Persian proxy"]+=1
        sets=[set(grams(w,7)) for w in windows]
        if any(used & x for x in sets):
            continue
        reasons["no earlier sevens"]+=1
        if any(len(s&t)!=1 for s,t in combinations(sets,2)):
            continue
        reasons["one shared seven"]+=1
    print(len(cases),len(origin),dict(authored),dict(reasons))
    put(out,encoded(dict(records=authored,verified_windows=len(origin),verified_triples=len(cases),
                         BB_funnel=reasons,seven_matches=sum(occurrence.values()))))


def read_panels(dest,kind,out):
    catalog=load(dest/kind/"assignment.json")
    panels=catalog["panels"]
    seen={}
    batches=load(dest/out/"dispatch.json")
    for name,readers in batches.items():
        proof=load(dest/out/(name+".json"))
        assert len(proof)==len(readers)
        for role,manifest in readers.items():
            s=manifest["sheet"]
            assert s not in seen
            obj=proof[s]
            raw=(dest/kind/(s+".txt")).read_bytes()
            assert hashof(raw)==manifest["sha256"]==obj["prompt"]==panels[s]["sha256"]
            template=list(csv.reader(raw.decode().split("\nAnswer sheet\n\n")[1].splitlines()))
            task=panels[s]["items"]
            assert [x[0] for x in template[1:]]==list(task)
            assert len({x.get("case",x.get("control")) for x in task.values()})==len(task)
            f=dest/out/(s+".csv")
            if obj["status"]!="sealed":
                assert not f.exists()
                seen[s]={}
                continue
            assert hashof(f.read_bytes())==obj["response"]
            assert obj["model"]=="claude-opus-5-6" and obj["tools"]==0
            with f.open(newline="") as stream:
                rows=list(csv.reader(stream))
            assert rows[0]==template[0]
            assert [x[0] for x in rows[1:]]==list(task)
            seen[s]={x[0]:x[1:] for x in rows[1:]}
    assert set(seen)==set(panels)
    return panels,seen


def interpret(values,beg,end):
    if len(values)!=17:
        return False,None
    pick,why,familiar=values[-3:]
    ok=familiar in ("yes","no") and ((pick in ("1","2") and why in ("agreement","reference","dependency","meaning"))
                or (pick in ("neither","uncertain") and why=="none"))
    for j in range(2):
        sense,label,n,a,m,x,note=values[j*7:7*(j+1)]
        ok=ok and bool(note.strip()) and sense in ("yes","no","uncertain")
        if label=="none":
            ok=ok and not any([n,a,m,x])
        elif label in ("link","conflict"):
            ok=ok and n.isdecimal() and m.isdecimal() and 0<int(n)<=32 and 0<int(m)<=32
            ok=ok and beg[int(n)-1]==a and end[j][int(m)-1]==x
        else:
            ok=False
        if pick=="neither":
            ok=ok and label=="conflict"
        elif pick==str(j+1):
            ok=ok and label=="link" and sense=="yes"
    return ok,(int(pick)-1 if ok and pick in ("1","2") else None)


def decisions(dest,out):
    info=load(dest/"offers-final.json")
    panels,forms=read_panels(dest,"offers","offer-reads")
    keys=load(dest/"three/cases.json")
    split=defaultdict(lambda:defaultdict(list))
    bad=set()
    rec=Counter()
    for sheet,meta in panels.items():
        if meta["kind"]!="comparison":
            continue
        for label,who in meta["items"].items():
            q,start=who["case"],who["start"]
            options=who["options"]
            case=keys[q]
            values=forms[sheet].get(label,[])
            valid,index=interpret(values,case["left"][start],[case["right"][j] for j in options])
            if not valid:
                bad.add(q)
            ballot=options[index] if index is not None else None
            opposite=next(j for j in range(3) if j not in options)
            split[q][start,opposite].append((options,ballot))
            r=info["entries"][q]["trials"][who["id"]]["votes"][who["rep"]]
            assert r["panel"]==sheet and r["item"]==label and r["literal"]==ballot
            assert valid==bool(not r["issues"])
            rec["judgments"]+=1
            rec["invalid"]+=not valid
    hits=load(dest/"three-attested.json")["attested"]
    statuses=Counter()
    reference=Counter({0:1})
    summary={}
    for k in keys:
        votes=split[k]
        assert len(votes)==9
        agreements=[]
        for (i,other),((o1,r1),(o2,r2)) in sorted(votes.items()):
            assert o1==o2[::-1]
            if r1 is None or r1!=r2:
                continue
            agreements.append((i,r1))
            rec["real absent" if i==other else "real offered"]+=1
            rec["right" if i==r1 else "wrong"]+=1
        incomplete=any(val for pos,val in hits[k].items()
                       if "ABC".index(pos[0])!="XYZ".index(pos[1])) or k in bad
        values=[]
        for mapping in permutations(range(3)):
            any_wrong=any(mapping[i]!=j for i,j in agreements)
            twice=sum(agreements.count((i,j))==2 for i,j in enumerate(mapping))
            status=("false" if any_wrong else "incomplete" if incomplete else "recovered" if twice>=2 else "open")
            values.append({"false":-1,"recovered":1}.get(status,0))
            if tuple(mapping)==(0,1,2):
                assert status==info["entries"][k]["literal"]["status"]
                statuses[status]+=1
                summary[k]=dict(agreements=agreements,status=status)
        assert values==info["entries"][k]["literal"]["reference"]
        old=reference
        reference=Counter()
        # Sum counts over the three possible scores, not six labeled copies.
        for value,count in Counter(values).items():
            for ix,num in old.items():
                reference[value+ix]+=count*num
    ref=info["totals"]["all"]["literal"]
    assert statuses==ref["status"] and {str(a):b for a,b in reference.items()}==ref["reference"]["distribution"]
    level=statuses["recovered"]-statuses["false"]
    numerator=sum(f for i,f in reference.items() if i>=level)
    assert numerator==ref["reference"]["at_least"] and sum(reference.values())==6**len(keys)
    print(len(panels),dict(rec),dict(statuses),numerator,sum(reference.values()))
    put(out,encoded(dict(decisions=summary,counts=rec,totals=statuses,at_least=numerator,ways=sum(reference.values()))))


if __name__=="__main__":
    {"origins":origins,"decisions":decisions}[sys.argv[1]](*map(Path,sys.argv[2:]))
