"""Context length with a fixed shared middle. See more-context-plan.md.

python3 -B more_context.py check
python3 -B more_context.py build COLLECTION TRIAL NEW
python3 -B more_context.py score NEW ANSWERS RESULTS.json
"""
from collections import Counter, defaultdict
from math import comb
from pathlib import Path
import sys

import study as s
import both_sides as b
import packet as p
import pair_read as pairs
from order_check import digest, encoded, load, put
from read_order import sample
from actions import inclusion, EXCLUDE

LENGTHS = (10,32)
AUTHORS = ("BB","BH")
N = 32
LIMIT = 8
PERSON = {"انت":1,"انك":1,"انتما":2,"انكما":2,"انتم":3,"انكم":3}


def hash_word(data):
    return digest(("far-context-1/"+data).encode("utf-8"))


def address(arm):
    numbers=[]
    for word in arm:
        word=s.normalize(word)
        if word[0:1] in ("و","ف"):
            word=word[1:]
        if word in PERSON:
            numbers.append(PERSON[word])
    return numbers[0] if len(set(numbers))==1 else None


def agreement(left,right):
    a,b=map(address,left)
    x,y=map(address,right)
    def hit(x,y):
        return int(bool(x) and x==y)
    o=hit(a,x)+hit(b,y)
    c=hit(a,y)+hit(b,x)
    return dict(left=[a,b],right=[x,y],o=o,c=c,
                verdict="original" if o>c else "crossed" if o<c else "tie")


def banned(root):
    keys,packets,seed=sample(root)
    used=set()
    for variants in packets.values():
        for seq in variants.values():
            used.update(b.windows([p.show(r[2]) for r in seq],7))
    families={f for k in keys.values() for f in k["families"]}|EXCLUDE
    for filename in ("early","calibration"):
        for item in load(root/"both1"/(filename+".json")):
            shown=item["shown"]
            for i in (0,1):
                families.add(item["sources"][i]["family"])
                used.update(b.windows(sum((shown[k][i] for k in ("left","middle","right")),[]),7))
    for filename in ("anchors","orders"):
        for row in load(root/"acts1"/(filename+".json")):
            if row["panel"] in AUTHORS:
                families.add(row["family"])
    return families,used,seed


def full(t,j,w=32):
    return j>=w and j+7+w<=len(t.seq) and all(t.seq[j-w:j+7+w])


def pool(t,old,counts):
    candidates=[]
    for a,d in t.twice(counts):
        ia,ib=t.record(a),t.record(d)
        author=t.pins[ia][:2]
        if author!=t.pins[ib][:2]:
            counts["author"]+=1
        elif t.families[ia]==t.families[ib]:
            counts["family"]+=1
        elif not (full(t,a) and full(t,d)):
            counts["short"]+=1
        elif t.seq[a-1]==t.seq[d-1] or t.seq[a+7]==t.seq[d+7]:
            counts["edge"]+=1
        else:
            sets=[set(b.windows(t.text(u-32,71),7)) for u in (a,d)]
            middle=tuple(t.text(a,7))
            assert tuple(t.text(d,7))==middle
            if sets[0]&sets[1]!={middle}:
                counts["same"]+=1
            elif (sets[0]|sets[1])&old:
                counts["previous"]+=1
            else:
                candidates.append((hash_word(" ".join(middle)),a,d))
                counts["eligible "+author]+=1
    return sorted(candidates)


def make(t,code,loc,arm):
    left=[t.text(j-arm,arm) for j in loc]
    middle=[t.text(j,7) for j in loc]
    right=[t.text(j+7,arm) for j in loc]
    assert middle[0]==middle[1]
    test=b.identical(left,right,middle[0])
    assert test=={"same_through":8,"first_difference":9}
    records=[t.record(j) for j in loc]
    sources=[dict(pin=t.pins[r], family=t.families[r],
                  positions=[[t.para[u],t.nums[u]] for u in range(j-arm,j+7+arm)])
             for r,j in zip(records,loc)]
    row=dict(id=code,author=t.pins[records[0]][:2],sources=sources,
             shown=dict(common=True,left=left,middle=middle,right=right,test=test),
             address=agreement(left,right))
    row["measure"]=b.word_weight(row,t)
    return row


