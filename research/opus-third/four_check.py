"""Independent audit using displayed words and first responses.
python3 -B four_check.py sources COLLECTION trial trial/quartets
python3 -B four_check.py choices trial/quartets/seven NEW.json
Repeat the second for six.
"""
from collections import Counter,defaultdict
from hashlib import sha256
from itertools import combinations,permutations,product
from pathlib import Path
import sys

from check_context import grams,inclusion,study
from case_sources import inventory
from two_sources import lcs,letters
from verify_offers import show,read_panels,interpret
from order_check import load,put,encoded

A=range(4)


def sources(collection,trial,dest):
    old=[*load(trial/"three/cases.json").values(),*load(trial/"again/three/cases.json").values()]
    files={w:dest/n for w,n in [(7,"seven"),(6,"six")]}
    sets={w:load(d/"cases.json") for w,d in files.items()}
    omit={w:set(load(d/"selection.json")["excluded"]) for w,d in files.items()}
    assert omit[7]==omit[6]
    index={k:defaultdict(dict) for k in sets}
    by_id={}
    families=set()
    for e in old:
        for r in e["sources"]:
            families.add(r["family"])
            by_id[r["pin"]]=None
    assert len(families)==len(by_id)==141
    hits={}
    dwords={k:set() for k in sets}
    number=Counter()
    cat=inventory.catalog(collection)
    previous=defaultdict(set)
    for w in files:
        for v in old:
            for b,r in zip(v["left"],v["right"]):
                previous[w].update(grams(b+v["middle"]+r,w))
    for w,cases in sets.items():
        hits[w]={}
        for key,e in cases.items():
            l,m,r=e["left"],e["middle"],e["right"]
            assert len(m)==w and sha256(("four-open-1/"+" ".join(m)).encode()).hexdigest()==key
            assert min(len({t[-1] for t in l}),len({t[0] for t in r}))==4
            dwords[w].add(tuple(m))
            assert len(dwords[w])<=len(cases)
            for a,b in list(combinations(l,2))+list(combinations(r,2)):
                u,v=letters(a),letters(b)
                assert 20*lcs(u,v)<7*(len(u)+len(v))
            old_seqs=set()
            for x in [a+m for a in l]+[m+b for b in r]:
                g=list(grams(x,w))
                assert len(x)==32+w and g.count(tuple(m))==1
                new=set(g)-{tuple(m)}
                assert not (new & old_seqs)
                old_seqs|=new
            old_seqs.add(tuple(m))
            assert not old_seqs & previous[w]
            previous[w]|=old_seqs
            if w==7:
                previous[6].update(z for t in old_seqs for z in grams(t,6))
            hits[w][key]={}
            sentinel=min(A,key=lambda i:sha256(("four-sentinel-1/"+key+"/"+e["sources"][i]["pin"]).encode()).hexdigest())
            assert sentinel==e["sentinel"]
            for i,x in enumerate(e["sources"]):
                f,p=x["family"],x["pin"]
                assert p not in by_id and f not in families and f not in omit[w]
                assert cat[p]["Language"]==e["language"] and p[:2]==e["author"]
                by_id[p]=x,l[i]+m+r[i]
                families.add(f)
            for i,j in product(A,repeat=2):
                seq=tuple(l[i]+m+r[j])
                assert len(seq)==64+w and seq not in index[w][seq[0]]
                index[w][seq[0]][seq]=(key,i,j)
                hits[w][key][i,j]=[]
            # Every assignment preserves pooled short consecutive words.
            for width in range(1,w+2):
                bags={frozenset(Counter(z for i,j in enumerate(p) for z in grams(l[i]+m+r[j],width)).items())
                      for p in permutations(A)}
                assert len(bags)==1
        assert len(cases)==len(dwords[w])
    twelve=set()
    checked=set()
    eligible=total=0
    for pin,fam,paras in inclusion.readings(collection):
        total+=1
        eligible+=fam not in omit[7]
        data,places=show(paras)
        if pin in by_id:
            checked.add(pin)
            bag={seq for seq in grams(data,12) if None not in seq}
            assert not bag & twelve
            twelve.update(bag)
            if by_id[pin]:
                src,expected=by_id[pin]
                assert fam==src["family"]
                start=places.index(src["positions"][0])
                assert places[start:start+len(expected)]==src["positions"]
                assert data[start:start+len(expected)]==expected
        for w,cases in sets.items():
            if not cases:
                continue
            if fam not in omit[w]:
                for seq in grams(data,w):
                    if seq in dwords[w]:
                        number[seq]+=1
            for at in range(len(data)-63-w):
                x=data[at]
                if x not in index[w]:
                    continue
                match=index[w][x].get(tuple(data[at:at+64+w]))
                if match:
                    k,i,j=match
                    hits[w][k][i,j].append([pin,fam,places[at],places[at+63+w]])
    assert total==12312 and eligible==12020 and checked==set(by_id)
    for w,d in files.items():
        assert all(number[z]==4 for z in dwords[w])
        results={}
        c=Counter()
        for k,t in hits[w].items():
            for (i,j),matches in t.items():
                if i==j:
                    assert any(a[0]==sets[w][k]["sources"][i]["pin"] for a in matches)
                c["original" if i==j else "switched"]+=int(bool(matches))
            results[k]=[dict(left=i,right=j,found=m) for (i,j),m in t.items()]
        print(w,len(sets[w]),dict(c))
        put(d/"positions.json",encoded(dict(eligible=eligible,total=total,count=c,sets=results)))

