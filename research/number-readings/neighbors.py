"""Two masked assessments preserving all four unit steps and the forward order."""
import sys
from collections import Counter
from itertools import permutations,accumulate
from library import HERE,volume,Path,load,save,SLOTS,h,string,phrase,listnums

READERS={12:("kestrel","robin","egret"),18:("hazel","rowan","oak")}
PANEL=("given","halves","across")
TAIL=(363,393,403,409,410,418)


def steps(p):
    return tuple(i-j for i,j in zip(p,(0,)+p))


def lists():
    dx=steps(SLOTS)
    free=[i for i,v in enumerate(dx)if i and v!=1]
    eligible=[]
    for r in sorted(set(permutations(dx[i]for i in free))):
        z=list(dx)
        for i,v in zip(free,r):z[i]=v
        p=tuple(accumulate(z))
        if sum(i==j for i,j in zip(p,SLOTS))==3:eligible.append(p)
    assert len(eligible)==162
    rival=min(eligible,key=lambda p:h("preserve-v1/"+string(p)))
    assert rival==(30,34,64,65,95,96,156,256,286,287,292,293)
    alt=tuple(accumulate((30,30,30,1,5,1,100,30,4,1,60,1)))
    for p in [rival,alt]:
        assert sorted(steps(p))==sorted(dx)
        assert tuple(i for i,v in enumerate(steps(p))if v==1)==(3,5,9,11)
        assert p[0]==30 and p[-1]==293
    return dict(zip(PANEL,[SLOTS,alt,rival]))


def instructions(n):
    template=(HERE/"library-instructions.txt").read_text(encoding="utf8")
    if n==12:return template.replace("630","696")
    return (template.replace("630","326").replace("first six words","first twelve words")
            .replace("all twelve words","all eighteen words")
            .replace("word six into","word twelve into")
            .replace("Twelve can work when six","Eighteen can work when twelve")
            .replace("number|six|twelve|","number|twelve|eighteen|")
            .replace(" in the twelve column"," in the eighteen column"))


def run(src,out,private):
    out.mkdir();private.mkdir()
    corpus=dict(volume(src))
    openings=load(HERE/"library/openings.csv")
    sites={t["anchor"]:t for t in load(HERE/"library/sites.csv")if t["primary"]=="1"}
    extra=[t["anchor"]for t in openings if t["known"]=="0"and int(t["n"])<12]
    extra.sort(key=lambda a:h("neighbors-controls-v1/"+a))
    coordinates=lists()
    key=[];packets=[]
    for n,names in READERS.items():
        order=lambda a:h(f"neighbors-rotate-v1/{n}/{a}")
        anchors=sorted((a for a,t in sites.items()if int(t["n"])>=n),key=order)
        assert len(anchors)=={12:616,18:246}[n]
        tail=TAIL if n==18 else ()
        pos={t["anchor"]:listnums(t["all_positions"])[:n]for t in openings}
        assert all(pos[x]==SLOTS+tail for x in anchors)
        (out/f"prompt-{n}.txt").write_bytes(instructions(n).encode())
        for j,reader in enumerate(names):
            deck=[]
            for i,a in enumerate(anchors):
                k=PANEL[(i+j)%3]
                deck.append((a,k,coordinates[k]+tail))
            for arm in ("plain","mix"):
                for _ in range(40):
                    a=extra.pop()
                    start=int(h("neighbors-plain-v1/"+a),16)%(len(corpus[a][2])-n+1)+1
                    p=tuple(range(start,start+n))
                    if arm=="mix":
                        p=tuple(sorted(p,key=lambda i:h(f"neighbors-mix-v1/{a}/{i}")))
                    deck.append((a,arm,p))
            assert len(set(a for a,k,p in deck))==len(deck)
            lines=[]
            for i,(a,k,p)in enumerate(sorted(deck,key=lambda e:h(f"neighbors-pages-v1/{reader}/{e[0]}")),1):
                s=phrase(corpus[a][2],p)
                assert len(s.split())==n
                lines.append(f"{i:03} {s}\n")
                key.append(dict(reader=reader,item=i,n=n,anchor=a,arm=k,positions=string(p),digest=h(s)))
            text="".join(lines)
            (private/(reader+".txt")).write_bytes(text.encode())
            packets.append(dict(reader=reader,n=n,items=len(lines),digest=h(text)))
        for k in PANEL:
            assert {r["anchor"]for r in key if r["arm"]==k and r["n"]==n}==set(anchors)
    assert len(key)==3066
    save(out/"assignment.csv",key)
    save(out/"packets.csv",packets)
    print(Counter((r["n"],r["arm"])for r in key))


if __name__=="__main__":run(*map(Path,sys.argv[1:]))