def choose(t,queue,counts):
    families=set()
    words=set()
    keep={w:{} for w in LENGTHS}
    for code,a,d in queue:
        indices=[t.record(j) for j in (a,d)]
        author=t.pins[indices[0]][:2]
        fam={t.families[j] for j in indices}
        terms=set().union(*(set(b.windows(t.text(j-32,71),7)) for j in (a,d)))
        if counts["kept "+author]>=N:
            counts["full "+author]+=1
        elif fam&families:
            counts["repeated family"]+=1
        elif terms&words:
            counts["repeated phrase"]+=1
        else:
            words.update(terms)
            families.update(fam)
            counts["kept "+author]+=1
            for w in LENGTHS:
                assert code not in keep[w]
                keep[w][code]=make(t,code,(a,d),w)
    return keep


def panels(keep,out):
    index={}
    for w,items in keep.items():
        n=(len(items)+LIMIT-1)//LIMIT
        for rep in (1,2):
            part=f"w{w}r{rep}"
            ids=sorted(items,key=lambda i:(items[i]["author"],hash_word(part+"/"+i)))
            for offset in range(n):
                name=part+"g"+str(offset+1).zfill(2)
                group={i:items[i] for i in ids[offset::n]}
                assert 0<len(group)<=LIMIT
                labels,prompt=pairs.panel(name,group)
                put(out/(name+".txt"),prompt)
                index[name]=dict(width=w,rep=rep,items=labels,sha256=digest(prompt))
    for w,items in keep.items():
        for rep in (1,2):
            ids=[q["id"] for r in index.values() if (r["width"],r["rep"])==(w,rep)
                 for q in r["items"].values()]
            assert sorted(ids)==sorted(items)
    return index


def build(collection,root,out):
    fam,used,seed=banned(root)
    t=b.Tape()
    for pin,f,pars in sorted(inclusion.readings(collection),key=lambda r:r[0]):
        if f not in fam:
            t.append(pin,f,pars)
    b.shapes.cache_clear()
    counts=Counter()
    keep=choose(t,pool(t,used,counts),counts)
    assert len(keep[10])==len(keep[32])
    out.mkdir(exist_ok=False)
    save=dict(removed=sorted(fam),previous7=len(used),earlier=seed,records=len(t.pins),
              counts=counts,kept=len(keep[10]),panels=panels(keep,out))
    put(out/"assignment.json",encoded(save))
    for w,data in keep.items():
        put(out/f"window{w}.json",encoded(data))
    print(counts,"sheets",len(save["panels"]))

def sign(a,d):
    n=a+d
    return min(1.0,2*sum(comb(n,i) for i in range(min(a,d)+1))/2**n)


def status(votes):
    assert len(votes)==2
    x,y=[v["verdict"] for v in votes]
    if x=="missing" or y=="missing":
        return "missing"
    if any(q in ("equal","uncertain") for q in (x,y)):
        return "abstention"
    return x if x==y else "disagreement"


def aggregate(rows):
    matrix=defaultdict(Counter)
    arms={}
    for item in rows:
        a,d=[item[str(w)]["result"] for w in LENGTHS]
        matrix[a][d]+=1
    for w in map(str,LENGTHS):
        arm=[r[w] for r in rows]
        arms[w]={"both":Counter(x["result"] for x in arm),
                 "individual":Counter(y["verdict"] for x in arm for y in x["votes"]),
                 "recognition":sum(any(y["recognized"]=="yes" for y in x["votes"]) for x in arm),
                 "overlap":Counter(x["overlap"] for x in arm),
                 "address":Counter(x["address"] for x in arm)}
    a,d=[arms[str(w)]["both"]["original"] for w in LENGTHS]
    stable=matrix["original"]["original"]
    pval=sign(a-stable,d-stable)
    n=len(rows)
    return dict(n=n,matrix=matrix,short=a,long=d,gain=d-stable,loss=a-stable,
                p=pval,scores=arms,threshold=bool(n and 4*d>=3*n and 8*(d-a)>=n and pval<=0.01))


