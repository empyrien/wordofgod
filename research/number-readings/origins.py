"""Inspect the instructions at all 67 sites. No change to the linguistic rankings."""
from collections import Counter,defaultdict
from pathlib import Path
from bisect import bisect_right
import sys
from reverse import HERE,load,save,rawbook,listnums,string,wanted
from positions import h

# Local judgments refer only to the stretches specified by their exact starts.
# A source with a second, different stretch must get another entry.
GROUPS = [
 ("letters", "BB00005", "88811 88812 88813 88814 88815 88816", "Abjad alphabet after the heading on letters. Check the division of the first two tokens."),
 ("letters", "BB00381", "315 317", "Opening formula in separated letters."),
 ("letters", "BB00381", "337 338", "Letter band following the written formula. Start 337 includes its last word."),
 ("letters", "BH00142", "1716", "Personal references given by initials separated by titles."),
 ("mixed_letters", "BH00027", "7457 7458 7459 7460", "Letters and letter names with conjunctions. Compare the written copy."),
 ("mixed_letters", "BH01205", "410 411 412", "Letter names and an isolated letter after a reference to land."),
 ("named_letters", "BH01964", "122 123 124 125 126 127", "Sequence of spelled letter names joined by and."),
 ("series", "BB00003", "37381", "Repeated verbal construction with the same exception."),
 ("series", "BB00003", "176072 176074 176076", "Series of negations."),
 ("series", "BB00018", "8642", "Invocation and series of vocatives."),
 ("series", "BB00021", "2745", "Declaration followed by the familiar invocation of power and strength."),
 ("series", "BB00042", "4252", "Declaration followed by the same invocation."),
 ("series", "BB00075", "1093", "Series of negations."),
 ("series", "BB00152", "1018 1019 1020 1021 1022 1023", "Parallel negations with contrasting pronouns."),
 ("series", "BB00289", "222", "Declaration followed by the same invocation."),
 ("series", "BB00321", "552 553", "Third-person declaration followed by the invocation."),
 ("series", "BH00005", "6562", "Parallel clauses contrasting pronouns."),
 ("series", "BH00010", "6484 6485 6486", "Counting one, two, three in a longer explanation."),
 ("prose", "BH00077", "3149 3150", "A concessive expression about love beyond measure."),
 ("prose", "BH00268", "1249 1250", "Indirect questions about who and what."),
 ("prose", "BH00331", "1445 1446", "Shift between two references to the same friends."),
 ("prose", "BH00340", "772 777 778", "Questions about a matter and its reply. Includes repeated question forms."),
 ("series", "BH00454", "1170", "Series of negations."),
 ("series", "BH00498", "158", "Serial blessings."),
 ("prose", "BH00812", "571 572", "One verse or two or more. This quantifier could also count as a list."),
 ("series", "BH00870", "599", "Parallel addresses in the Long Healing Prayer."),
 ("series", "BH00870", "656 657", "Parallel addresses in the Long Healing Prayer."),
 ("series", "BH00984", "790", "Enumeration of family members."),
 ("series", "BH01470", "413", "Repeated cries and invocations."),
 ("prose", "BH02916", "229", "A report about accompanying a person, with a repeated phrase."),
 ("series", "BH08286", "8", "Profession of divine unity."),
 ("series", "BH11407", "5 6", "Profession of divine unity and pronoun parallelism."),
]

def patterns(paths):
    pats={"example":(5,6,4,10)}
    b=next(a for a in load(HERE/"aqdas-review/fifty-pairs.csv") if a["id"]=="B01" and a["arm"]=="exercise")
    pats["B01e"]=tuple(wanted(listnums(b["positions"]),"sum"))
    for a in paths:
        if a["id"]in ("42","191","488","559","655"):
            pats[a["id"]]=listnums(a["steps"])
    return pats


def audit(raw,out):
    out.mkdir()
    paths=load(HERE/"sections/paths.csv")
    p=patterns(paths)
    prefixes={v[:j] for v in p.values() for j in range(1,1+len(v))}
    first={v[0] for v in p.values()}
    maximum=max(map(len,p.values()))
    origins={(k,i):(g,n,note) for n,(g,k,s,note) in enumerate(GROUPS,1) for i in listnums(s)}
    by=defaultdict(list)
    for a in paths:by[a["source"],int(a["start"])].append(a)
    assert len(origins)==sum(len(listnums(x[2]))for x in GROUPS)==67 and origins.keys()==by.keys()
    site=[];counts=Counter();good={};full=Counter()
    for k,fam,ends,ws,v in rawbook(raw):
        full[k[:2]]+=len(v)
        for i,q in enumerate(v):
            if q not in first:continue
            for j in range(1,min(len(v)-i,maximum)+1):
                key=tuple(v[i:i+j])
                if key not in prefixes:break
                counts[key]+=1
        for rec,start in origins:
            if rec!=k:continue
            g,n,note=origins[k,start]
            rows=by[k,start]
            row=max(rows,key=lambda a:int(a["n"]))
            i=start-1
            length=int(row["n"])
            ok=[len(t)>1 or t=="و"for t in ws[i:i+length]]
            assert tuple(v[i:i+length])==listnums(row["steps"])
            assert int(row["source_paragraph"])==1+bisect_right(ends,i)
            assert all(a["valid"]=="1"for a in rows)
            for a in rows:good[a["id"]]=all(ok[:int(a["n"])])
            site.append(dict(source=k,paragraph=row["source_paragraph"],word=row["word"],start=start,
                       block=n,kind=g,max_words=length,routes=len(rows),steps_8=string(v[i:i+8]),
                       multi_8=int(all(ok[:8])),multi_routes=sum(good[a["id"]]for a in rows),
                       digest=h(string(ws[i:i+length])),note=note))
    assert sum(full.values())==6145662
    assert set(good)==set(a["id"]for a in paths)
    save(out/"sites.csv",sorted(site,key=lambda a:(a["source"],a["start"])))
    comp=[]
    for label,v in p.items():
        for j in range(1,len(v)+1):
            comp.append(dict(label=label,step=j,number=v[j-1],position=sum(v[:j]),starts=counts[v[:j]]))
    for a in load(HERE/"audit/steps.csv"):
        if a["label"] in ("example","B01e"):
            assert int(a["starts"])==counts[p[a["label"]][:int(a["through"])]]
    save(out/"examples.csv",comp)
    ratings={(a["key"],a["label"]):a["decision"]for a in load(HERE/"sweep.csv")}
    result=[]
    for g in ["all","multi","letters","mixed_letters","named_letters","series","prose"]:
        r=[a for a in paths if (g=="all" or (g=="multi" and good[a["id"]])
           or origins[a["source"],int(a["start"])][0]==g)]
        c=Counter(int(a["n"])for a in r)
        checks=Counter((tag,ratings[a["id"],tag])for a in r for tag in ("kept","mixed")if (a["id"],tag)in ratings)
        result.append(dict(group=g,starts=len({(a["source"],a["start"])for a in r}),
                           blocks=len({origins[a["source"],int(a["start"])][1] for a in r}),
                           records=len({a["source"]for a in r}),sections=len({a["section"] for a in r}),
                           routes=len(r),at_first=sum(a["word"]=="1"for a in r),
                           **{"n"+str(i):c[i] for i in range(8,14)},
                           **{tag+"_"+d:checks[tag,d]for tag in ("kept","mixed")for d in ("yes","unclear","no")}))
    assert sum(a["routes"]for a in result[2:])==712
    save(out/"totals.csv",result)


if __name__=="__main__":audit(*map(Path,sys.argv[1:]))
