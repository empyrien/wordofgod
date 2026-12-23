"""Supplemental order test. The original plan, scripts and scores stay untouched.

From the repository root, with a completed 'packet.py make':
  python3 -B research/opus-third/order_check.py make COLLECTION KEYDIR OUT
  python3 -B research/opus-third/order_check.py seal OUT SHEETS
  python3 -B research/opus-third/order_check.py score OUT KEYDIR
'seal' accepts the six independently committed sheets and retains their hashes.
Readers see only their own numbered Markdown task and blank CSV.
"""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
import random

import packet as p
import study


VERSIONS=("given","exchange","blocks")
PANEL=[f"panel-{n}" for n in range(1,7)]
CHECKS={"places": ("one","two"), "list_or_set_phrase": ("no","list","set phrase")}


def digest(data):
    return sha256(data).hexdigest()


def encoded(data):
    return (json.dumps(data,sort_keys=True,ensure_ascii=False,indent=1)+"\n").encode("utf8")


def put(path,data):
    path.parent.mkdir(exist_ok=True,parents=True)
    with path.open("xb") as f:
        f.write(data)


def load(path):
    return json.loads(path.read_text(encoding="utf8"))


def split(item):
    """Assign every written word an index, even if two word forms are identical."""
    rows=item["rows"]
    groups=p.units(rows)
    assert [r for g in groups for r in g]==rows
    parts=[]
    at=0
    for g in groups:
        parts.append(list(range(at,at+len(g))))
        at+=len(g)
    if "overlap_at" in item:
        stop=item["overlap_at"][1]
        boundary=next(i+1 for i,b in enumerate(parts) if b[-1]+1==stop)
    else:
        boundary=len(parts)-10
    return parts,boundary,[p.key_of(g) for g in groups]


def slices(n):
    return [list(range(i,min(n,i+5))) for i in range(0,n,5)]


def pairs(groups,keys):
    return {(keys[l[-1]],keys[r[0]]) for l in groups for r in groups if l!=r}


def build(code,item,beside,seed):
    rows=item["rows"]
    units,k,keys=split(item)
    n=len(units)
    def indexes(a):
        return [v for j in a for v in units[j]]
    def display(a):
        return p.line([rows[i] for i in indexes(a)])
    original=list(range(n))
    versions={"given":original}
    shown={display(original)}
    if 3<=k<=n-3:
        swap=original[:k-3]+original[k:k+3]+original[k-3:k]+original[k+3:]
        if display(swap) not in shown:
            versions["exchange"]=swap
            shown.add(display(swap))
    groups=slices(n)
    own=set(item["families"])
    if item.get("without"):
        own.add(item["without"])
    rng=random.Random(f"{seed}/extra/blocks/{code}")
    tried=Counter()
    scores={}
    def rate(order):
        joined=[(keys[groups[l][-1]],keys[groups[r][0]]) for l,r in zip(order,order[1:])]
        found=[sum(v for f,v in beside[q].items() if f not in own) for q in joined]
        return sum(int(v>0) for v in found),sum(found)
    for _ in range(999):
        inner=list(range(1,len(groups)-1))
        rng.shuffle(inner)
        order=(0,*inner,len(groups)-1)
        if any(b==a+1 for a,b in zip(order,order[1:])):
            continue
        if display([v for j in order for v in groups[j]]) in shown:
            continue
        tried[order]+=1
        if order not in scores:
            scores[order]=rate(order)
    best=None
    if scores:
        best=max(scores,key=scores.get)
        versions["blocks"]=[v for j in best for v in groups[j]]
    moves={}
    for v,order in versions.items():
        idx=indexes(order)
        assert sorted(idx)==list(range(len(rows)))
        moves[v]=[i+1 for i in idx]
    assert len({p.line([rows[j-1] for j in group]) for group in moves.values()})==len(moves)
    return {"matching units":n,"after":k,"base written word numbers":moves,
            "blocks":{"draws":999,"qualified":sum(tried.values()),"distinct":len(scores),
                      "best order (0-based)":best,"best":scores.get(best),
                      "ties":sum(x==scores.get(best) for x in scores.values()),
                      "draws tied":sum(tried[o] for o in scores if scores[o]==scores.get(best)),
                      "every eligible order":[[o,tried[o],scores[o]] for o in scores]}}


