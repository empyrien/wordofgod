"""Draw and display the four-source material. See four-plan.md.
python3 -B four.py make COLLECTION QURAN_JSON trial trial/quartets
python3 -B four.py panels QURAN_JSON trial/quartets/seven trial/quartets/seven/offers
Use six for the other stratum. The output directories must be new.
"""
from collections import Counter
from functools import lru_cache
from itertools import permutations, combinations, product
from pathlib import Path
from zlib import crc32
import sys
import three as t
import offers as g
import packet
from order_check import digest,load,encoded,put

IDX=tuple(range(4))
TEST=tuple(product(IDX,combinations(IDX,2)))
NAMES={7:"seven",6:"six"}
FAMILIAR=tuple((11,13,14,15,16,17,20,21))


def group_id(words):
    return digest(("four-open-1/"+" ".join(words)).encode())


def groups(tape,k,c):
    assert tape.seq.itemsize==4
    data=tape.seq.tobytes()
    left=0
    runs=[]
    for i,n in enumerate(tape.seq):
        if not n:
            if i-left>=k:
                runs.append(range(4*left,4*(i-k+1),4))
            left=i+1
    c["positions"]=sum(map(len,runs))
    step=4*k
    for j in range(6):
        d={}
        for r in runs:
            for u in r:
                gram=data[u:u+step]
                if crc32(gram)%6!=j:
                    continue
                a=d.get(gram)
                if a is None:
                    d[gram]=u//4
                elif isinstance(a,int):
                    d[gram]=(a,u//4)
                elif 0<len(a)<4:
                    d[gram]=a+(u//4,)
                elif a:
                    d[gram]=()
        c["distinct"]+=len(d)
        for row in d.values():
            if isinstance(row,tuple) and len(row)==4:
                c["exactly four"]+=1
                yield row


def parts(tape,where,k):
    m=tape.text(where[0],k)
    assert all(tape.text(a,k)==m for a in where)
    return [tape.text(a-32,32) for a in where],m,[tape.text(a+k,32) for a in where]


def veto(l,m,r,hits,avoid):
    """Only use unordered sets of strings within the two sides."""
    k=len(m)
    if len(set(x[-1] for x in l))!=4 or len(set(x[0] for x in r))!=4:
        return "neighbors"
    touched=set()
    parts=t.shape(l,m,r)
    for words in parts:
        w=list(t.b.windows(words,k))
        if w.count(tuple(m))!=1:
            return "repeat pivot"
        other=set(w)
        if other & avoid:
            return "previous"
        other.remove(tuple(m))
        if touched & other:
            return "more shared"
        touched.update(other)
    if len({bool(set(map(t.study.normalize,x)) & t.PROBE) for x in l+r})!=1:
        return "proxy"
    if any(t.similar(a,b) for side in (l,r) for a,b in combinations(side,2)):
        return "letters"
    for i,x in enumerate(parts):
        offset=0 if i<4 else k-4
        if any(hits(tuple(x[j:j+5])) for j in range(offset,offset+32)):
            return "verse"
    return ""


def early(tape,w,k,cat,past):
    ids=[tape.record(i) for i in w]
    if len({tape.pins[r][:2] for r in ids})!=1:
        return "author"
    families={tape.families[r] for r in ids}
    if len(families)!=4:
        return "family"
    if past & families:
        return "previous family"
    lang={cat[tape.pins[r]]["Language"] for r in ids}
    if len(lang)!=1 or not lang.issubset({"Per","mixed","Ara"}):
        return "catalogue"
    if any(u<32 or len(tape.seq[u-32:u+k+32])!=64+k or 0 in tape.seq[u-32:u+k+32] for u in w):
        return "edges"
    return ""


def choose(tape,cat,k,prior,avoid,twelve,ref):
    c=Counter()
    waiting=[]
    @lru_cache(maxsize=120000)
    def hit(words):
        return bool(ref.lookup(words))
    for w in groups(tape,k,c):
        reason=early(tape,w,k,cat,prior)
        if not reason:
            l,m,r=parts(tape,w,k)
            reason=veto(l,m,r,hit,avoid)
        if reason:
            c["skip "+reason]+=1
        else:
            waiting.append((group_id(m),w))
    hit.cache_clear()
    used=set()
    fam=set()
    cases={}
    log=[]
    assert c["exactly four"]==sum(n for key,n in c.items() if key.startswith("skip "))+len(waiting)
    assert len(set(key for key,w in waiting))==len(waiting)
    for key,w in sorted(waiting):
        ix=[tape.record(i) for i in w]
        fs={tape.families[j] for j in ix}
        pins=[tape.pins[j] for j in ix]
        assert pins==sorted(pins)
        l,m,r=parts(tape,w,k)
        own={gram for x in t.shape(l,m,r) for gram in t.b.windows(x,k)}
        why=""
        if len(cases)>=24:
            why="cap"
        elif fam & fs:
            why="family overlap"
        elif used & own:
            why="window overlap"
        else:
            spans=[t.complete_record(tape,j) for j in ix]
            why=t.unique_twelve(spans,twelve)
        if not why:
            used.update(own)
            fam.update(fs)
            for bag in spans:
                twelve.update(bag)
            which=min(IDX,key=lambda i:g.hashof("four-sentinel-1",key,pins[i]))
            source=[dict(pin=pins[i],family=tape.families[ix[i]],
                         positions=[[tape.para[j],tape.nums[j]] for j in range(u-32,u+32+k)])
                    for i,u in enumerate(w)]
            cases[key]=dict(author=pins[0][:2],language=cat[pins[0]]["Language"],sources=source,
                            left=l,middle=m,right=r,sentinel=which)
            why="kept"
        log.append([key,pins,why])
        c[why]+=1
    return cases,dict(k=k,counts=c,prior_families=len(prior),prior_windows=len(avoid),
                      candidates=log,by_author=Counter(x["author"] for x in cases.values()),
                      by_language=Counter(x["language"] for x in cases.values()))


def protect(earlier,k):
    return {w for r in earlier for side in t.shape(r["left"],r["middle"],r["right"])
            for w in t.b.windows(side,k)}


def make(collection,quran,trial,dest):
    assert digest(quran.read_bytes())==load(trial/"verse/counts.json")["quran"]
    ref=t.Reference(load(quran),"literal")
    exclude,seen=t.previous(trial)
    prior=[*load(trial/"three/cases.json").values(),*load(trial/"again/three/cases.json").values()]
    assert len(prior)==47
    earlier={r["family"] for e in prior for r in e["sources"]}
    assert len(earlier)==141
    cat=t.inventory.catalog(collection)
    tape=t.b.Tape()
    for pin,fam,pars in sorted(t.inclusion.readings(collection),key=lambda z:z[0]):
        if fam not in exclude:
            tape.append(pin,fam,pars)
    t.b.shapes.cache_clear()
    assert len(tape.pins)==12020
    twelve=set()
    lookup={p:i for i,p in enumerate(tape.pins)}
    for r in prior:
        for s in r["sources"]:
            tw=t.complete_record(tape,lookup[s["pin"]])
            assert not (twelve & tw)
            twelve.update(tw)
    dest.mkdir()
    for k,label in NAMES.items():
        ban={g for w in seen for g in t.b.windows(w,k)} | protect(prior,k)
        selected,details=choose(tape,cat,k,earlier,ban,twelve,ref)
        print(k,len(selected),details["counts"],details["by_author"])
        folder=dest/label
        folder.mkdir()
        put(folder/"cases.json",encoded(selected))
        put(folder/"selection.json",encoded(dict(details,excluded=sorted(exclude))))
        prior.extend(selected.values())
        earlier.update(s["family"] for e in selected.values() for s in e["sources"])

def design(cases,controls):
    hands={}
    for h in range(48):
        rep,slot=divmod(h,len(TEST))
        names=g.sort(cases,"four-pack",h)
        for j in range(0,len(names),8):
            hand={}
            for a,key in enumerate(names[j:j+8],1):
                i,pair=TEST[g.sort(range(len(TEST)),"four-choice",key,rep)[slot]]
                u=g.hashof("four-view",key,i,*pair)
                opts=list(pair) if int(u[-1],16)%2==rep else list(pair[::-1])
                hand[f"D{a:03d}"]=dict(id=u,case=key,start=i,options=opts,rep=rep)
            hands[f"o{h+1:02d}p{j//8+1}"]=hand
    for h in range(8):
        rep,slot=divmod(h,4)
        keys=g.sort(cases,"four-remember",h)
        for j in range(0,len(keys),8):
            hand={f"F{a:03d}":dict(case=key,start=g.sort(IDX,"four-place",key,rep)[slot],rep=rep)
                  for a,key in enumerate(keys[j:j+8],1)}
            hands[f"m{h+1:02d}p{j//8+1}"]=hand
    if cases:
        for h in range(2):
            hands[f"m{h+9:02d}p1"]={f"F{a:03d}":dict(control=k,rep=h)
                                   for a,k in enumerate(g.sort(controls,"four-ctrl",h),1)}
    return hands


def shown(item,cases):
    row=cases[item["case"]]
    l=row["left"][item["start"]]
    m=row["middle"]
    rest=[row["right"][j] for j in item["options"]]
    assert len(m) in NAMES and all(len(w)==32 for w in [l,*rest])
    return "\n\n".join(["A\n\u200f"+g.numbered(l),"M\n\u200f"+" ".join(m)]+[
        f"Option {j}\n\u200f"+g.numbered(words) for j,words in enumerate(rest,1)])


def give(cases,controls,name,hand,k):
    if name.startswith("m"):
        return g.memory(cases,controls,hand)
    q=g.QUESTION.replace("seven words",NAMES[k]+" words")
    assert k==7 or "seven words" not in q
    raw=packet.page(q,[(code,shown(obj,cases)) for code,obj in hand.items()])
    raw+=b"\nAnswer sheet\n\n"+packet.sheet(g.FIELDS,list(hand))
    packet.masked({"masked.md":raw})
    return raw


def panels(quran,source,out):
    path=source/"cases.json"
    cases=load(path)
    k=load(source/"selection.json")["k"]
    assert digest(quran.read_bytes())==load(source.parent.parent/"verse/counts.json")["quran"]
    g.FAMOUS=FAMILIAR
    controls=g.cache(load(quran))
    out.mkdir()
    bundle={}
    c=Counter()
    for name,hand in design(cases,controls).items():
        assert len(hand)==len({v.get("case",v.get("control")) for v in hand.values()})<=8
        raw=give(cases,controls,name,hand,k)
        put(out/(name+".txt"),raw)
        kind="comparison" if name.startswith("o") else "recall"
        bundle[name]=dict(kind=kind,items=hand,sha256=digest(raw))
        c[kind]+=len(hand)
    put(out/"assignment.json",encoded(dict(panels=bundle,keys=digest(path.read_bytes()),controls=controls,
                                            width=k,quran=digest(quran.read_bytes()))))
    print(k,len(cases),len(bundle),dict(c))


def unit():
    assert len(TEST)==24
    l=[[w]*32 for w in "بجطظ"]
    r=[[w]*32 for w in "غخضع"]
    for k in NAMES:
        m=list("ركهثنمس"[:k])
        s=t.b.Tape()
        for i in IDX:
            s.append(f"BB0{i}",str(i),[(1," ".join(l[i]+m+r[i]))])
        record=list(groups(s,k,Counter()))
        assert len(record)==1 and parts(s,record[0],k)==(l,m,r)
        for opt in permutations(r):
            assert not veto(l,m,list(opt),lambda a:False,set())
        assert veto(l,m,r,lambda w:False,{tuple(m)})=="previous"
        assert veto(l,m,r,lambda w:w[0]==m[-4] and w[-1]==r[0][0],set())=="verse"
        assert veto(l,m,r,lambda w:w[-1]==m[3] and w[0]==l[0][0],set())=="verse"
        assert not veto(l,m,r,lambda w:w==tuple(m[1:6]),set())
        assert veto(l,m,[r[0]]*4,lambda w:False,set())=="neighbors"
        s.append("BB0x","x",[(1," ".join(m))])
        assert not list(groups(s,k,Counter()))
    for n in [0,1,5,8,9,17,24]:
        keys=[str(i) for i in range(n)]
        seen={}
        got=Counter()
        memory=Counter()
        for name,hand in design(keys,list("abcdefjh")).items():
            assert 1<=len(hand)<=8
            for item in hand.values():
                if "control" in item:
                    continue
                if "options" in item:
                    u=item["id"]
                    if u in seen:
                        assert seen[u]==item["options"][::-1]
                    seen[u]=item["options"]
                    got[item["case"],item["start"],tuple(item["options"])]+=1
                else:
                    memory[item["case"],item["start"]]+=1
        assert len(got)==n*48 and all(v==1 for v in got.values())
        assert len(memory)==n*4 and all(v==2 for v in memory.values())
    print("invented four-source selection and panels passed")


if __name__=="__main__":
    unit()
    if len(sys.argv)>1:
        {"make":make,"panels":panels}[sys.argv[1]](*map(Path,sys.argv[2:]))