def choices(d,out):
    cases=load(d/"cases.json")
    result=load(d/"scores.json")
    if not cases:
        assert not result["entries"]
        put(out,encoded(dict(groups=0)))
        return
    panels,raw=read_panels(d,"offers","offer-reads")
    # Recount how many OTHER endings each possible winner beats on both ballots.
    opposition=defaultdict(set)
    witness=defaultdict(list)
    recall=Counter()
    for name,obj in panels.items():
        for code,trial in obj["items"].items():
            key=trial.get("case",trial.get("control"))
            row=raw[name].get(code,[])
            if not name.startswith("o"):
                if not row:
                    assert not any(a["panel"]==name and a["row"]==code and not a["missing"]
                                   for a in (result["controls"].get(key,[]) if "control" in trial
                                             else result["entries"][key]["recall"]))
                    continue
                visible=row[0].strip() if row else ""
                tx=[study.normalize(a) for a in visible.split()[:4]]
                if "control" in trial:
                    values=load(d/"offers/assignment.json")["controls"][key]["answer"]
                else:
                    values=cases[key]["right"][trial["start"]]
                if tx==[study.normalize(a) for a in values[:4]]:
                    recall[key]+=1
                continue
            i=trial["start"]
            ends=trial["options"]
            x=cases[key]
            ok,sel=interpret(row,x["left"][i],[x["right"][j] for j in ends])
            v=ends[sel] if ok and sel is not None else None
            witness[key,i,tuple(sorted(ends))].append((ends,v))
    assert len(witness)==24*len(cases)
    for (k,i,(a,b)),((o,v),(p,u)) in witness.items():
        assert o==p[::-1]
        if v is not None and v==u:
            opposition[k,i,v].add(a+b-v)
    counts=Counter()
    data={}
    chance=1
    base=1<<(5*len(cases)+1)
    for k in cases:
        primary=result["entries"][k]
        assert primary["flag_counts"]["true four"]==recall[k]
        matrix={(i,d):None for i,d in product(A,repeat=2)}
        for i,j in product(A,repeat=2):
            lost=set(A)-{j}-opposition[k,i,j]
            for d in set(A)-{j}:
                if not lost-{d}:
                    assert matrix[i,d] is None
                    matrix[i,d]=j
        assert matrix=={(r["start"],r["dropped"]):r["pick"] for r in primary["decisions"]}
        for (i,d),v in matrix.items():
            if v is not None:
                counts["absent wrong" if i==d else "right" if i==v else "present wrong"]+=1
        for x,d in product(A,repeat=2):
            for i in set(A)-{x}:
                v=matrix[i,d]
                if v is None or any(matrix[j,d]==v for j in set(A)-{x,i}):
                    continue
                kind="full " if x==d else "incomplete "
                counts[kind+("absent wrong" if i==d else "right" if i==v else "present wrong")]+=1
        # Coefficient of term d counts assignments with d wins on omitted menus, by subsets.
        state={0:1}
        for row in A:
            nxt=Counter()
            for mask,val in state.items():
                for col in A:
                    if not mask&(1<<col):
                        nxt[mask|(1<<col)]+=val*(base if matrix[row,col] is not None else 1)
            state=nxt
        chance*=state[15]
        data[k]=[[matrix[i,j] for j in A] for i in A]
    stats=result["scores"]["all"]
    for key,prefix in (("before",""),("complete","full "),("mixed","incomplete ")):
        h=stats["measurements"][key]
        for label,what in (("false","absent wrong"),("correct","right"),("wrong","present wrong")):
            assert counts[prefix+what]==h.get(label,0)
    coeff={}
    for k in range(4*len(cases)+1):
        chance,count=divmod(chance,base)
        if count:
            coeff[str(k)]=count
    assert chance==0 and coeff==stats["reference"]["counts"]
    assert len({k for k in recall if k.startswith("C")})==result["recalled"]
    print(len(cases),dict(counts))
    put(out,encoded(dict(groups=len(cases),matrix=data,counts=counts,distribution=coeff,
                         verified_first_ballots=2*len(witness))))


if __name__=="__main__":
    {"sources":sources,"choices":choices}[sys.argv[1]](*map(Path,sys.argv[2:]))