def plans(key,items):
    seed=key["seed"]
    ids=sorted(items)
    rng=random.Random(f"{seed}/extra/items")
    rng.shuffle(ids)
    schedules={}
    for group in (0,1):
        versions=list(VERSIONS)
        rng.shuffle(versions)
        for j in range(3):
            name=PANEL[3*group+j]
            todo=[(code,versions[(i+j)%3]) for i,code in enumerate(ids)]
            todo=[(c,v) for c,v in todo if v in items[c]["base written word numbers"]]
            mix=random.Random(f"{key['mask']}/extra/{name}")
            labels=[f"R{n:03d}" for n in range(1,len(todo)+1)]
            mix.shuffle(labels)
            selected=list(zip(labels,todo))
            mix.shuffle(selected)
            schedules[name]=dict(selected)
    hits=Counter((code,v) for m in schedules.values() for code,v in m.values())
    assert hits==Counter({(code,v):2 for code in items for v in items[code]["base written word numbers"]})
    for g in (0,1):
        group=Counter((code,v) for name in PANEL[g*3:g*3+3] for code,v in schedules[name].values())
        assert set(group.values())=={1}
    return schedules


def make(collection,keys,out):
    key=load(keys/"key.json")
    assert key["programs"]==study.fingerprints()
    assert key["counts"]=={"new":5,"false":1,"ordinary":8}
    wanted=set()
    source=key["items"]
    for item in source.values():
        grouped,_,words=split(item)
        wanted |= pairs(slices(len(grouped)),words)
    beside=p.side_by_side(study.SOURCES.texts(collection),wanted)
    items={code:build(code,source[code],beside,key["seed"]) for code in sorted(source)}
    panels=plans(key,items)
    files,keys_to_score={},{}
    for name,schedule in panels.items():
        blocks=[]
        for r,(code,v) in schedule.items():
            rows=source[code]["rows"]
            idx=items[code]["base written word numbers"][v]
            blocks.append((r,p.numbered([rows[j-1] for j in idx])))
        keys_to_score[name]={"order":list(schedule),"items":schedule}
        files[name+".md"]=p.page(p.READING,blocks)
        files[name+".csv"]=p.sheet(p.SHEET,list(schedule))
    p.masked(files)
    data={"base key":digest((keys/"key.json").read_bytes()),"plan":digest(Path(__file__).with_name("order-check-plan.md").read_bytes()),
          "items":items,"panels":keys_to_score,"files":{f:digest(data) for f,data in files.items()}}
    out.mkdir(exist_ok=False,parents=True)
    put(out/"orders.json",encoded(data))
    for name,data_bytes in files.items():
        put(out/"questions"/name,data_bytes)
    return {"forms":dict(Counter(v for x in items.values() for v in x["base written word numbers"])),
            "sheets":list(map(len,panels.values())),"assignment":digest(encoded(data))}


def seal(out,folder):
    assignments=load(out/"orders.json")["panels"]
    checked,hashes={},{}
    for name in PANEL:
        data=(folder/(name+".csv")).read_bytes()
        labels=assignments[name]["items"]
        ans=p.answers(data,p.SHEET,labels,CHECKS)
        for label,row in ans.items():
            k=row["second_begins_at"]
            if not row["translation"] or bool(k)!=(row["places"]=="two"):
                raise ValueError(f"{name}, {label}: missing translation or invalid break")
            code,version=labels[label]
            sizes=load(out/"orders.json")["items"][code]["base written word numbers"]
            if k and (not k.isdigit() or not 2<=int(k)<=len(sizes[version])):
                raise ValueError(f"{name}, {label}: break outside the text")
        checked[name]=ans
        hashes[name]=digest(data)
    assert len(set(hashes.values()))==6
    data={"orders":digest((out/"orders.json").read_bytes()),"files":hashes,"answers":checked}
    put(out/"sealed.json",encoded(data))
    return {"fixed":len(hashes),"record":digest(encoded(data))}


def filled(s):
    return s.lower().strip() not in ("","no","n/a","-","none")


