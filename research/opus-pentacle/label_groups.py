"""Check six double labels, the 19 letter cues and permutations of labels.
Spelling, positions and questions from groups-plan.md and groups-next.md.
"""
import json,sys
from pathlib import Path
from itertools import permutations,product
from collections import Counter
from star_ink import reads,confident,TARGET,normalize,parse,sha,closed,produce
from ending import inclusion

NAMES="الله محمد علي فاطمة حسن حسين".split()
ATTR="فرد حي قيوم حكم عدل قدوس".split()
LOCATIONS=["head","center","right","left","lower right","lower left"]
PINS=[9,10,12,11,14,13]
COUNTS=[2,3,3,3,4,4]
VALUE=dict(zip("ابجدهوزحطيكلمنسعفصقرشتثخذضظغ",list(range(1,10))+list(range(10,100,10))+list(range(100,1001,100))))
VALUE["ة"]=5
ORDERKEY="".join(ATTR)
LENGTHS=list(map(len,ATTR))


def abjad(s):
    return sum(VALUE[c] for c in s)


def columns(nums):
    return nums[0]+nums[1],nums[2]+nums[4],nums[3]+nums[5]


def stats(arrangements):
    def score(t):
        v=[LENGTHS[j] for j in t]
        exact=sum(a==b for a,b in zip(v,COUNTS))
        cols=columns(v)==columns(COUNTS)
        arms=v[2]==v[3]
        feet=v[4]==v[5]
        return exact,cols,arms,feet
    trials=[score(t) for t in arrangements]
    return dict(total=len(trials),correct=dict(Counter(t[0] for t in trials)),
                all_columns=sum(t[1] for t in trials),
                both_mirrors=sum(t[2] and t[3] for t in trials),
                columns_mirrors=sum(all(t[1:]) for t in trials))


def permutations_check():
    v=range(6)
    restricted=((0,1)+a+b for a,b in product(permutations([2,3]),permutations([4,5])))
    return dict(lengths=LENGTHS,published=COUNTS,placed=[a==b for a,b in zip(LENGTHS,COUNTS)],
                vertical_lengths=columns(LENGTHS),vertical_counts=columns(COUNTS),
                sums=dict(attributes=[abjad(s) for s in ATTR],names=[abjad(s) for s in NAMES]),
                all=stats(permutations(v)),center_fixed=stats(t for t in permutations(v) if t[1]==1),
                sides_only=stats(restricted))


def clean(s):
    return s.replace('فاطمه','فاطمة')


def sub(values,query):
    return any(values[i:i+len(query)]==query for i in range(len(values)-len(query)+1))


def assess(s,k):
    w=[clean(v) for v in confident(s) if v]
    x=clean(normalize(s)).split()
    a=ATTR[k]
    n=NAMES[k]
    pred=["هو",a,n]+([] if k else ["اظهر"])
    return dict(letters=sum(len(v) for v in x),groups=len(s.split()),tokens=len(x),given=len(x)==len(pred),
                length=("#" not in w and len(w)==len(x)==len(pred)),
                two=sub(w,[a,n]),three=sub(w,["هو",a,n]),all_words=w==pred,
                with_doubts=x==pred,attribute=a in w,name=n in w,extra_word=sub(w,[n,"اظهر"]))


def measure(home):
    d=home/"browne-readings"
    items=reads(d,'browne',True)
    rec=produce("browne")["labels"]
    out={}
    for i,pos in enumerate(PINS):
        assert NAMES[i]==TARGET[pos]
        r=[dict(assess(row["text"],i),tag=tag,confidence=row["confidence"].lower())
            for k,tag,row in items if k==pos]
        assert len(r)==4
        scores={}
        for key in ["name","attribute","two","three","extra_word","all_words","with_doubts","length","given"]:
            hits=[q for q in r if q[key]]
            okay=any(q["confidence"] in ("medium","high") for q in hits)
            scores[key]=dict(n=len(hits),trial=rec["short"] and len(hits)>=3 and okay)
        assert rec["names"][NAMES[i]]["n"]==scores["name"]["n"]
        out[LOCATIONS[i]]=dict(attr=ATTR[i],name=NAMES[i],scores=scores,readings=r)
    return out


def notecheck(home):
    d=home/"browne-note"
    entries=json.load((d/"sheet.json").open())["batches"]["fir"]
    audit=json.load((d/"fir.json").open())
    assert len(entries)==8 and set(entries)==set(audit)
    summary={}
    for k,detail in entries.items():
        receipt=audit[k]
        assert receipt["status"]=="sealed" and receipt["model"]=="claude-opus-5-6"
        src=d/("fir-"+k+".tsv")
        assert sha(src.read_bytes())==receipt["response"] and detail["prompt"]==receipt["prompt"]
        rows=parse(src)
        assert len(rows)==2
        t={detail["items"][r["id"]]["pin"]:r["text"] for r in rows}
        summary[k]=dict(control=closed('در یازده درجه') in closed(t[1]),
            statement=closed("بخط حضرت باب نیست") in closed(t[0]),
            alternative=closed("نوشته ازل است") in closed(t[0]),
            cited=closed("رحیق مختوم جلد دوم") in closed(t[0]))
    return summary


def six_cues(root):
    ps=next(y for p,_,y in inclusion.readings(root,"BB") if p=="BB00032")
    t=dict(ps)
    awards=normalize(t[71]).split()
    assert sub(awards,ATTR)
    names="فاء راء دال حاء ياء قاف واو ميم كاف عين لام سين".split()
    letters=dict(zip(names,"فردحيقومكعلس"))
    q=normalize(t[73]).split()
    details=[]
    for k,s in enumerate(q):
        if s=="بفاء":
            s=s[1:]
        if s in letters:
            nxt=q[k+1]
            initial=nxt[2:3] if nxt.startswith("ال") else nxt[0]
            details.append(dict(word=k+1,called=s,letter=letters[s],following=nxt,initial=initial))
    key="".join(v["letter"] for v in details)
    starts="".join(v["initial"] for v in details)
    return dict(words=ATTR,declared=ORDERKEY,letters=key,attributes=starts,
                n=len(details),matches=key==starts==ORDERKEY,details=details)


if __name__=="__main__":
    assert len(ORDERKEY)==19 and len(NAMES)==len(ATTR)==6
    assert not assess("هو حكم [فاطمه]",3)["two"]
    assert not assess("هو قيوم علي ?",2)["length"]
    assert assess("هو حكم فاطمه",3)["three"] and assess("هو قیّوم علی",2)["three"]
    assert assess("هو فرد الله اظهر",0)["all_words"]
    assert not assess("هو فرد الله اوسع",0)["all_words"]
    assert sum(abjad(w) for w in ATTR)==800
    if len(sys.argv)>1:
        home=Path(__file__).resolve().parent
        out=dict(placement=permutations_check(),cues=six_cues(Path(sys.argv[1])),
                 note=notecheck(home),labels=measure(home))
        with Path(sys.argv[2]).open("x",encoding="utf8") as f:
            json.dump(out,f,sort_keys=True,ensure_ascii=False,indent=1)
            f.write("\n")
        print(out["cues"]["n"],out["cues"]["matches"],out["placement"]["all"])
        for k,row in out["labels"].items():
            print(k,{key:s["n"] for key,s in row["scores"].items()})
