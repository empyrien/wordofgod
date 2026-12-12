"""Transfer the locked BB rules to BH, keeping all words in their printed order."""
from collections import Counter,defaultdict
from pathlib import Path
from random import Random
from math import lcm
from functools import reduce
import json,sys
sys.dont_write_bytecode=True
from model import HERE,encode,train,records,normalize,paragraphs,split,lang,shape,abjad

NAMES19="فرد حي قيوم حكم عدل قدوس"
TESTS=("four","three","inventory","new_pairs")


def same_words(words,entry):
    return any(sorted(s.split())==sorted(words) for s in entry["examples"])


def sequence_check(folder):
    p=next(paragraphs(b) for k,_,b in records(folder,"BB00032"))
    assert NAMES19 in normalize(p[70])
    signs=dict(zip("فاء راء دال حاء ياء قاف واو ميم كاف عين لام سين".split(),"فردحيقومكعلس"))
    t=normalize(p[72]).split()
    pairs=[]
    for i,w in enumerate(t[:-1]):
        tag="فاء" if w=="بفاء" else w
        if tag in signs:
            x=t[i+1].removeprefix("ال")
            pairs.append((signs[tag],x[0],i+2))
    flat=NAMES19.replace(" ","")
    assert "".join(a for a,b,i in pairs)=="".join(b for a,b,i in pairs)==flat
    return dict(value=abjad(flat),positions=[i for a,b,i in pairs],named=flat)


def census(folder,data):
    nineteen=sequence_check(folder)
    six=sorted(nineteen["named"])
    values={row["value"] for row in data["names"].values()}
    count={k:Counter() for k in ("3","4")}
    examples={"3":{},"4":{}}
    totals=Counter()
    bags=defaultdict(set)
    markers={}
    matches=[]
    for pin,_,b in records(folder):
        interested=pin.startswith("BH")
        used=set()
        for j,p in enumerate(paragraphs(b),1):
            t=normalize(p).split()
            lens=list(map(len,t))
            start=n=0
            for i,w in enumerate(t):
                n+=len(w)
                while n>19:
                    n-=lens[start]
                    start+=1
                if n==19 and sorted("".join(t[start:i+1]))==six:
                    matches.append(dict(pin=pin,paragraph=j,word=start+1,text=" ".join(t[start:i+1])))
            if not interested:continue
            if split(pin)!=0 and len(t)>=20:
                c=lang(t)
                if c!="-":
                    for i,x in enumerate(t[:-19]):
                        if x in data["names"] and x not in used:
                            used.add(x)
                            markers[pin,x]=(j,i+1,c,tuple(t[i+1:i+20]))
            for k in ("3","4"):
                width=int(k)
                tab=count[k]
                for i in range(len(t)-width+1):
                    seq=t[i:i+width]
                    flat="".join(seq)
                    if not shape(len(flat),width):continue
                    v=abjad(flat)
                    if not v:continue
                    tab["size"]+=1
                    if v not in values:continue
                    tab["value"]+=1
                    if len(set(flat))!=len(flat):continue
                    tab["distinct"]+=1
                    bag="".join(sorted(flat))
                    bags[k].add(bag)
                    entry=data["bags"][k].get(bag)
                    phr=" ".join(seq)
                    label="other"
                    if entry:
                        label=("same" if phr in entry["examples"] else
                               "reordered" if same_words(seq,entry) else "different")
                        tab[label]+=1
                    if entry or k=="4":
                        examples[k].setdefault(phr,dict(value=v,letters=bag,kind=label,location=[pin,j,i+1]))
    for k in count:
        count[k]["unique_sets"]=len(bags[k])
        count[k]["shared_sets"]=len(bags[k]&data["bags"][k].keys())
    result=dict(census=count,readings=examples,six_names=dict(source=nineteen,matches=matches))
    uniq=set()
    opportunities=[]
    for (pin,x),(j,i,c,w) in sorted(markers.items()):
        if (x,w) in uniq:continue
        opportunities.append((pin,j,i,x,c,w))
        uniq.add((x,w))
    result["before_dedup"]=len(markers)
    return result,opportunities