def score(out,keys):
    data=load(out/"orders.json")
    sealed=load(out/"sealed.json")
    key=load(keys/"key.json")
    assert data["base key"]==digest((keys/"key.json").read_bytes())
    assert sealed["orders"]==digest((out/"orders.json").read_bytes())
    first=load(keys/"test2.json")["reads on"]
    rows=defaultdict(lambda:defaultdict(list))
    for panel in PANEL:
        for label,(code,version) in data["panels"][panel]["items"].items():
            rows[code][version].append({"panel":panel,**sealed["answers"][panel][label]})
    stats={}
    for code in sorted(rows):
        item=stats[code]={"kind":key["items"][code]["kind"],"main pair":first[code],"readers":{}}
        for v,answers in rows[code].items():
            assert len(answers)==2
            both=all(r["places"]=="one" for r in answers)
            item["readers"][v]={"both":both,"strict":both and not any(filled(r["unattached_words"]) for r in answers),
                                "recognition":any(filled(r["recognized"]) for r in answers),
                                "phrase":any(r["list_or_set_phrase"]!="no" for r in answers),
                                "agree":answers[0]["places"]==answers[1]["places"],
                                "breaks":[r["second_begins_at"] for r in answers],
                                "unattached":[r["unattached_words"] for r in answers],
                                "panels":[[r["panel"],r["item"]] for r in answers]}
    counts,comparisons={},{}
    for kind in ("new","false","ordinary"):
        some=[r["readers"] for r in stats.values() if r["kind"]==kind]
        counts[kind]={}
        for v in VERSIONS:
            measured=[r[v] for r in some if v in r]
            counts[kind][v]={"n":len(measured),**{x:sum(t[x] for t in measured) for x in ("both","strict","agree","recognition","phrase")}}
        for v in VERSIONS[1:]:
            for measure in ("both","strict"):
                diff=[r["given"][measure]-r[v][measure] for r in some if v in r]
                comparisons[kind,v,measure]={"n":len(diff),"wins":diff.count(1),"losses":diff.count(-1),
                                              "ties":diff.count(0),"difference":sum(diff)}
    good=counts["ordinary"]["given"]["both"]>=6 and comparisons["ordinary","blocks","both"]["difference"]>=4
    review=[]
    for code,st in stats.items():
        if st["kind"]=="new" and st["main pair"] and good:
            r=st["readers"]
            if r["given"]["both"] and all(v in r and not r[v]["both"] for v in VERSIONS[1:]):
                review.append(code)
    result={"counts":counts,"diagnostic sensitive":good,"review":review,"items":stats,
            "pairs":{" ".join(index):result for index,result in comparisons.items()},
            "main":digest((keys/"test2.json").read_bytes()),"sheets":digest((out/"sealed.json").read_bytes())}
    put(out/"results.json",encoded(result))
    return {k:result[k] for k in ("counts","diagnostic sensitive","review")}


def test():
    assert slices(12)==[[0,1,2,3,4],[5,6,7,8,9],[10,11]]
    rows=[[1,i,chr(ord("ا")+i),str(i),""] for i in range(26)]
    item={"rows":rows,"families":["test"],"overlap_at":[10,16]}
    data=build("test",item,defaultdict(Counter),p.SEED)
    order=data["base written word numbers"]
    assert set(order)==set(VERSIONS) and order["exchange"][13:19]==[17,18,19,14,15,16]
    assert order["given"]==list(range(1,27))
    assert data["blocks"]["draws"]==999
    assert data["blocks"]["ties"]==data["blocks"]["distinct"]
    assert len(plans({"seed":p.SEED,"mask":"a"},{str(i):data for i in range(14)}))==6
    item["rows"]=[[1,i,"ا","a",""] for i in range(26)]
    assert set(build("test",item,defaultdict(Counter),p.SEED)["base written word numbers"])=={"given"}


if __name__=="__main__":
    test()
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("command",choices=("make","seal","score","test"))
    cli.add_argument("paths",nargs="*",type=Path)
    args=cli.parse_args()
    if args.command!="test":
        print(json.dumps({"make":make,"seal":seal,"score":score}[args.command](*args.paths),indent=1))