def score(folder,answers,result):
    import csv
    key=load(folder/"assignment.json")
    items={w:load(folder/f"window{w}.json") for w in LENGTHS}
    data={i:dict(author=x["author"]) for i,x in items[10].items()}
    hashes={}
    for w in LENGTHS:
        for i,x in items[w].items():
            assert data[i]["author"]==x["author"]
            data[i][str(w)]=dict(overlap=x["measure"]["verdict"],address=x["address"]["verdict"],votes=[])
    for name,r in key["panels"].items():
        w=r["width"]
        records,prompt=pairs.panel(name,{v["id"]:items[w][v["id"]] for v in r["items"].values()})
        assert records==r["items"] and digest(prompt)==r["sha256"]
        assert (folder/(name+".txt")).read_bytes()==prompt
        path=answers/(name+".csv")
        rows={}
        if path.exists():
            hashes[name]=digest(path.read_bytes())
            with path.open(encoding="utf8") as f:
                read=csv.DictReader(f)
                assert read.fieldnames==pairs.HEAD
                lines=list(read)
                assert [x["item"] for x in lines]==list(records)
                rows={x["item"]:x for x in lines}
        for tag,k in records.items():
            vote=dict(panel=name,item=tag,verdict="missing",recognized="missing",relation="none")
            if tag in rows:
                z=rows[tag]
                assert z["recognition"] in ("yes","no") and z["pair"] in ("AX","AY","equal","uncertain")
                assert z["relation"] in ("grammar","sense","recognition","none") and z["evidence"]
                vote["recognized"]=z["recognition"]
                vote["relation"]=z["relation"]
                vote["verdict"]=("original" if z["pair"]==k["answer"] else "crossed") if z["pair"] in ("AX","AY") else z["pair"]
            data[k["id"]][str(w)]["votes"].append(vote)
    for q in data.values():
        for w in map(str,LENGTHS):
            q[w]["result"]=status(q[w]["votes"])
    totals={}
    for author in ("all",)+AUTHORS:
        group=[r for r in data.values() if author=="all" or r["author"]==author]
        totals[author]=aggregate(group)
        norec=[x for x in group if all(z["recognized"]=="no" for w in map(str,LENGTHS) for z in x[w]["votes"])]
        totals[author+" without recognition"]=aggregate(norec)
    passed="undersized" if min(totals[k]["n"] for k in AUTHORS)<16 else (
        "passed" if totals["all"]["threshold"] else "missed")
    put(result,encoded(dict(rows=data,totals=totals,outcome=passed,inputs=hashes)))
    print(passed)
    for key,row in totals.items():
        print(key,{k:v for k,v in row.items() if k not in ("matrix","scores")})


def check():
    assert sign(0,0)==1 and sign(0,4)==.125 and sign(7,7)==1 and sign(9,1)==22/1024
    assert address(["فأنت","انك"])==1 and address(["وانتم","انت"]) is None
    assert address(["وَأَنْتُما"])==2 and address(["وفانتما"]) is None
    assert agreement([["أنت"],["انتم"]],[["وانتم"],["فأنت"]])["verdict"]=="crossed"
    assert status([{"verdict":"original"},{"verdict":"equal"}])=="abstention"
    assert status([{"verdict":"crossed"},{"verdict":"original"}])=="disagreement"
    assert status([{"verdict":"missing"},{"verdict":"equal"}])=="missing"
    assert aggregate([])["p"]==1
    t=b.Tape()
    base="انا هو الله الذي له ملك السماوات"
    for pin,c,e in [("BB1","انت","انك"),("BB2","انتم","انكم")]:
        t.append(pin,pin,[(1,(c+" ")*32+base+(" "+e)*32)])
    ct=Counter()
    candidates=pool(t,set(),ct)
    k=choose(t,candidates,ct)
    assert len(k[10])==len(k[32])==1
    for w in LENGTHS:
        item=next(iter(k[w].values()))
        assert item["address"]["verdict"]=="original"
        assert item["shown"]["test"]["first_difference"]==9
        assert all(len(x["positions"])==w*2+7 for x in item["sources"])
    assert pool(t,{tuple(base.split())},Counter())==[]
    def trial(a,d):
        return {str(w):dict(result=v,address="tie",overlap="original",votes=[{"verdict":v,"recognized":"no"}]*2)
                for w,v in [(10,a),(32,d)]}
    m=aggregate([trial("original","original")]*39+[trial("crossed","original")]*9+
                [trial("crossed","crossed")]*16)
    assert m["threshold"] and m["gain"]==9 and m["loss"]==0 and m["long"]==48
    print("Synthetic alignment, agreement, repeated wording, exclusion and sign tests passed")


if __name__=="__main__":
    check()
    if len(sys.argv)>1 and sys.argv[1]!="check":
        assert sys.argv[1] in ("build","score") and len(sys.argv)==5
        (build if sys.argv[1]=="build" else score)(*map(Path,sys.argv[2:]))