def options(w,values,bags,model):
    # Depth-first enumeration. A prefix with a repeated letter cannot be extended.
    bits={x:1<<i for i,x in enumerate(sorted(set("".join(w))))}
    toks=[]
    for x in w:
        n=len(x)
        v=abjad(x)
        mask=sum(bits[y] for y in x) if v and len(set(x))==n else 0
        toks.append((mask,n,v))
    def walk(start,mask,n,value,path):
        for i in range(start,19):
            b,length,v=toks[i]
            if not b or b&mask or n+length>14:continue
            size=n+length
            q=path+(i,)
            total=value+v
            if len(q)==4:
                if size==14 and total in values:
                    yield "four",total,q
                continue
            if len(q)==3 and size>=8 and size<=12 and total in values:
                yield "three",total,q
                t=tuple(w[j] for j in q)
                key="".join(sorted("".join(t)))
                entry=bags.get(key)
                if entry:
                    yield "inventory",total,q
                    if (not same_words(t,entry) and model.weight(t[0],t[1])>0
                        and model.weight(t[1],t[2])>0):
                        yield "new_pairs",total,q
            if size<14:
                yield from walk(i+2,b|mask,size,total,q)
    yield from walk(0,0,0,0,())


def permute(ns,denom,hits):
    labels=sorted(denom,key=lambda x:(ns[x]["value"],x))
    chunks=[labels[j:j+8] for j in range(0,len(labels),8)]
    if len(chunks)>1 and len(chunks[-1])<4:
        chunks[-2].extend(chunks.pop())
    div=reduce(lcm,denom.values(),1)
    def rates(cues):
        return [sum(hits[t][x,v]* (div//denom[x]) for x,v in zip(labels,cues)) for t in TESTS]
    base=[ns[x]["value"] for x in labels]
    actual=rates(base)
    ge=Counter()
    total=Counter()
    rng=Random(745109)
    for _ in range(9999):
        outcome=[]
        for chunk in chunks:
            v=[ns[x]["value"] for x in chunk]
            rng.shuffle(v)
            outcome.extend(v)
        for i,val in enumerate(rates(outcome)):
            ge[i]+=val>=actual[i]
            total[i]+=val
    stats={}
    for i,key in enumerate(TESTS):
        stats[key]=dict(opportunities=sum(denom.values()),active_names=len(labels),
                        matches=sum(hits[key][x,ns[x]["value"]] for x in labels),
                        mean=actual[i]/(div*len(labels)),
                        expected=total[i]/(9999*div*len(labels)),p=(ge[i]+1)/10000)
    return stats,chunks


def evaluate(folder):
    data=json.loads((HERE/"source.json").read_bytes())
    result,opportunities=census(folder,data)
    print("Screened paragraphs",result["census"],len(opportunities),flush=True)
    models=train(folder)
    ns=data["names"]
    values={row["value"] for row in ns.values()}
    denom=Counter()
    languages=Counter()
    hits={t:Counter() for t in TESTS}
    distinct=defaultdict(set)
    found=[]
    for pin,j,i,x,c,w in opportunities:
        denom[x]+=1
        languages[c]+=1
        cases=set()
        for key,v,q in options(w,values,data["bags"]["3"],models[c]):
            cases.add((key,v))
            if v==ns[x]["value"]:
                phrase=" ".join(w[a] for a in q)
                distinct[key].add(phrase)
                found.append([pin,j,i,x,c,key,v," ".join(str(i+1+a) for a in q),phrase])
        for t,v in cases:
            hits[t][x,v]+=1
    result["tests"],result["bands"]=permute(ns,denom,hits)
    for k in TESTS:
        result["tests"][k]["readings"]=len(distinct[k])
        result["tests"][k]["paths"]=sum(row[5]==k for row in found)
    result["languages"]=languages
    result["per_name"]={x:dict(n=n,**{t:hits[t][x,ns[x]["value"]] for t in TESTS}) for x,n in denom.items()}
    rows=["pin,paragraph,name_position,name,language,screen,value,selected_positions,reading"]
    rows.extend(",".join(map(str,r)) for r in found)
    print(result["tests"],len(result["six_names"]["matches"]),flush=True)
    return {"transfer.json":encode(result),"paths.csv":("\n".join(rows)+"\n").encode()}


if __name__=="__main__":
    for name,blob in evaluate(Path(sys.argv[1])).items():
        dest=HERE/name
        if sys.argv[2:]==["--create"]:
            with dest.open("xb") as f:f.write(blob)
        else:
            assert dest.read_bytes()==blob
